"""Consultas de solo lectura sobre los datos limpios, en SQLite en memoria."""
import os
import re
import sqlite3

from .case import GateError, find, read_json, read_text

ALLOWED = {sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ, sqlite3.SQLITE_FUNCTION,
           getattr(sqlite3, "SQLITE_RECURSIVE", 33)}
NAME = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def value(text):
    """Convierte números; conserva como texto los códigos con cero inicial."""
    if text == "":
        return None
    if isinstance(text, str) and re.match(r"-?0\d", text):
        return text
    for cast in (int, float):
        try:
            return cast(text)
        except (TypeError, ValueError):
            pass
    return text


def load_database(case, tables):
    """tables: {nombre: (campos, filas)}, tal como las deja data.cleaned."""
    connection = sqlite3.connect(":memory:")
    for table, (columns, rows) in tables.items():
        if not all(NAME.match(n) for n in [table] + columns):
            raise GateError("Nombre de tabla o columna no válido en " + table)
        connection.execute("CREATE TABLE {} ({})".format(table, ", ".join(columns)))
        connection.executemany("INSERT INTO {} VALUES ({})".format(table, ",".join("?" * len(columns))),
                               [[value(r[c]) for c in columns] for r in rows])
    params = read_json(os.path.join(case, "metricas.json"), {}).get("parametros", {})
    connection.execute("CREATE TABLE params (name, value)")
    connection.executemany("INSERT INTO params VALUES (?, ?)", list(params.items()))
    connection.commit()
    connection.set_authorizer(lambda action, *_: sqlite3.SQLITE_OK if action in ALLOWED else sqlite3.SQLITE_DENY)
    return connection


def run_select(connection, sql):
    try:
        cursor = connection.execute(sql)
        rows = [list(r) for r in cursor.fetchall()]
    except (sqlite3.Error, sqlite3.Warning) as error:
        raise GateError("Consulta rechazada (solo lectura, una sentencia): {}".format(error))
    return [d[0] for d in cursor.description], rows


def query_results(case, tables):
    """{nombre: {consulta, columns, rows}} para cada consultas/*.sql."""
    connection, results = load_database(case, tables), {}
    for path in find(case, "consultas/*.sql"):
        name = os.path.splitext(os.path.basename(path))[0]
        try:
            columns, rows = run_select(connection, read_text(os.path.join(case, path)))
        except GateError as error:
            raise GateError("{}: {}".format(path, error))
        results[name] = {"consulta": name, "columns": columns, "rows": rows}
    if not results:
        raise GateError("No hay consultas en consultas/")
    return results


def as_rows(result):
    return [dict(zip(result["columns"], row)) for row in result["rows"]]


def load_result(case, name):
    return as_rows(read_json(os.path.join(case, "resultados", name + ".json")))
