"""Caso de negocio, árbol de decisión y variación precio-volumen-mezcla."""
from .case import GateError

SCENARIOS = ("pesimista", "base", "optimista")


def _number(block, key, label):
    item = block.get(key)
    if not isinstance(item, dict) or not isinstance(item.get("valor"), (int, float)):
        raise GateError("caso_negocio.json: {} necesita '{}' como {{valor, fuente}} o {{valor, supuesto}}".format(label, key))
    if not item.get("fuente") and not item.get("supuesto"):
        raise GateError("caso_negocio.json: '{}' de {} no dice su fuente ni si es supuesto".format(key, label))
    return item["valor"]


def _flows(option, scale, months, monthly_rate):
    start = int(option.get("mes_inicio_beneficio", 1))
    investment = _number(option, "inversion", option["id"]) * scale["costo"]
    cost = _number(option, "costo_mensual", option["id"]) * scale["costo"]
    benefit = _number(option, "beneficio_mensual", option["id"]) * scale["beneficio"]
    factors = [1 / (1 + monthly_rate) ** m for m in range(1, months + 1)]
    pv_benefit = sum(benefit * f for m, f in enumerate(factors, 1) if m >= start)
    pv_cost = investment + sum(cost * f for f in factors)
    balance, payback = -investment, None
    for month in range(1, months + 1):
        balance += (benefit if month >= start else 0) - cost
        if balance >= 0 and payback is None:
            payback = month
        elif balance < 0:
            payback = None
    return {"inversion": investment, "van": pv_benefit - pv_cost, "retorno": (pv_benefit - pv_cost) / pv_cost if pv_cost else None,
            "recuperacion_meses": payback, "beneficio_minimo": pv_cost / pv_benefit if pv_benefit else None}


def business_case(spec):
    """Una fila por opción y escenario. 'beneficio_minimo': parte del beneficio que basta para no perder."""
    months, rate, options = spec.get("horizonte_meses"), spec.get("tasa_descuento_anual"), spec.get("opciones", [])
    if not isinstance(months, int) or months < 1 or not isinstance(rate, (int, float)) or rate < 0:
        raise GateError("caso_negocio.json: faltan 'horizonte_meses' (entero) o 'tasa_descuento_anual'")
    if len(options) < 2:
        raise GateError("caso_negocio.json: compara al menos dos opciones, una de ellas 'no hacer nada' o la situación actual")
    scales = spec.get("escenarios", {})
    if set(scales) != set(SCENARIOS):
        raise GateError("caso_negocio.json: define los escenarios " + ", ".join(SCENARIOS))
    monthly, rows = (1 + rate) ** (1 / 12) - 1, []
    for option in options:
        for name in SCENARIOS:
            values = _flows(option, scales[name], months, monthly)
            rows.append(["{}_{}".format(option["id"], name), option["nombre"], name] + list(values.values()))
    return {"consulta": "caso_negocio", "columns": ["id", "opcion", "escenario", "inversion", "van", "retorno",
                                                    "recuperacion_meses", "beneficio_minimo"], "rows": rows}


def sensitivity(spec):
    """VAN en el escenario base al mover cada monto, uno a la vez. Ordena por lo que más cambia la decisión."""
    swing, rows = spec["sensibilidad"], []
    if not isinstance(swing, (int, float)) or not 0 < swing < 1:
        raise GateError("caso_negocio.json: 'sensibilidad' es una parte entre 0 y 1, por ejemplo 0.2")
    position = {name: i for i, name in enumerate(business_case(spec)["columns"])}
    for number, option in enumerate(spec["opciones"]):
        for key in ("inversion", "costo_mensual", "beneficio_mensual"):
            results = []
            for factor in (1 - swing, 1 + swing):
                changed = [dict(o, **{key: dict(o[key], valor=o[key]["valor"] * factor)}) if i == number else o for i, o in enumerate(spec["opciones"])]
                table = business_case(dict(spec, opciones=changed))["rows"]
                results.append(next(r for r in table if r[0] == option["id"] + "_base")[position["van"]])
            rows.append(["{}_{}".format(option["id"], key), option["nombre"], key, min(results), max(results), max(results) - min(results), int(min(results) < 0 < max(results))])
    return {"consulta": "sensibilidad", "columns": ["id", "opcion", "monto", "van_minimo", "van_maximo", "rango", "cambia_signo"], "rows": sorted(rows, key=lambda r: -r[5])}


def decision_tree(node):
    """Valor esperado. Nodo: {nombre, valor} | {nombre, azar: [{probabilidad, nodo}]} | {nombre, opciones: [nodo]}."""
    if "azar" in node:
        chances = [b.get("probabilidad", 0) for b in node["azar"]]
        if abs(sum(chances) - 1) > 1e-6 or min(chances) < 0:
            raise GateError("Árbol de decisión: las probabilidades de '{}' no suman 1".format(node["nombre"]))
        return sum(b["probabilidad"] * decision_tree(b["nodo"]) for b in node["azar"])
    if "opciones" in node:
        return max(decision_tree(o) for o in node["opciones"])
    if not isinstance(node.get("valor"), (int, float)):
        raise GateError("Árbol de decisión: '{}' necesita valor, azar u opciones".format(node.get("nombre")))
    return node["valor"]


def tree_result(node):
    rows = [[o["nombre"], decision_tree(o)] for o in node.get("opciones", [])]
    if len(rows) < 2:
        raise GateError("Árbol de decisión: la raíz necesita dos o más opciones")
    return {"consulta": "arbol_decision", "columns": ["id", "valor_esperado"], "rows": sorted(rows, key=lambda r: -r[1])}


def price_volume_mix(rows, group, units0, revenue0, units1, revenue1):
    """Descompone el cambio de ingreso. Volumen + mezcla + precio = cambio total, exacto."""
    total0, total1 = sum(r[units0] for r in rows), sum(r[units1] for r in rows)
    income0 = sum(r[revenue0] for r in rows)
    if total0 <= 0 or total1 <= 0:
        raise GateError("Variación: las unidades de ambos periodos deben ser mayores que cero")
    average, detail = income0 / total0, []
    for row in rows:
        price0 = row[revenue0] / row[units0] if row[units0] else None
        price1 = row[revenue1] / row[units1] if row[units1] else None
        base = price0 if price0 is not None else (price1 or 0)
        volume = (total1 - total0) * (row[units0] / total0) * base
        mix = (row[units1] - row[units0] * total1 / total0) * base
        price = (price1 - base) * row[units1] if price1 is not None else 0
        detail.append([row[group], volume, mix, price, row[revenue1] - row[revenue0]])
    sums = [sum(r[i] for r in detail) for i in range(1, 5)]
    summary = {"inicial": income0, "volumen": sums[0], "mezcla": sums[1], "precio": sums[2],
               "cambio": sums[3], "final": income0 + sums[3], "precio_promedio_inicial": average}
    return summary, {"columns": ["id", "volumen", "mezcla", "precio", "cambio"], "rows": detail}
