"""Carpeta de caso y compuertas humanas con huella de los archivos aprobados."""
import datetime
import glob
import hashlib
import json
import os

from .routes import DEFAULT, LABELS, ORDER, ROUTES, patterns

CASE_FILE = "caso.json"
INCOMPLETE = "[COMPLETAR]"
NOT_A_PERSON = {"claude", "ia", "ai", "asistente", "assistant", "agente", "agent"}
MARKER = ".analytics-toolkit"


class GateError(Exception):
    pass


def read_json(path, default=None):
    if not os.path.exists(path):
        if default is not None:
            return default
        raise GateError("Falta el archivo " + path)
    with open(path, encoding="utf-8") as handle:
        try:
            return json.load(handle)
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


def unfinished(case, files):
    """Archivos de texto que aún tienen partes de la plantilla sin completar."""
    result = []
    for name in files:
        if name.endswith((".md", ".json")):
            with open(os.path.join(case, name), encoding="utf-8") as handle:
                if INCOMPLETE in handle.read():
                    result.append(name)
    return result


def fingerprint(case, patterns):
    """Huella de los archivos que se aprueban. Falla si falta un grupo obligatorio."""
    digest, files = hashlib.sha256(), []
    for pattern in patterns:
        matches = sorted(p for p in glob.glob(os.path.join(case, pattern), recursive=True) if os.path.isfile(p))
        if not matches:
            raise GateError("No hay nada que aprobar: falta " + pattern)
        for path in matches:
            name = os.path.relpath(path, case).replace(os.sep, "/")
            with open(path, "rb") as handle:
                content = handle.read().replace(b"\r\n", b"\n")
            digest.update(name.encode("utf-8") + b"\0" + content + b"\0")
            files.append(name)
    return digest.hexdigest()[:12], files


def load_gates(case):
    return read_json(os.path.join(case, "gates.json"), {})


def status(case):
    """{gate: {state: aprobada|pendiente|vencida|rechazada, ...}}"""
    gates, result, routes = load_gates(case), {}, case_routes(case)
    previous_ok = True
    for gate in ORDER:
        label = LABELS[gate]
        record = gates.get(gate)
        entry = {"label": label, "state": "pendiente"}
        if record:
            entry.update(record)
            if record.get("decision") == "rechazada":
                entry["state"] = "rechazada"
            else:
                try:
                    current = fingerprint(case, patterns(routes, gate))[0]
                except GateError:
                    current = None
                fresh = current == record.get("hash") and previous_ok
                entry["state"] = "aprobada" if fresh else "vencida"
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


def _log(case, text):
    path = os.path.join(case, "decisiones.md")
    if not os.path.exists(path):
        write_text(path, "# Decisiones del caso\n\nQuién aprobó qué, y sobre qué versión de los archivos.\n")
    with open(path, "a", encoding="utf-8") as handle:
        handle.write(text)


def decide(case, gate, person, note="", approve=True, simulated=False):
    gate = gate.upper()
    if gate not in LABELS:
        raise GateError("Compuerta desconocida: " + gate)
    person = (person or "").strip()
    if not person or person.lower() in NOT_A_PERSON:
        raise GateError("Indica el nombre de la persona que decide (--by). La IA no aprueba compuertas.")
    previous = ORDER[:ORDER.index(gate)]
    if approve and previous:
        require(case, *previous)
    label, wanted = LABELS[gate], patterns(case_routes(case), gate)
    if approve and gate == "G1":
        from .intake import check
        missing = check(case)[0]
        if missing:
            raise GateError("Entrevista incompleta. Falta: " + "; ".join(missing))
    if approve and gate == "G3":
        review = read_json(os.path.join(case, "revision.json"))
        reviewed = fingerprint(case, [p for p in wanted if p != "revision.json"])[0]
        if review.get("huella") != reviewed:
            raise GateError("La revisión no corresponde a la versión actual: ejecuta 'review' otra vez.")
        if review.get("veredicto") != "aprobado":
            raise GateError("La revisión automática no pasó: corrige antes de G3 (ver revision.md).")
    if approve:
        digest, files = fingerprint(case, wanted)
        pending = unfinished(case, files)
        if pending:
            raise GateError("Quedan partes sin completar en: " + ", ".join(pending))
    else:
        digest, files = "-", []
    stamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    record = {"decision": "aprobada" if approve else "rechazada", "by": person, "at": stamp,
              "hash": digest, "note": note, "simulated": simulated}
    gates = load_gates(case)
    gates[gate] = record
    write_json(os.path.join(case, "gates.json"), gates)
    _log(case, "\n## {} {} · {}\n- Decide: {}{}\n- Fecha: {}\n- Huella: `{}`\n- Archivos: {}\n- Nota: {}\n".format(
        gate, record["decision"], label, person, " (SIMULADA, solo para el ejemplo)" if simulated else "",
        stamp, digest, ", ".join(files) or "-", note or "-"))
    return record
