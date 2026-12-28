"""Ejecuta consultas/*.sql sobre los datos limpios en SQLite en memoria, solo lectura."""
import glob
import hashlib
import os
import re
import sqlite3

from .case import GateError, case_routes, fingerprint, read_json, require, write_json
from .data import read_csv
from .routes import patterns

ALLOWED = {sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ, sqlite3.SQLITE_FUNCTION,
           getattr(sqlite3, "SQLITE_RECURSIVE", 33)}
NAME = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def _value(text):
    if text == "":
        return None
    for cast in (int, float):
        try:
            return cast(text)
        except ValueError:
            pass
    return text


def load_database(case):
    connection = sqlite3.connect(":memory:")
    paths = sorted(glob.glob(os.path.join(case, "datos", "limpios", "*.csv")))
    if not paths:
        raise GateError("No hay datos limpios: ejecuta primero 'clean'.")
    for path in paths:
        table = os.path.splitext(os.path.basename(path))[0]
        rows = read_csv(path)
        columns = list(rows[0].keys())
        if not all(NAME.match(n) for n in [table] + columns):
            raise GateError("Nombre de tabla o columna no válido en " + path)
        connection.execute("CREATE TABLE {} ({})".format(table, ", ".join(columns)))
        connection.executemany("INSERT INTO {} VALUES ({})".format(table, ",".join("?" * len(columns))),
                               [[_value(r[c]) for c in columns] for r in rows])
    params = read_json(os.path.join(case, "metricas.json"), {}).get("parametros", {})
    connection.execute("CREATE TABLE params (name, value)")
    connection.executemany("INSERT INTO params VALUES (?, ?)", list(params.items()))
    connection.commit()
    connection.set_authorizer(lambda action, *_: sqlite3.SQLITE_OK if action in ALLOWED else sqlite3.SQLITE_DENY)
    return connection


def run_select(connection, sql):
    try:
        cursor = connection.execute(sql)
    except (sqlite3.Error, sqlite3.Warning) as error:
        raise GateError("Consulta rechazada (solo lectura, una sentencia): {}".format(error))
    columns = [d[0] for d in cursor.description]
    return columns, [list(r) for r in cursor.fetchall()]


def run_queries(case):
    require(case, "G1", "G2")
    if "consultas/*.sql" not in patterns(case_routes(case), "G2"):
        raise GateError("Esta ruta no aprueba consultas en G2: agrega 'data-analyst' o 'data-engineer' a las rutas del caso.")
    connection = load_database(case)
    paths = sorted(glob.glob(os.path.join(case, "consultas", "*.sql")))
    if not paths:
        raise GateError("No hay consultas en consultas/")
    data_hash = fingerprint(case, ["datos/limpios/*.csv"])[0]
    summary = []
    for path in paths:
        name = os.path.splitext(os.path.basename(path))[0]
        with open(path, encoding="utf-8") as handle:
            sql = handle.read()
        columns, rows = run_select(connection, sql)
        write_json(os.path.join(case, "resultados", name + ".json"),
                   {"consulta": name, "sql_hash": hashlib.sha256(sql.encode("utf-8")).hexdigest()[:12],
                    "datos_hash": data_hash, "columns": columns, "rows": rows})
        summary.append((name, columns, rows))
    return summary


def load_result(case, name):
    data = read_json(os.path.join(case, "resultados", name + ".json"))
    return [dict(zip(data["columns"], row)) for row in data["rows"]]
