"""Ejecución única del plan aprobado. La revisión la repite en memoria y compara: así se detecta cualquier desvío."""
import datetime
import json
import math
import os

from . import VERSION
from .case import GateError, find, read_json, require, status, write_json, write_text
from .data import cleaned, write_csv
from .finance import business_case, sensitivity, tree_result
from .quality import evaluate
from .routes import uses_data
from .case import case_routes
from .sql import query_results
from .stats import analyze

RUN_FILE = "ejecucion.json"


def stable(value):
    """Redondea a 12 cifras: las últimas cambian entre versiones de Python y sistemas, y con ellas la huella aprobada."""
    if isinstance(value, float):
        return round(float("{:.12g}".format(value)), 12) if math.isfinite(value) else value
    if isinstance(value, dict):
        return {k: stable(v) for k, v in value.items()}
    return [stable(v) for v in value] if isinstance(value, (list, tuple)) else value


def same(one, two):
    """Igualdad de resultados que tolera el error de redondeo de la máquina, nada más."""
    numbers = [isinstance(v, (int, float)) and not isinstance(v, bool) for v in (one, two)]
    if all(numbers):
        return one == two or math.isclose(one, two, rel_tol=1e-9, abs_tol=1e-9)
    if isinstance(one, dict) and isinstance(two, dict):
        return one.keys() == two.keys() and all(same(one[k], two[k]) for k in one)
    if isinstance(one, list) and isinstance(two, list):
        return len(one) == len(two) and all(map(same, one, two))
    return one == two


def compute(case):
    """(tablas limpias, bitácora, {nombre: resultado}) sin escribir nada."""
    clean, log, results = {}, "", {}
    params = read_json(os.path.join(case, "metricas.json"), {}).get("parametros", {})
    if uses_data(case_routes(case)):
        clean, log = cleaned(case)
        results = query_results(case, clean)
        results.update(analyze(read_json(os.path.join(case, "analisis.json"), {}), results, params))
        if find(case, "calidad.json"):
            results["calidad"] = evaluate(read_json(os.path.join(case, "calidad.json")), clean, results, params)
    if find(case, "caso_negocio.json"):
        spec = read_json(os.path.join(case, "caso_negocio.json"))
        results["caso_negocio"] = business_case(spec)
        if spec.get("arbol_decision"):
            results["arbol_decision"] = tree_result(spec["arbol_decision"])
        if spec.get("sensibilidad"):
            results["sensibilidad"] = sensitivity(spec)
    return clean, log, stable(results)


def execute(case):
    require(case, "G1", "G2")
    clean, log, results = compute(case)
    for name, (fields, rows) in clean.items():
        write_csv(os.path.join(case, "datos", "limpios", name + ".csv"), fields, rows)
    if log:
        write_text(os.path.join(case, "bitacora_limpieza.md"), log)
    for stale in find(case, "resultados/*.json"):
        os.remove(os.path.join(case, stale))
    for name, result in results.items():
        write_json(os.path.join(case, "resultados", name + ".json"), result)
    write_json(os.path.join(case, RUN_FILE), {"g2": status(case)["G2"]["hash"], "version": VERSION,
                                              "fecha": datetime.datetime.now().strftime("%Y-%m-%d %H:%M")})
    return results


def run_is_current(case):
    record = read_json(os.path.join(case, RUN_FILE), {})
    return bool(record) and record.get("g2") == status(case)["G2"].get("hash") and record.get("version") == VERSION


def drift(case):
    """Diferencias entre los resultados guardados y repetir el plan aprobado."""
    if not run_is_current(case):
        return ["la ejecución no corresponde al plan aprobado o a esta versión del toolkit: ejecuta 'run'"]
    try:
        expected = compute(case)[2]
    except GateError as error:
        return [str(error)]
    stored = {os.path.splitext(os.path.basename(p))[0]: read_json(os.path.join(case, p)) for p in find(case, "resultados/*.json")}
    found = ["{}: falta el resultado".format(n) for n in expected if n not in stored]
    found += ["{}: resultado que ningún plan aprobado produce".format(n) for n in stored if n not in expected]
    found += ["{}: el resultado guardado no coincide con repetir el plan".format(n) for n in expected
              if n in stored and not same(json.loads(json.dumps(expected[n])), stored[n])]
    return found
