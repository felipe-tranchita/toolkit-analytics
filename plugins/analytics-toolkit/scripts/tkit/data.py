"""Lectura de CSV, perfilado y limpieza declarativa. Nunca escribe en datos/raw."""
import csv
import glob
import os

from .case import GateError, read_json, write_text


def write_csv(path, fields, rows):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def read_csv(path):
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def profile(case):
    """Perfilado de solo lectura de datos/raw."""
    paths = sorted(glob.glob(os.path.join(case, "datos", "raw", "*.csv")))
    if not paths:
        raise GateError("No hay archivos CSV en datos/raw")
    lines = ["# Perfil de datos", ""]
    for path in paths:
        rows = read_csv(path)
        name = os.path.basename(path)
        columns = list(rows[0].keys()) if rows else []
        exact = len(rows) - len({tuple(r.values()) for r in rows})
        lines += ["## {} ({} filas, {} filas repetidas exactas)".format(name, len(rows), exact), "",
                  "| columna | nulos | distintos | mínimo | máximo | valores (si son pocos) |",
                  "|---|---|---|---|---|---|"]
        for column in columns:
            values = [r[column] for r in rows if r[column] != ""]
            distinct = sorted(set(values))
            try:
                ordered = sorted(distinct, key=float)
            except ValueError:
                ordered = distinct
            common = ""
            if 0 < len(distinct) <= 20:
                common = ", ".join("`{}` ({})".format(v, values.count(v)) for v in distinct)
            lines.append("| {} | {} | {} | {} | {} | {} |".format(
                column, len(rows) - len(values), len(distinct),
                ordered[0] if ordered else "", ordered[-1] if ordered else "", common))
        dates = [c for c in columns if c.endswith("_date")]
        for first, second in zip(dates, dates[1:]):
            bad = sum(1 for r in rows if r[first] and r[second] and r[second] < r[first])
            if bad:
                lines.append("\n- Posible incoherencia: {} filas con `{}` anterior a `{}`.".format(bad, second, first))
        lines.append("")
    report = "\n".join(lines)
    write_text(os.path.join(case, "perfil.md"), report)
    return report


def cleaned(case):
    """Aplica limpieza.json en memoria. Devuelve ({tabla: (campos, filas)}, bitácora)."""
    tables = {}
    rules = read_json(os.path.join(case, "limpieza.json"))["tables"]
    log = ["# Bitácora de limpieza", "", "Los archivos de `datos/raw` no se modifican.", ""]
    for path in sorted(glob.glob(os.path.join(case, "datos", "raw", "*.csv"))):
        table = os.path.splitext(os.path.basename(path))[0]
        rows = read_csv(path)
        if not rows:
            raise GateError("Archivo sin filas: " + path)
        fields = list(rows[0].keys())
        spec = rules.get(table, {})
        log += ["## " + table, "", "| regla | filas afectadas |", "|---|---|", "| filas de entrada | {} |".format(len(rows))]
        for column, mapping in spec.get("normalize", {}).items():
            changed = 0
            for row in rows:
                if row[column] in mapping:
                    row[column], changed = mapping[row[column]], changed + 1
            log.append("| normalizar `{}` | {} |".format(column, changed))
        for column, value in spec.get("fill", {}).items():
            changed = 0
            for row in rows:
                if row[column] == "":
                    row[column], changed = value, changed + 1
            log.append("| rellenar `{}` vacío con `{}` | {} |".format(column, value, changed))
        keys = spec.get("dedupe_on")
        if keys:
            seen, unique = set(), []
            for row in rows:
                key = tuple(row[k] for k in keys)
                if key not in seen:
                    seen.add(key)
                    unique.append(row)
            log.append("| eliminar duplicados por {} | {} |".format(", ".join(keys), len(rows) - len(unique)))
            rows = unique
        for rule in spec.get("drop_if", []):
            kept = [r for r in rows if r[rule["column"]] != rule["equals"]]
            log.append("| excluir: {} | {} |".format(rule["reason"], len(rows) - len(kept)))
            rows = kept
        for rule in spec.get("drop_if_before", []):
            kept = [r for r in rows if not (r[rule["column"]] and r[rule["before"]]
                                            and r[rule["column"]] < r[rule["before"]])]
            log.append("| excluir: {} | {} |".format(rule["reason"], len(rows) - len(kept)))
            rows = kept
        log += ["| filas de salida | {} |".format(len(rows)), ""]
        tables[table] = (fields, rows)
    return tables, "\n".join(log)
