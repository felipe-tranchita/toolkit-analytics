"""Pruebas de datos declaradas en calidad.json, sobre tablas limpias y resultados de consultas."""
import datetime

from .case import GateError
from .sql import as_rows, value

RULES = {
    "unico": ("tabla", "columnas"), "no_nulo": ("tabla", "columnas"), "valores": ("tabla", "columna", "permitidos"),
    "rango": ("tabla", "columna"), "referencia": ("tabla", "columna", "a_tabla", "a_columna"),
    "frescura": ("tabla", "columna", "fecha_corte", "dias_max"), "recalculo": ("tabla", "columna", "origen", "operacion"),
    "suma_igual": ("tabla", "columna", "a_tabla", "a_columna"), "decreciente": ("tabla", "columnas"),
}
OPERATIONS = ("contar", "contar_distintos", "sumar")


def rule_problems(spec):
    found, seen = [], set()
    for rule in spec.get("pruebas", []):
        label = "calidad.json: '{}'".format(rule.get("id"))
        if not rule.get("id") or rule["id"] in seen:
            found.append(label + " sin id o con id repetido")
        seen.add(rule.get("id"))
        if rule.get("tipo") not in RULES:
            found.append("{} usa un tipo desconocido. Usa: {}".format(label, ", ".join(RULES)))
            continue
        found += ["{} necesita '{}'".format(label, k) for k in RULES[rule["tipo"]] if rule.get(k) in (None, "", [])]
        if rule["tipo"] == "recalculo" and rule.get("operacion") not in OPERATIONS:
            found.append("{} usa operacion: {}".format(label, ", ".join(OPERATIONS)))
        if rule.get("gravedad", "error") not in ("error", "aviso"):
            found.append(label + " usa gravedad 'error' o 'aviso'")
    return found or ([] if spec.get("pruebas") else ["calidad.json: no hay pruebas"])


def _day(text):
    return datetime.date.fromisoformat(str(text)[:10])


def _matches(row, where, params):
    for key, expected in where.items():
        if key == "dias_entre":
            start, end, limit = expected
            if not (row.get(start) and row.get(end)):
                return False
            if not 0 <= (_day(row[end]) - _day(row[start])).days <= params.get(limit, limit):
                return False
        elif expected == "no_nulo":
            if row.get(key) is None:
                return False
        elif row.get(key) != expected:
            return False
    return True


def _recalculate(rows, rule, params):
    rows = [r for r in rows if _matches(r, rule.get("donde", {}), params)]
    if rule["operacion"] == "contar":
        return len(rows)
    values = [r[rule["campo"]] for r in rows if r[rule["campo"]] is not None]
    return len(set(values)) if rule["operacion"] == "contar_distintos" else sum(values)


def _failures(rule, tables, params):
    """(revisadas, fallas, detalle)."""
    rows, kind = tables[rule["tabla"]], rule["tipo"]
    columns = rule.get("columnas") or [rule.get("columna")]
    if kind == "unico":
        keys = [tuple(r[c] for c in columns) for r in rows]
        return len(rows), len(keys) - len(set(keys)), ""
    if kind == "no_nulo":
        return len(rows), sum(1 for r in rows if any(r[c] is None for c in columns)), ""
    values = [r[columns[0]] for r in rows if r[columns[0]] is not None]
    if kind == "valores":
        wrong = [v for v in values if v not in rule["permitidos"]]
        return len(values), len(wrong), ", ".join(sorted({str(v) for v in wrong})[:5])
    if kind == "rango":
        low, high = rule.get("minimo", float("-inf")), rule.get("maximo", float("inf"))
        return len(values), sum(1 for v in values if not low <= v <= high), ""
    if kind == "frescura":
        if not values:
            return 0, 1, "sin fechas"
        age = (_day(rule["fecha_corte"]) - max(_day(v) for v in values)).days
        return len(values), int(age > rule["dias_max"]), "antigüedad: {} días".format(age)
    if kind == "decreciente":
        return len(rows), sum(1 for r in rows if any((r[a] or 0) < (r[b] or 0) for a, b in zip(columns, columns[1:]))), ""
    if kind == "referencia":
        known = {r[rule["a_columna"]] for r in tables[rule["a_tabla"]]}
        return len(values), sum(1 for v in values if v not in known), ""
    if kind == "suma_igual":
        found, expected = sum(values), sum(r[rule["a_columna"]] or 0 for r in tables[rule["a_tabla"]])
    else:
        found, expected = sum(values), _recalculate(tables[rule["origen"]], rule, params)
    return len(rows), int(abs(found - expected) > rule.get("tolerancia", 0.01)), "{} contra {}".format(
        round(found, 4), round(expected, 4))


def evaluate(spec, clean, results, params):
    """Resultado tabular de todas las pruebas."""
    tables = {name: [{k: value(v) for k, v in r.items()} for r in rows] for name, (_, rows) in clean.items()}
    tables.update({name: as_rows(result) for name, result in results.items()})
    output = []
    for rule in spec.get("pruebas", []):
        try:
            checked, failed, detail = _failures(rule, tables, params)
        except KeyError as error:
            raise GateError("calidad.json: '{}' usa una tabla o columna que no existe: {}".format(rule["id"], error))
        except (TypeError, ValueError) as error:
            raise GateError("calidad.json: '{}' no se pudo evaluar: {}".format(rule["id"], error))
        state = "pasa" if not failed else ("aviso" if rule.get("gravedad") == "aviso" else "falla")
        output.append([rule["id"], rule["tipo"], rule["tabla"], checked, failed, state, detail])
    return {"consulta": "calidad", "columns": ["id", "tipo", "tabla", "revisadas", "fallas", "estado", "detalle"], "rows": output}
