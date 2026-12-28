"""Carpeta de caso, configuración y compuertas humanas con huella de los archivos aprobados."""
import datetime
import glob
import hashlib
import json
import os

from .routes import DEFAULT, FORMATS, LABELS, ORDER, ROUTES, default_formats, patterns

CASE_FILE = "caso.json"
INCOMPLETE = "[COMPLETAR"
NOT_A_PERSON = {"claude", "ia", "ai", "asistente", "assistant", "agente", "agent"}
MARKER = ".analytics-toolkit"


class GateError(Exception):
    pass


def read_text(path):
    if not os.path.exists(path):
        raise GateError("Falta el archivo " + path)
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def read_json(path, default=None):
    if not os.path.exists(path) and default is not None:
        return default
    try:
        return json.loads(read_text(path))
    except ValueError as error:
        raise GateError("JSON inválido en {}: {}".format(path, error))


def write_text(path, text):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)


def write_json(path, data):
    write_text(path, json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def case_routes(case):
    routes = read_json(os.path.join(case, CASE_FILE), {}).get("rutas") or DEFAULT
    unknown = [r for r in routes if r not in ROUTES] if isinstance(routes, list) else [routes]
    if unknown:
        raise GateError("Ruta desconocida en caso.json: {}. Usa: {}".format(unknown, ", ".join(ROUTES)))
    return routes


def case_formats(case):
    """Formatos de entrega pedidos; si la persona no sabe, los de la ruta."""
    value = read_json(os.path.join(case, CASE_FILE), {}).get("entrevista", {}).get("formatos")
    if not isinstance(value, list) or not value:
        return default_formats(case_routes(case))
    unknown = [v for v in value if v not in FORMATS]
    if unknown:
        raise GateError("Formato desconocido: {}. Usa: {}".format(unknown, ", ".join(FORMATS)))
    return value


def gate_patterns(case, gate):
    return patterns(case_routes(case), gate, case_formats(case))


def find(case, pattern):
    return sorted(os.path.relpath(p, case).replace(os.sep, "/")
                  for p in glob.glob(os.path.join(case, pattern.lstrip("?")), recursive=True) if os.path.isfile(p))


def unfinished(case, files):
    """Archivos que aún tienen partes de la plantilla sin completar."""
    return [f for f in files if f.endswith((".md", ".json", ".sql")) and INCOMPLETE in read_text(os.path.join(case, f))]


def fingerprint(case, wanted):
    """Huella de los archivos que se aprueban. Falla si falta un grupo obligatorio."""
    digest, files = hashlib.sha256(), []
    for pattern in wanted:
        matches = find(case, pattern)
        if not matches and not pattern.startswith("?"):
            raise GateError("No hay nada que aprobar: falta " + pattern)
        for name in matches:
            if name in files:
                continue
            with open(os.path.join(case, name), "rb") as handle:
                content = handle.read().replace(b"\r\n", b"\n")
            digest.update(name.encode("utf-8") + b"\0" + content + b"\0")
            files.append(name)
    return digest.hexdigest()[:12], files


def review_fingerprint(case):
    """Huella de lo que la revisión comprobó: todo G3 menos su propio reporte."""
    return fingerprint(case, [p for p in gate_patterns(case, "G3") if p != "revision.json"])[0]


def status(case):
    """{gate: {state: aprobada|pendiente|vencida|rechazada, ...}}"""
    gates, result = read_json(os.path.join(case, "gates.json"), {}), {}
    previous_ok = True
    for gate in ORDER:
        entry, record = {"label": LABELS[gate], "state": "pendiente"}, gates.get(gate)
        if record:
            entry.update(record)
            if record.get("decision") == "rechazada":
                entry["state"] = "rechazada"
            else:
                try:
                    current = fingerprint(case, gate_patterns(case, gate))[0]
                except GateError:
                    current = None
                entry["state"] = "aprobada" if current == record.get("hash") and previous_ok else "vencida"
        result[gate] = entry
        if gate != "G4":
            previous_ok = previous_ok and entry["state"] == "aprobada"
    return result


def require(case, *gates):
    current = status(case)
    missing = ["{} ({}): {}".format(g, current[g]["label"], current[g]["state"])
               for g in gates if current[g]["state"] != "aprobada"]
    if missing:
        raise GateError("Compuerta sin aprobar. " + "; ".join(missing) +
                        ". La persona debe revisar y aprobar antes de continuar.")


def log_decision(case, text):
    path = os.path.join(case, "decisiones.md")
    if not os.path.exists(path):
        write_text(path, "# Decisiones del caso\n\nQuién aprobó qué, y sobre qué versión de los archivos.\n")
    with open(path, "a", encoding="utf-8") as handle:
        handle.write(text)


def _ready(case, gate):
    """Condiciones propias de cada compuerta antes de aprobarla."""
    if gate == "G1":
        from .intake import check
        missing = check(case)[0]
        if missing:
            raise GateError("Entrevista incompleta. Falta: " + "; ".join(missing))
    if gate == "G2":
        from .plan import problems
        found = problems(case)
        if found:
            raise GateError("El plan tiene errores: " + "; ".join(found[:8]))
    if gate == "G3":
        review = read_json(os.path.join(case, "revision.json"))
        if review.get("huella") != review_fingerprint(case):
            raise GateError("La revisión no corresponde a la versión actual: ejecuta 'review' otra vez.")
        if review.get("veredicto") != "aprobado":
            raise GateError("La revisión automática no pasó: corrige antes de G3 (ver revision.md).")


def decide(case, gate, person, note="", approve=True, simulated=False):
    gate = gate.upper()
    if gate not in LABELS:
        raise GateError("Compuerta desconocida: " + gate)
    person = (person or "").strip()
    if not person or person.lower() in NOT_A_PERSON:
        raise GateError("Indica el nombre de la persona que decide (--by). La IA no aprueba compuertas.")
    previous = ORDER[:ORDER.index(gate)]
    digest, files = "-", []
    if approve:
        if previous:
            require(case, *previous)
        digest, files = fingerprint(case, gate_patterns(case, gate))
        pending = unfinished(case, files)
        if pending:
            raise GateError("Quedan partes sin completar en: " + ", ".join(pending))
        _ready(case, gate)
    stamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    record = {"decision": "aprobada" if approve else "rechazada", "by": person, "at": stamp,
              "hash": digest, "note": note, "simulated": simulated}
    gates = read_json(os.path.join(case, "gates.json"), {})
    gates[gate] = record
    write_json(os.path.join(case, "gates.json"), gates)
    log_decision(case, "\n## {} {} · {}\n- Decide: {}{}\n- Fecha: {}\n- Huella: `{}`\n- Archivos: {}\n- Nota: {}\n".format(
        gate, record["decision"], LABELS[gate], person, " (SIMULADA, solo para el ejemplo)" if simulated else "",
        stamp, digest, ", ".join(files) or "-", note or "-"))
    return record
