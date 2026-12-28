"""Comprobaciones del plan antes de G2: SQL, árbol, modelos y tablero. Sin ejecutar nada sobre los datos."""
import os
import re

from .case import GateError, case_routes, find, read_json, read_text
from .routes import uses_data
from .stats import analysis_problems

_COMMENT = re.compile(r"--[^\n]*|/\*.*?\*/", re.S)
# En una sola pasada: un '--' dentro de un texto no es comentario, ni una comilla dentro de un comentario abre un texto.
_TOKEN = re.compile(r"(--[^\n]*|/\*.*?\*/)|('(?:[^']|'')*')|(\"[^\"]*\"|`[^`]*`)", re.S)
WRITE_WORDS = re.compile(r"\b(insert|update|delete|drop|alter|create|truncate|grant|revoke|merge|call|copy|attach|pragma|vacuum|"
                         r"replace\s+into)\b", re.I)


def bare(sql):
    """SQL sin comentarios ni textos, para no confundir palabras con instrucciones."""
    return _TOKEN.sub(lambda m: " " if m.group(1) else "''" if m.group(2) else "nombre", sql)


def lint_sql(sql):
    """(errores, avisos). Los errores bloquean G2; los avisos los juzga el reviewer."""
    code, errors, warnings = bare(sql).strip().rstrip(";"), [], []
    if not re.match(r"(select|with)\b", code, re.I):
        errors.append("debe empezar por SELECT o WITH")
    if ";" in code:
        errors.append("tiene más de una sentencia")
    if WRITE_WORDS.search(code):
        errors.append("contiene una operación de escritura")
    if re.search(r"\bselect\s+(distinct\s+)?(\w+\.)?\*", code, re.I):
        errors.append("usa SELECT *: escribe la lista de columnas")
    header = sql.lstrip().split("\n\n")[0].lower()
    if not re.search(r"--\s*pregunta:\s*\S", header) or not re.search(r"--\s*grano:\s*\S", header):
        errors.append("falta el encabezado '-- Pregunta:' y '-- Grano:'")
    if re.search(r"\blike\s+'[%_]", _COMMENT.sub(" ", sql), re.I):
        warnings.append("LIKE empieza por comodín: puede recorrer toda la tabla")
    if re.search(r"\bbetween\s+'\d{4}-\d\d", _COMMENT.sub(" ", sql), re.I):
        warnings.append("BETWEEN con fechas incluye el extremo final: prefiere >= y <")
    if re.search(r"/\s*(?!nullif)(count|sum)\s*\(", code, re.I):
        warnings.append("denominador agregado sin NULLIF: revisa la división por cero")
    if len(re.findall(r"\bjoin\b", code, re.I)) and not re.search(r"\b(on|using)\b", code, re.I):
        errors.append("JOIN sin condición")
    return errors, warnings


def lint_case(case):
    errors, warnings = [], []
    for name in find(case, "consultas/*.sql"):
        bad, soft = lint_sql(read_text(os.path.join(case, name)))
        errors += ["{}: {}".format(name, e) for e in bad]
        warnings += ["{}: {}".format(name, w) for w in soft]
    return errors, warnings


def tree_problems(tree):
    """Reglas comprobables del árbol. MECE lo juzgan el reviewer y la persona."""
    found, branches, seen = [], tree.get("ramas", []), set()
    if not tree.get("problema"):
        found.append("arbol.json: falta el problema")
    if not 2 <= len(branches) <= 5:
        found.append("arbol.json: usa entre 2 y 5 ramas")
    for branch in branches:
        if not branch.get("hipotesis"):
            found.append("arbol.json: la rama '{}' no tiene hipótesis".format(branch.get("nombre")))
        for item in branch.get("hipotesis", []):
            text = str(item.get("texto", "")).strip().lower()
            if text in seen:
                found.append("arbol.json: hipótesis repetida '{}'".format(item.get("texto")))
            seen.add(text)
            found += ["arbol.json: '{}' sin {}".format(item.get("texto"), k) for k in ("texto", "evidencia", "fuente")
                      if not item.get(k)]
            if item.get("prioridad") not in ("alta", "media", "baja"):
                found.append("arbol.json: '{}' necesita prioridad alta, media o baja".format(item.get("texto")))
    if "fuera_de_alcance" not in tree:
        found.append("arbol.json: declara 'fuera_de_alcance'")
    return found


def problems(case):
    found, routes = [], case_routes(case)
    if uses_data(routes):
        found += lint_case(case)[0]
        from .connect import drift_problems, source_problems
        found += source_problems(case) + drift_problems(case)
        queries = [os.path.splitext(os.path.basename(n))[0] for n in find(case, "consultas/*.sql")]
        found += analysis_problems(read_json(os.path.join(case, "analisis.json"), {"analisis": []}), queries)
    if "business-analyst" in routes:
        found += tree_problems(read_json(os.path.join(case, "arbol.json")))
        if find(case, "caso_negocio.json"):
            from .finance import business_case
            try:
                business_case(read_json(os.path.join(case, "caso_negocio.json")))
            except GateError as error:
                found.append(str(error))
    if "data-engineer" in routes:
        from .modeling import model_problems
        found += model_problems(case, read_json(os.path.join(case, "modelo.json")))
    if "bi" in routes:
        from .modeling import semantic_problems
        from .dashboard import structure_problems
        found += semantic_problems(case, read_json(os.path.join(case, "modelo_semantico.json")))
        found += structure_problems(read_json(os.path.join(case, "tablero.json")))
    if find(case, "calidad.json"):
        from .quality import rule_problems
        found += rule_problems(read_json(os.path.join(case, "calidad.json")))
    return found
