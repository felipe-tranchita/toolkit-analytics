"""Siguiente paso del caso, deducido de los archivos. Evita que la orquestación dependa de la memoria del modelo."""
import os

from .case import GateError, case_formats, case_routes, find, fingerprint, gate_patterns, read_json, review_fingerprint, status, unfinished
from .connect import SOURCES, pending, source_problems
from .intake import check
from .routes import WRITERS, uses_data
from .run import RUN_FILE, run_is_current



def _pending(case, gate):
    result = []
    for pattern in gate_patterns(case, gate):
        files = find(case, pattern)
        if (not files and not pattern.startswith("?")) or unfinished(case, files):
            result.append(pattern.lstrip("?"))
    return result


def next_step(case):
    """{paso, responsable, accion}. Un solo paso a la vez."""
    def step(name, who, action):
        return {"paso": name, "responsable": who, "accion": action}

    missing = check(case)[0]
    if missing or not find(case, "brief.md"):
        return step("entrevista", "intake", "Completar caso.json: " + ("; ".join(missing) or "ejecutar 'tk intake'"))
    gates, routes = status(case), case_routes(case)
    if gates["G1"]["state"] != "aprobada":
        files = _pending(case, "G1")
        if files:
            return step("definiciones", WRITERS[files[0]], "Escribir " + ", ".join(files))
        return step("G1", "persona", "Mostrar pregunta, alcance y definiciones; pedir aprobación")
    if gates["G2"]["state"] != "aprobada":
        if uses_data(routes) and find(case, SOURCES) and source_problems(case):
            return step("conexion", "data-engineer", "Corregir fuentes.json y extracciones/: " + source_problems(case)[0])
        if uses_data(routes) and pending(case):
            return step("extraccion", "persona", "Mostrar 'tk extract' (qué leerá y de dónde). Con su sí, 'tk extract --run'")
        if uses_data(routes) and not find(case, "datos/raw/*.csv"):
            return step("datos", "persona", "Copiar los CSV a datos/raw/, usar 'tk import' (Excel), o que data-engineer declare fuentes.json (base de datos)")
        if uses_data(routes) and not find(case, "perfil.md"):
            return step("perfil", "tk", "Ejecutar 'tk profile'")
        files = _pending(case, "G2")
        if files:
            who = WRITERS[files[0]]
            return step("plan", who, "Escribir " + ", ".join(f for f in files if WRITERS[f] == who))
        return step("G2", "persona", "Mostrar fuentes, limpieza, plan y consultas; pedir aprobación")
    if not run_is_current(case):
        return step("ejecucion", "tk", "Ejecutar 'tk run'")
    if gates["G3"]["state"] != "aprobada":
        files = [f for f in _pending(case, "G3") if f != "revision.json"]
        if files:
            who = WRITERS[files[0]]
            return step("resultado", who, "Escribir " + ", ".join(f for f in files if WRITERS[f] == who))
        report = read_json(os.path.join(case, "revision.json"), {})
        if report.get("huella") != review_fingerprint(case):
            return step("revision", "reviewer", "Ejecutar 'tk review' y revisar lo que el código no ve")
        if report.get("veredicto") != "aprobado":
            return step("correccion", "quien escribió el archivo observado", "Corregir lo que indica revision.md")
        return step("G3", "persona", "Mostrar resultados, límites y observaciones del reviewer; pedir aprobación")
    record = read_json(os.path.join(case, RUN_FILE), {})
    if record.get("g3") != gates["G3"].get("hash"):
        return step("entrega", "tk", "Ejecutar 'tk render' (formatos: {})".format(", ".join(case_formats(case))))
    if gates["G4"]["state"] != "aprobada":
        return step("cierre", "persona", "Ofrecer 'tk package'. Compartir fuera requiere G4")
    return step("fin", "persona", "La persona hace el envío")
