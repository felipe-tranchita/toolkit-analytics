"""Genera las fichas de métricas de los skills de dominio desde docs/metrics_catalog.py."""
import math
import os
import statistics
import sys

from helpers import PLUGIN
from tkit import case as cases, evidence, models

REPO = os.path.dirname(os.path.dirname(PLUGIN))
sys.path.insert(0, os.path.join(REPO, "docs"))
from metrics_catalog import SHEETS  # noqa: E402

INDEX = os.path.join(REPO, "docs", "metricas.md")
DOMAINS = {"marketing": "Growth y Marketing", "finance": "Finanzas", "cs-ops": "CX Operations y Customer Success"}


def erlang_agentes(contactos, tmo, intervalo_min, espera_seg, nivel):
    agents = 1
    while models.erlang_c(contactos, tmo, intervalo_min, agents, espera_seg)[0] < nivel:
        agents += 1
    return agents


HELPERS = {"__builtins__": {}, "sum": sum, "abs": abs, "zip": zip, "median": statistics.median, "ceil": math.ceil,
           "erlang_agentes": erlang_agentes}


def value(formula, inputs):
    # Las comprensiones solo ven nombres globales, por eso todo va en un mismo diccionario.
    return eval(formula, dict(HELPERS, **inputs))  # noqa: S307 - fórmulas propias del catálogo


def number(item):
    if isinstance(item, list):
        return "[" + "; ".join(number(i) for i in item) + "]"
    if isinstance(item, float) and item < 1:
        return str(item).replace(".", ",")
    return "{:,}".format(item).replace(",", " ").replace(".", ",")


def sheet(title, intro, metrics):
    lines = ["# " + title, "", intro]
    for name, formula, inputs, kind, scope, reading, trap in metrics:
        example = ", ".join("{} = {}".format(k, number(v)) for k, v in inputs.items())
        lines += ["", "## " + name,
                  "- **Cálculo:** `{}`. {}".format(formula, scope),
                  "- **Ejemplo:** {} → **{}**".format(example, evidence.fmt(value(formula, inputs), kind)),
                  "- **Lectura:** " + reading,
                  "- **Ojo:** " + trap]
    return "\n".join(lines) + "\n"


def anchor(domain, name):
    return "../plugins/analytics-toolkit/skills/{}/references/{}.md".format(domain, name)


def outputs():
    """{ruta: contenido} de las fichas y del índice."""
    files, index = {}, ["# Catálogo de métricas", "",
                        "Cómo se calcula, se lee y se interpreta cada métrica. Cada ficha trae un ejemplo que las pruebas",
                        "recalculan. Las referencias de valor son orientativas: compara primero contra tu propia historia.", "",
                        "Generado desde [`metrics_catalog.py`](metrics_catalog.py); no lo edites a mano."]
    for domain, label in DOMAINS.items():
        index += ["", "## " + label, "", "| Ficha | Métricas |", "|---|---|"]
        for (owner, name), (title, intro, metrics) in SHEETS.items():
            if owner == domain:
                files[os.path.join(PLUGIN, "skills", owner, "references", name + ".md")] = sheet(title, intro, metrics)
                index.append("| [{}]({}) | {} |".format(title, anchor(owner, name), ", ".join(m[0].split(" (")[0] for m in metrics)))
    files[INDEX] = "\n".join(index) + "\n"
    return files


if __name__ == "__main__":
    for path, content in outputs().items():
        cases.write_text(path, content)
    print("{} fichas y el índice generados".format(len(outputs()) - 1))
