"""Métodos descriptivos y de diagnóstico, y registro de tipos de análisis. Biblioteca estándar."""
import math
import random
import statistics

from .case import GateError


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
    # Intervalo de Welch con cuantil t aproximado.
    va, vb = statistics.variance(a) / len(a), statistics.variance(b) / len(b)
    df = (va + vb) ** 2 / (va ** 2 / (len(a) - 1) + vb ** 2 / (len(b) - 1)) if va + vb else 1e9
    margin = (1.96 + 2.37 / df + 2.82 / df ** 2) * math.sqrt(va + vb)
    return {"mean1": statistics.mean(a), "mean2": statistics.mean(b), "diff": observed, "ci_low": observed - margin, "ci_high": observed + margin,
            "n1": len(a), "n2": len(b), "p_value": (extreme + 1) / (iterations + 1)}


def _ranks(values):
    order, ranks = sorted(range(len(values)), key=lambda i: values[i]), [0.0] * len(values)
    start = 0
    while start < len(order):
        end = start
        while end + 1 < len(order) and values[order[end + 1]] == values[order[start]]:
            end += 1
        for position in range(start, end + 1):
            ranks[order[position]] = (start + end) / 2
        start = end + 1
    return ranks


def pearson(a, b):
    ma, mb = statistics.mean(a), statistics.mean(b)
    spread = math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / spread if spread else 0.0


def correlation(rows, x, y):
    """Spearman: sirve para relaciones monótonas y resiste atípicos. Incluye Pearson para comparar."""
    pairs = [(r[x], r[y]) for r in rows if r[x] is not None and r[y] is not None]
    if len(pairs) < 4:
        raise GateError("Correlación: se necesitan al menos 4 pares")
    a, b = zip(*pairs)
    rho, n = pearson(_ranks(a), _ranks(b)), len(pairs)
    z, se = math.atanh(max(min(rho, 0.999999), -0.999999)), 1.06 / math.sqrt(n - 3)
    return {"n": n, "rho": rho, "pearson": pearson(a, b), "ci_low": math.tanh(z - 1.96 * se),
            "ci_high": math.tanh(z + 1.96 * se), "p_value": 2 * (1 - _normal_cdf(abs(z / se))), "supuestos_ok": n >= 25}


def concentration(rows, group, value, target=0.8):
    """Pareto medido: cuántos grupos reúnen el objetivo. No da por hecho el 80/20."""
    items = sorted(((r[group], r[value] or 0) for r in rows), key=lambda i: -i[1])
    total = sum(v for _, v in items)
    if total <= 0 or min(v for _, v in items) < 0:
        raise GateError("Concentración: los valores deben ser positivos")
    detail, running, needed = [], 0.0, None
    for number, (name, amount) in enumerate(items, 1):
        running += amount / total
        if needed is None and running >= target - 1e-12:
            needed = number
        detail.append([name, amount, amount / total, running])
    share = needed / len(items)
    return ({"n": len(items), "objetivo": target, "grupos_necesarios": needed, "parte_de_grupos": share,
             "parte_mayor": detail[0][2], "concentrado": int(share <= 0.4)},
            {"columns": ["id", "valor", "parte", "acumulado"], "rows": detail})


def mix_effect(rows, group, numerator0, denominator0, numerator1, denominator1):
    """Separa el cambio de una tasa en efecto mezcla (cambia el peso) y efecto tasa (cambia el desempeño)."""
    total0, total1 = sum(r[denominator0] for r in rows), sum(r[denominator1] for r in rows)
    if min(total0, total1) <= 0:
        raise GateError("Efecto mezcla: denominadores en cero")
    before = sum(r[numerator0] for r in rows) / total0
    after, detail = sum(r[numerator1] for r in rows) / total1, []
    for row in rows:
        w0, w1 = row[denominator0] / total0, row[denominator1] / total1
        r0 = row[numerator0] / row[denominator0] if row[denominator0] else None
        r1 = row[numerator1] / row[denominator1] if row[denominator1] else None
        r0, r1 = (r1 if r0 is None else r0), (r0 if r1 is None else r1)
        if r0 is None:
            continue
        detail.append([row[group], (w1 - w0) * ((r0 + r1) / 2 - before), (r1 - r0) * (w0 + w1) / 2])
    # Con pesos medios, mezcla + tasa explican el cambio completo.
    return ({"tasa_inicial": before, "tasa_final": after, "diff": after - before,
             "efecto_mezcla": sum(d[1] for d in detail), "efecto_tasa": sum(d[2] for d in detail)},
            {"columns": ["id", "efecto_mezcla", "efecto_tasa"], "rows": detail})


def _two_groups(rows, spec):
    by_group = {r[spec["group_column"]]: r for r in rows}
    a, b = (by_group.get(g) for g in spec["groups"])
    if a is None or b is None:
        raise GateError("Grupos no encontrados en " + spec["query"])
    return compare_proportions(a[spec["success"]], a[spec["total"]], b[spec["success"]], b[spec["total"]]), None


def _means(rows, spec):
    groups = [[r[spec["column"]] for r in rows if r[spec["group_column"]] == g and r[spec["column"]] is not None]
              for g in spec["groups"]]
    return compare_means(*groups), None


def _price_volume_mix(rows, spec):
    from .finance import price_volume_mix
    return price_volume_mix(rows, spec["group_column"], spec["units0"], spec["revenue0"], spec["units1"], spec["revenue1"])


# tipo: (campos obligatorios además de id, type y query, función(rows, spec) -> (resumen, detalle o None))
METHODS = {
    "describe": (("column",), lambda rows, s: (describe([r[s["column"]] for r in rows]), None)),
    "proportions": (("group_column", "groups", "success", "total"), _two_groups),
    "means": (("group_column", "groups", "column"), _means),
    "correlation": (("x", "y"), lambda rows, s: (correlation(rows, s["x"], s["y"]), None)),
    "concentration": (("group_column", "column"),
                      lambda rows, s: concentration(rows, s["group_column"], s["column"], s.get("target", 0.8))),
    "mix_effect": (("group_column", "num0", "den0", "num1", "den1"),
                   lambda rows, s: mix_effect(rows, s["group_column"], s["num0"], s["den0"], s["num1"], s["den1"])),
    "price_volume_mix": (("group_column", "units0", "revenue0", "units1", "revenue1"), _price_volume_mix),
}


def methods():
    from .models import METHODS as advanced
    return dict(METHODS, **advanced)


def _values(item, results, params):
    """Los campos pueden señalar un parámetro {param} o una celda {query, where, column}, en vez de copiar el número."""
    from .sql import as_rows
    ready = {}
    for key, content in item.items():
        if isinstance(content, dict) and "param" in content:
            content = params[content["param"]]
        elif isinstance(content, dict) and "query" in content:
            found = [r for r in as_rows(results[content["query"]]) if all(r.get(k) == v for k, v in content.get("where", {}).items())]
            if len(found) != 1:
                raise GateError("analisis.json: '{}' de '{}' debe señalar una sola celda".format(key, item["id"]))
            content = found[0][content["column"]]
        ready[key] = content
    return ready


def analysis_problems(spec, queries):
    found, seen, known = [], set(), methods()
    for item in spec.get("analisis", []):
        label = "analisis.json: '{}'".format(item.get("id"))
        if not item.get("id") or item["id"] in seen:
            found.append(label + " sin id o con id repetido")
        seen.add(item.get("id"))
        if item.get("type") not in known:
            found.append("{} usa un tipo desconocido. Usa: {}".format(label, ", ".join(known)))
            continue
        if not item.get("pregunta"):
            found.append(label + " no dice qué 'pregunta' responde")
        found += ["{} necesita '{}'".format(label, k) for k in known[item["type"]][0] if item.get(k) in (None, "", [])]
        # Un análisis puede partir del detalle de otro declarado antes.
        if item.get("query") not in list(queries) + ["detalle_" + str(i) for i in seen - {item["id"]}]:
            found.append("{} usa la consulta '{}', que no existe".format(label, item.get("query")))
    return found


def _adjust(results):
    """Holm: corrige los valores p cuando un caso hace varias pruebas."""
    tests = sorted((r for r in results if "p_value" in r), key=lambda r: r["p_value"])
    highest = 0.0
    for index, row in enumerate(tests):
        highest = max(highest, min(1.0, row["p_value"] * (len(tests) - index)))
        row["p_ajustado"] = highest


def analyze(spec, results, params=None):
    """{nombre: resultado}: un resumen común en 'estadistica' y el detalle de cada análisis en 'detalle_<id>'."""
    from .sql import as_rows
    summaries, output, known = [], {}, methods()
    for item in spec.get("analisis", []):
        try:
            available = dict(results, **output)
            summary, detail = known[item["type"]][1](as_rows(available[item["query"]]), _values(item, available, params or {}))
        except KeyError as error:
            raise GateError("analisis.json: '{}' usa una columna, consulta o parámetro que no existe: {}".format(item["id"], error))
        except (TypeError, ValueError, ZeroDivisionError) as error:
            raise GateError("analisis.json: '{}' no se pudo calcular: {}".format(item["id"], error))
        summaries.append(dict(summary, id=item["id"], type=item["type"]))
        # Lo que se calcula sobre un modelo no apto tampoco es apto.
        if any(s.get("apto") == 0 and item["query"] == "detalle_" + s["id"] for s in summaries):
            summaries[-1]["apto"] = 0
        if detail:
            output["detalle_" + item["id"]] = dict(detail, consulta="detalle_" + item["id"])
    _adjust(summaries)
    if summaries:
        columns = sorted({k for r in summaries for k in r}, key=lambda k: (k != "id", k))
        output["estadistica"] = {"consulta": "estadistica", "columns": columns,
                                 "rows": [[r.get(c) for c in columns] for r in summaries]}
    return output
