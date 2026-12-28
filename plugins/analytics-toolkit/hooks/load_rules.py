"""SessionStart / SubagentStart: inyecta las reglas de gobernanza en el contexto."""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MARKER = ".analytics-toolkit"


def in_toolkit_workspace(cwd):
    path = os.path.abspath(cwd)
    while True:
        if os.path.exists(os.path.join(path, MARKER)):
            return True
        parent = os.path.dirname(path)
        if parent == path:
            return False
        path = parent


def build_context(cwd, event):
    rules_dir = os.path.join(ROOT, "rules")
    if event == "SessionStart" and not in_toolkit_workspace(cwd):
        return ("analytics-toolkit instalado. Para pedidos de análisis usa sus skills "
                "(analytics-toolkit:start o :setup) y lee antes las reglas en " + rules_dir + ".")
    parts = ["Reglas de gobernanza de analytics-toolkit (obligatorias):"]
    for name in sorted(os.listdir(rules_dir)):
        if name.endswith(".md"):
            with open(os.path.join(rules_dir, name), encoding="utf-8") as handle:
                parts.append(handle.read().strip())
    return "\n\n".join(parts)


def main():
    try:
        payload = json.load(sys.stdin)
    except ValueError:
        payload = {}
    event = payload.get("hook_event_name") or "SessionStart"
    context = build_context(payload.get("cwd") or os.getcwd(), event)
    print(json.dumps({"hookSpecificOutput": {"hookEventName": event, "additionalContext": context}}))


if __name__ == "__main__":
    main()
