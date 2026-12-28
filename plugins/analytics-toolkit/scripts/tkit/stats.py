"""Estadística básica con la biblioteca estándar."""
import math
import os
import random
import statistics

from .case import GateError, read_json, require, write_json
from .sql import load_result


def describe(values):
    values = sorted(float(v) for v in values if v not in (None, ""))
    if not values:
        raise GateError("Sin valores para describir")

    def quantile(q):
        position = (len(values) - 1) * q
        low, high = int(math.floor(position)), int(math.ceil(position))
        return values[low] + (values[high] - values[low]) * (position - low)

    return {"n": len(values), "mean": statistics.mean(values), "median": quantile(0.5),
            "sd": statistics.stdev(values) if len(values) > 1 else 0.0,
            "p25": quantile(0.25), "p75": quantile(0.75), "min": values[0], "max": values[-1]}


def _normal_cdf(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def compare_proportions(x1, n1, x2, n2):
    """Prueba z de dos proporciones e intervalo de 95 % de la diferencia (p2 - p1)."""
    if min(n1, n2) <= 0 or not (0 <= x1 <= n1 and 0 <= x2 <= n2):
        raise GateError("Proporciones no válidas")
    p1, p2 = x1 / n1, x2 / n2
    pooled = (x1 + x2) / (n1 + n2)
    se_pooled = math.sqrt(pooled * (1 - pooled) * (1 / n1 + 1 / n2))
    z = (p2 - p1) / se_pooled if se_pooled else 0.0
    se = math.sqrt(p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2)
    return {"p1": p1, "p2": p2, "n1": n1, "n2": n2, "diff": p2 - p1,
            "ci_low": p2 - p1 - 1.96 * se, "ci_high": p2 - p1 + 1.96 * se,
            "p_value": 2 * (1 - _normal_cdf(abs(z))),
            "supuestos_ok": min(x1, n1 - x1, x2, n2 - x2) >= 10}


def compare_means(a, b, iterations=5000, seed=42):
    """Prueba de permutación para la diferencia de medias (b - a)."""
    a, b = [float(v) for v in a], [float(v) for v in b]
    if len(a) < 2 or len(b) < 2:
        raise GateError("Cada grupo necesita al menos 2 valores")
    observed = statistics.mean(b) - statistics.mean(a)
    rng, pooled, extreme = random.Random(seed), a + b, 0
    for _ in range(iterations):
        rng.shuffle(pooled)
        diff = statistics.mean(pooled[len(a):]) - statistics.mean(pooled[:len(a)])
        extreme += abs(diff) >= abs(observed) - 1e-12
    return {"mean1": statistics.mean(a), "mean2": statistics.mean(b), "diff": observed,
            "n1": len(a), "n2": len(b), "p_value": (extreme + 1) / (iterations + 1)}


def run_analyses(case):
    require(case, "G1", "G2")
    results = []
    for spec in read_json(os.path.join(case, "analisis.json")).get("analisis", []):
        rows = load_result(case, spec["query"])
        kind = spec["type"]
        if kind == "proportions":
            by_group = {r[spec["group_column"]]: r for r in rows}
            a, b = (by_group.get(g) for g in spec["groups"])
            if a is None or b is None:
                raise GateError("Grupos no encontrados en " + spec["query"])
            value = compare_proportions(a[spec["success"]], a[spec["total"]], b[spec["success"]], b[spec["total"]])
        elif kind == "means":
            groups = [[r[spec["column"]] for r in rows if r[spec["group_column"]] == g] for g in spec["groups"]]
            value = compare_means(*groups)
        elif kind == "describe":
            value = describe([r[spec["column"]] for r in rows])
        else:
            raise GateError("Tipo de análisis desconocido: " + kind)
        results.append(dict(value, id=spec["id"], type=kind))
    columns = sorted({k for r in results for k in r}, key=lambda k: (k != "id", k))
    write_json(os.path.join(case, "resultados", "estadistica.json"),
               {"consulta": "estadistica", "columns": columns, "rows": [[r.get(c) for c in columns] for r in results]})
    return results
