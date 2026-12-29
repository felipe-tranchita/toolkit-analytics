"""Extracción de solo lectura desde una base hacia datos/raw. Nunca recibe, guarda ni muestra credenciales."""
import csv
import datetime
import hashlib
import io
import os
import re
import shutil
import sqlite3
import subprocess
from urllib.parse import quote

from .case import GateError, find, read_json, read_text, require, write_json
from .plan import bare, lint_sql
from .sql import NAME, run_select

SOURCES, LOG = "fuentes.json", os.path.join("datos", "extraccion.json")
ENGINES = {"sqlite": ("archivo",), "postgresql": ("servicio",), "bigquery": ("proyecto",)}
OPTIONAL = {"motor", "maximo_filas", "segundos", "maximo_gb"}
SECRET = re.compile(r"password|passwd|contrase|token|secret|api_?key|://[^/\s]*:[^/\s]*@|BEGIN [A-Z ]*PRIVATE KEY", re.I)


def _digest(text):
    return hashlib.sha256(text.replace("\r\n", "\n").encode("utf-8")).hexdigest()[:12]


def _query(case, table):
    return read_text(os.path.join(case, "extracciones", table + ".sql"))


def _raw(case, table):
    return os.path.join(case, "datos", "raw", table + ".csv")


def source_problems(case):
    """Errores de fuentes.json y de extracciones/*.sql, sin conectarse a nada."""
    files = [os.path.splitext(os.path.basename(f))[0] for f in find(case, "extracciones/*.sql")]
    if not find(case, SOURCES):
        return ["extracciones/ necesita fuentes.json"] if files else []
    text, spec = read_text(os.path.join(case, SOURCES)), read_json(os.path.join(case, SOURCES))
    if SECRET.search(text):
        return ["fuentes.json parece tener una credencial: quítala y cámbiala en su origen"]
    connections, wanted, found = spec.get("conexiones", {}), spec.get("extracciones", {}), []
    for name, item in connections.items():
        needed = ENGINES.get(item.get("motor"))
        if not needed:
            found.append("fuentes.json: '{}' usa un motor desconocido. Hay: {}".format(name, ", ".join(ENGINES)))
            continue
        found += ["fuentes.json: a '{}' le falta '{}'".format(name, k) for k in needed if not item.get(k)]
        found += ["fuentes.json: '{}' tiene un campo no admitido, '{}'".format(name, k) for k in item if k not in OPTIONAL | set(needed)]
        found += ["fuentes.json: '{}' de '{}' debe ser un número mayor que cero".format(k, name) for k in ("maximo_filas", "segundos", "maximo_gb")
                  if k in item and (isinstance(item[k], bool) or not isinstance(item[k], (int, float)) or item[k] <= 0)]
    found += ["extracciones/{}.sql no está en fuentes.json".format(f) for f in files if f not in wanted]
    for table, connection in wanted.items():
        if not NAME.match(table):
            found.append("fuentes.json: nombre de tabla no válido, '{}'".format(table))
        elif connection not in connections:
            found.append("fuentes.json: '{}' usa una conexión que no existe, '{}'".format(table, connection))
        elif table not in files:
            found.append("Falta extracciones/{}.sql".format(table))
        else:
            sql = _query(case, table)
            errors = lint_sql(sql)[0]
            if "\\" in sql or "#" in sql:
                errors.append("no uses barra invertida ni '#': cambian de sentido según el motor")
            if re.search(r"\binto\b", bare(sql), re.I):
                errors.append("SELECT INTO crea una tabla")
            found += ["extracciones/{}.sql: {}".format(table, e) for e in errors]
    return found


def pending(case):
    """Tablas declaradas que aún no están en datos/raw."""
    return [t for t in read_json(os.path.join(case, SOURCES), {}).get("extracciones", {}) if not os.path.exists(_raw(case, t))]


def drift_problems(case):
    """El CSV debe venir de la consulta que se va a aprobar."""
    log, found = read_json(os.path.join(case, LOG), {}), []
    for table in read_json(os.path.join(case, SOURCES), {}).get("extracciones", {}):
        if not os.path.exists(_raw(case, table)):
            found.append("Falta extraer '{}': usa 'tk extract'".format(table))
        elif table not in log:
            found.append("datos/raw/{}.csv no salió de 'tk extract'".format(table))
        elif find(case, "extracciones/{}.sql".format(table)) and log[table]["consulta"] != _digest(_query(case, table)):
            found.append("extracciones/{0}.sql cambió después de extraer: aparta datos/raw/{0}.csv y repite 'tk extract'".format(table))
        elif log[table]["datos"] != _digest(read_text(_raw(case, table))):
            found.append("datos/raw/{}.csv cambió después de extraer".format(table))
    return found


def _command(program, arguments, seconds, extra=None):
    path = shutil.which(program)
    if not path:
        raise GateError("No encuentro '{}'. Instálalo con permiso de la persona, o exporta el CSV a datos/raw".format(program))
    if path.lower().endswith((".cmd", ".bat")):
        raise GateError("En Windows '{}' es un script que altera la consulta: exporta el CSV a datos/raw".format(program))
    try:
        done = subprocess.run([path] + arguments, env=dict(os.environ, **(extra or {})), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, timeout=seconds, encoding="utf-8")
    except subprocess.TimeoutExpired:
        raise GateError("La extracción superó {} segundos: filtra más o pide otro límite".format(seconds))
    if done.returncode:
        raise GateError("{} respondió: {}".format(program, (done.stderr or done.stdout).strip()[:300]))
    return done


def _sqlite(case, item, sql, limit, seconds):
    path = os.path.abspath(os.path.join(case, os.path.expanduser(item["archivo"])))
    if not os.path.isfile(path):
        raise GateError("No existe la base " + path)
    connection = sqlite3.connect("file:{}?mode=ro".format(quote(path)), uri=True)
    try:
        allowed = {sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ, sqlite3.SQLITE_FUNCTION, getattr(sqlite3, "SQLITE_RECURSIVE", 33)}
        connection.set_authorizer(lambda action, *_: sqlite3.SQLITE_OK if action in allowed else sqlite3.SQLITE_DENY)
        end = datetime.datetime.now() + datetime.timedelta(seconds=seconds)
        connection.set_progress_handler(lambda: datetime.datetime.now() > end, 100000)
        columns, rows = run_select(connection, sql)
    finally:
        connection.close()
    return columns, [["" if v is None else v for v in row] for row in rows]


def _parse(text):
    rows = list(csv.reader(io.StringIO(text)))
    if not rows:
        raise GateError("La fuente no devolvió encabezados")
    return rows[0], rows[1:]


def _postgresql(case, item, sql, limit, seconds):
    # La transacción de solo lectura la impone el servidor, aunque la configuración del servicio diga otra cosa.
    steps = ["BEGIN TRANSACTION READ ONLY", "SET LOCAL statement_timeout = {}".format(int(seconds * 1000)), sql, "ROLLBACK"]
    arguments = ["-X", "-q", "-w", "--csv", "-v", "ON_ERROR_STOP=1"] + [a for s in steps for a in ("-c", s)]
    return _parse(_command("psql", arguments, seconds + 30, {"PGSERVICE": item["servicio"]}).stdout)


def _bq(item, options, sql):
    return ["--quiet", "--format=csv", "--project_id=" + item["proyecto"], "query", "--use_legacy_sql=false"] + options + [sql]


def bigquery_bytes(item, sql):
    """Bytes que leería la consulta, según el simulacro del servicio. Si no se entiende la respuesta, no se sigue."""
    done = _command("bq", _bq(item, ["--dry_run"], sql), 120)
    match = re.search(r'(\d+) bytes|"?totalBytesProcessed"?\s*:\s*"?(\d+)', done.stdout + done.stderr)
    if not match:
        raise GateError("No pude leer el costo del simulacro de BigQuery: no se ejecuta")
    return int(match.group(1) or match.group(2))


def _bigquery(case, item, sql, limit, seconds):
    ceiling, needed = int(item.get("maximo_gb", 1) * 10 ** 9), bigquery_bytes(item, sql)
    if needed > ceiling:
        raise GateError("La consulta leería {:.2f} GB y el límite es {:.2f}: filtra por partición o acuerda otro límite".format(needed / 1e9, ceiling / 1e9))
    options = ["--maximum_bytes_billed={}".format(ceiling), "--max_rows={}".format(limit + 1)]
    return _parse(_command("bq", _bq(item, options, sql), seconds + 30).stdout)


RUNNERS = {"sqlite": _sqlite, "postgresql": _postgresql, "bigquery": _bigquery}


def extract(case, run=False):
    """Sin run, solo describe lo que haría. Con run, copia a datos/raw lo que falte."""
    found = source_problems(case)
    if found:
        raise GateError("; ".join(found[:8]))
    if not find(case, SOURCES):
        raise GateError("Falta fuentes.json: declara la conexión y las extracciones")
    spec, lines = read_json(os.path.join(case, SOURCES)), []
    if run:
        require(case, "G1")
    for table in pending(case):
        name = spec["extracciones"][table]
        item, sql = spec["conexiones"][name], _query(case, table)
        limit, seconds = int(item.get("maximo_filas", 200000)), item.get("segundos", 120)
        if not run:
            lines.append("{}: leer de '{}' ({}, {}), hasta {} filas y {} s, hacia datos/raw/{}.csv".format(
                table, name, item["motor"], item[ENGINES[item["motor"]][0]], limit, seconds, table))
            continue
        wrapped = "SELECT * FROM (\n{}\n) AS extraccion LIMIT {}".format(sql.strip().rstrip(";"), limit + 1)
        columns, rows = RUNNERS[item["motor"]](case, item, wrapped, limit, seconds)
        if len(rows) > limit:
            raise GateError("'{}' supera {} filas: agrega o filtra en la fuente, o acuerda otro límite".format(table, limit))
        if not rows:
            raise GateError("'{}' no devolvió filas".format(table))
        if not all(NAME.match(c) for c in columns) or len(set(columns)) != len(columns):
            raise GateError("'{}': da a cada columna un alias simple y único".format(table))
        os.makedirs(os.path.dirname(_raw(case, table)), exist_ok=True)
        with open(_raw(case, table), "x", encoding="utf-8", newline="") as handle:
            csv.writer(handle, lineterminator="\n").writerows([columns] + rows)
        log = read_json(os.path.join(case, LOG), {})
        log[table] = {"conexion": name, "motor": item["motor"], "consulta": _digest(sql), "datos": _digest(read_text(_raw(case, table))),
                      "filas": len(rows), "fecha": datetime.datetime.now().strftime("%Y-%m-%d %H:%M")}
        write_json(os.path.join(case, LOG), log)
        lines.append("{}: {} filas en datos/raw/{}.csv".format(table, len(rows), table))
    return lines or ["Nada pendiente: los crudos existentes no se reemplazan"]
