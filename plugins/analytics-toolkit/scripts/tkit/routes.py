"""Rutas por rol: qué archivos se aprueban en cada compuerta."""

LABELS = {
    "G1": "Pregunta, alcance y definiciones",
    "G2": "Fuentes, plan y consultas",
    "G3": "Hallazgos, supuestos y limitaciones",
    "G4": "Envío o publicación externa",
}
ORDER = ["G1", "G2", "G3", "G4"]
DEFAULT = ["data-analyst"]
_QUANT_G2 = ["datos/raw/*.csv", "limpieza.json", "consultas/*.sql"]
_QUANT_G3 = ["hallazgos.json", "resultados/*.json", "revision.json"]

# gates: patrones que se aprueban. docs: plantillas que crea init y que acompañan la entrega.
ROUTES = {
    "data-analyst": {
        "rol": "Data Analyst",
        "gates": {"G1": ["caso.json", "brief.md", "metricas.json"], "G2": _QUANT_G2 + ["analisis.json"],
                  "G3": _QUANT_G3, "G4": ["entregables/**"]},
        "docs": [],
    },
    "data-engineer": {
        "rol": "Data Engineer",
        "gates": {"G1": ["caso.json", "brief.md"], "G2": ["datos/raw/*.csv", "limpieza.json", "consultas/*.sql", "modelo.md"],
                  "G3": ["pruebas.md", "revision.json"], "G4": ["modelo.md", "pruebas.md"]},
        "docs": ["modelo.md", "pruebas.md"],
    },
    "business-analyst": {
        "rol": "Business Analyst",
        "gates": {"G1": ["caso.json", "brief.md"], "G2": ["arbol.md"],
                  "G3": ["recomendacion.md", "revision.json"], "G4": ["arbol.md", "recomendacion.md"]},
        "docs": ["arbol.md", "recomendacion.md"],
    },
    "bi": {
        "rol": "Business Intelligence",
        "gates": {"G1": ["caso.json", "brief.md", "metricas.json"],
                  "G2": _QUANT_G2 + ["modelo_semantico.md", "boceto.md"],
                  "G3": _QUANT_G3, "G4": ["entregables/**"]},
        "docs": ["modelo_semantico.md", "boceto.md"],
    },
}


def patterns(routes, gate):
    """Unión ordenada de los archivos de una compuerta para una o varias rutas."""
    result = []
    for route in routes:
        for pattern in ROUTES[route]["gates"][gate]:
            if pattern not in result:
                result.append(pattern)
    return result


def documents(routes):
    return [name for route in routes for name in ROUTES[route]["docs"]]


def is_quantitative(routes):
    return "hallazgos.json" in patterns(routes, "G3")
