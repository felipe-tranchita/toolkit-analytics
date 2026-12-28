"""Fuente única de rutas, compuertas, formatos y responsables. Todo lo demás la consulta."""

LABELS = {
    "G1": "Pregunta, alcance y definiciones",
    "G2": "Fuentes, plan y consultas",
    "G3": "Hallazgos, supuestos y limitaciones",
    "G4": "Envío o publicación externa",
}
ORDER = ["G1", "G2", "G3", "G4"]
DEFAULT = ["data-analyst"]
FORMATS = ["tablero", "one_pager", "presentacion", "mensaje", "documento", "excel"]
STORY_FORMATS = ("one_pager", "presentacion", "mensaje")

# Quién escribe cada archivo. Un archivo tiene un solo responsable.
WRITERS = {
    "caso.json": "intake", "metricas.json": "metrics",
    "arbol.json": "business-analyst", "caso_negocio.json": "business-analyst",
    "requisitos.md": "business-analyst", "recomendacion.md": "business-analyst",
    "limpieza.json": "data-engineer", "consultas/*.sql": "data-engineer", "modelo.json": "data-engineer",
    "calidad.json": "data-engineer", "fuentes.json": "data-engineer", "extracciones/*.sql": "data-engineer",
    "analisis.json": "analyst", "hallazgos.json": "analyst",
    "modelo_semantico.json": "bi-developer", "tablero.json": "bi-developer",
    "historia.json": "storyteller", "diagramas/*.json": "storyteller",
    "datos/raw/*.csv": "persona", "brief.md": "tk", "resultados/*.json": "tk", "revision.json": "tk",
    "entregables/**": "tk",
}

# "?" marca archivos opcionales: si existen, también se aprueban.
_DATA_PLAN = ["datos/raw/*.csv", "limpieza.json", "consultas/*.sql", "?calidad.json", "?fuentes.json", "?extracciones/*.sql"]
_NUMBERS = ["hallazgos.json", "resultados/*.json"]
_COMMON = {"G1": ["caso.json", "brief.md"], "G3": ["?diagramas/*.json", "revision.json"], "G4": ["entregables/**"]}

ROUTES = {
    "data-analyst": {"rol": "Data Analyst", "formato": "tablero",
                     "G1": ["metricas.json"], "G2": _DATA_PLAN + ["?analisis.json"], "G3": _NUMBERS},
    "data-engineer": {"rol": "Data Engineer", "formato": "documento",
                      "G1": [], "G2": _DATA_PLAN + ["calidad.json", "modelo.json"], "G3": ["resultados/*.json"]},
    "business-analyst": {"rol": "Business Analyst", "formato": "documento",
                         "G1": [], "G2": ["arbol.json", "?caso_negocio.json"],
                         "G3": ["recomendacion.md", "?requisitos.md", "?resultados/*.json"]},
    "bi": {"rol": "Business Intelligence", "formato": "tablero",
           "G1": ["metricas.json"], "G2": _DATA_PLAN + ["?analisis.json", "modelo_semantico.json", "tablero.json"],
           "G3": _NUMBERS},
}
TEMPLATES = {"business-analyst": ["arbol.json", "recomendacion.md"], "data-engineer": ["modelo.json"],
             "bi": ["modelo_semantico.json"]}


def patterns(routes, gate, formats=()):
    """Archivos de una compuerta: unión de sus rutas y de los formatos pedidos, sin repetir."""
    result = []
    for route in routes:
        result += ROUTES[route].get(gate, [])
    if gate == "G3":
        result += ["tablero.json"] if "tablero" in formats and "bi" not in routes else []
        result += ["historia.json"] if any(f in formats for f in STORY_FORMATS) else []
    needed = {}
    for item in _COMMON.get(gate, []) + result:
        name = item.lstrip("?")
        needed[name] = needed.get(name, False) or not item.startswith("?")
    return [name if required else "?" + name for name, required in needed.items()]


def default_formats(routes):
    result = []
    for route in routes:
        if ROUTES[route]["formato"] not in result:
            result.append(ROUTES[route]["formato"])
    return result


def is_quantitative(routes):
    return any("hallazgos.json" in ROUTES[r]["G3"] for r in routes)


def uses_data(routes):
    return any("consultas/*.sql" in ROUTES[r]["G2"] for r in routes)
