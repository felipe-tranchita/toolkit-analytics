"""Lo que produce la persona se queda en su equipo: cada carpeta privada lleva su propio .gitignore."""
import os
import subprocess

from .case import write_text

FOLDERS = ("casos", "entregas", "referencias")
RULE = "# Creado por analytics-toolkit: nada de esta carpeta se sube a git.\n*\n"


def shield(folder):
    """La carpeta se ignora a sí misma. No toca el .gitignore de la persona ni la raíz de un repositorio."""
    path = os.path.join(folder, ".gitignore")
    if os.path.isdir(folder) and not os.path.exists(path) and not os.path.exists(os.path.join(folder, ".git")):
        write_text(path, RULE)


def shield_workspace(root):
    for name in FOLDERS:
        os.makedirs(os.path.join(root, name), exist_ok=True)
        shield(os.path.join(root, name))


def exposed(folder, *names):
    """Archivos que git ya sigue o que subiría con 'git add'. Vacío si no hay git o la carpeta no está en un repositorio."""
    try:
        done = subprocess.run(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard", "--"] + list(names or ["."]),
                              cwd=folder, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=30)
    except (OSError, subprocess.TimeoutExpired):
        return []
    return sorted(set(done.stdout.decode("utf-8", "replace").split("\0")) - {""}) if done.returncode == 0 else []


def warning(folder, *names):
    """Aviso para la persona, o None. Un .gitignore no retira lo que git ya sigue."""
    files = exposed(folder, *names)
    if not files:
        return None
    return ("AVISO: git puede subir {} archivo(s) privados, por ejemplo {}. Si ya estaban en git, un .gitignore no basta: con permiso de "
            "la persona, 'git rm --cached' los retira sin borrarlos; el historial los conserva.".format(len(files), files[0]))
