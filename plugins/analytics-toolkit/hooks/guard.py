"""PreToolUse: confirma las compuertas y frena operaciones peligrosas.

Es una red de seguridad basada en patrones, no un límite de seguridad.
La protección de compuertas aplica siempre; el resto solo en carpetas de trabajo
del toolkit (marca .analytics-toolkit).
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load_rules import in_toolkit_workspace  # noqa: E402

# Cubre también invocaciones con variable o ruta intermedia ($TK approve --gate G1).
APPROVE = re.compile(r"tk\.py[\"']?\s+(approve|reject)\b|\b(approve|reject)\b[^;&|]*\s--gate\b")
EXTRACT = re.compile(r"\bextract\b[^;&|]*\s--run\b")
GATE_FILE = re.compile(r"gates\.json")
SHELL_WRITE = re.compile(r">|\btee\b|\bsed\s+-i|\brm\b|\bmv\b|\bcp\b|python3?\s+-c|<<")
DB_CLIENT = re.compile(r"\b(psql|mysql|sqlite3|bq|snowsql|databricks|redshift|athena|duckdb)\b")
SQL_WRITE = re.compile(
    r"\b(drop\s+(table|view|schema|database)|truncate\s+|delete\s+from|insert\s+into|"
    r"update\s+\S+\s+set|alter\s+table|grant\s+|revoke\s+|create\s+or\s+replace)", re.I)
DESTRUCTIVE = re.compile(
    r"\brm\s+(-[a-z]*r[a-z]*f|-[a-z]*f[a-z]*r|-r\s+-f|-f\s+-r)\b|git\s+reset\s+--hard|git\s+clean\s+-[a-z]*f", re.I)
FORCE_ADD = re.compile(r"\bgit\b[^;&|]*\badd\b[^;&|]*\s(-[a-zA-Z]*f[a-zA-Z]*|--force)\b")
EXTERNAL = re.compile(
    r"\bgit\s+push\b|\bgh\s+(repo\s+create|release\s+create|gist\s+create|pr\s+create)\b|"
    r"\bcurl\b[^|;&]*\s(-X\s*(POST|PUT|DELETE)|--data\S*|-d\s|-F\s|--form|-T\s|--upload-file)|"
    r"\bscp\b|\bsendmail\b|\brsync\b[^|;&]*\s\S+@\S+:")
SEND_TOOL = re.compile(r"^mcp__.*(send|post|publish|share|reply|forward)", re.I)


def decide(tool, tool_input, cwd):
    """Devuelve (decisión, motivo) o None para seguir el flujo normal."""
    if tool in ("Write", "Edit", "MultiEdit"):
        path = str(tool_input.get("file_path", ""))
        if os.path.basename(path) == "gates.json":
            return "deny", "gates.json solo se escribe con 'tk.py approve' tras la aprobación de la persona."
        return None
    if tool in ("Bash", "PowerShell"):
        command = str(tool_input.get("command", ""))
        if APPROVE.search(command):
            return "ask", "Compuerta humana: confirma solo si tú revisaste y apruebas (o rechazas) esta compuerta."
        if EXTRACT.search(command):
            return "ask", "Lectura de una base de datos: confirma la fuente, la consulta y el límite."
        if GATE_FILE.search(command) and SHELL_WRITE.search(command):
            return "ask", "El comando puede modificar gates.json, el registro de aprobaciones."
        if not in_toolkit_workspace(cwd):
            return None
        if DB_CLIENT.search(command) and SQL_WRITE.search(command):
            return "deny", "Regla de solo lectura: no se ejecutan escrituras sobre fuentes de datos."
        if DESTRUCTIVE.search(command):
            return "deny", "Operación destructiva bloqueada por las reglas del toolkit."
        if FORCE_ADD.search(command):
            return "ask", "Esto agrega a git archivos ignorados: pueden ser datos o entregas privadas."
        if EXTERNAL.search(command):
            return "ask", "G4: esto envía o publica fuera de tu equipo. Apruébalo solo si es intencional."
        return None
    if SEND_TOOL.search(tool) and in_toolkit_workspace(cwd):
        return "ask", "G4: envío o publicación externa."
    return None


def main():
    try:
        payload = json.load(sys.stdin)
    except ValueError:
        return
    result = decide(payload.get("tool_name", ""), payload.get("tool_input") or {},
                    payload.get("cwd") or os.getcwd())
    if result:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": result[0],
            "permissionDecisionReason": "analytics-toolkit: " + result[1]}}))


if __name__ == "__main__":
    main()
