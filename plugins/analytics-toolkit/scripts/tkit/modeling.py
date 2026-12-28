"""Modelo de datos (Data Engineer) y modelo semántico (BI): reglas comprobables y documentos."""
import os

from .case import GateError, find, read_json, write_text
from .sql import NAME, load_result
from .theme import esc, table

TYPES = {"entero": "BIGINT", "decimal": "NUMERIC(18,4)", "texto": "VARCHAR(255)", "fecha": "DATE", "fecha_hora": "TIMESTAMP", "booleano": "BOOLEAN"}
HISTORY = ("no aplica", "sobrescribe", "versiona")
CARDINALITY = ("muchos_a_uno", "uno_a_uno")
TOOLS = {
    "power_bi": ("Power BI", {"relacion": "Relación activa, filtro en una dirección", "metrica": "Medida DAX en una tabla de medidas",
                              "jerarquia": "Jerarquía en la tabla de la dimensión", "permiso": "Rol con seguridad a nivel de fila"}),
    "tableau": ("Tableau", {"relacion": "Relación en la capa lógica de la fuente publicada", "metrica": "Campo calculado en la fuente publicada",
                            "jerarquia": "Jerarquía en el panel de datos", "permiso": "Filtro de usuario en la fuente"}),
    "looker": ("Looker", {"relacion": "join en el explore, con relationship declarado", "metrica": "measure en la vista",
                          "jerarquia": "drill_fields", "permiso": "access_filter en el explore"}),
    "ninguna": ("Sin herramienta definida", {"relacion": "Relación", "metrica": "Métrica", "jerarquia": "Jerarquía", "permiso": "Permiso"}),
}


def _split(reference, tables):
    name, _, column = str(reference).partition(".")
    return (name, column) if name in tables else (None, column)


def model_problems(case, model):
    """Coherencia entre modelo.json, consultas/ y calidad.json."""
    tables, found = {t.get("nombre"): t for t in model.get("tablas", [])}, []
    rules = read_json(os.path.join(case, "calidad.json"), {"pruebas": []}).get("pruebas", [])
    queries = {os.path.splitext(os.path.basename(p))[0] for p in find(case, "consultas/*.sql")}
    if not [t for t in tables.values() if t.get("tipo") == "hecho"]:
        found.append("modelo.json: falta una tabla de tipo 'hecho'")
    for name, item in tables.items():
        label, columns = "modelo.json: '{}'".format(name), {c.get("nombre") for c in item.get("columnas", [])}
        found += ["{} necesita '{}'".format(label, k) for k in ("grano", "llave", "columnas", "consulta") if not item.get(k)]
        if not NAME.match(str(name)) or [c for c in columns if not NAME.match(str(c))]:
            found.append(label + " tiene nombres de tabla o columna no válidos")
        if item.get("tipo") not in ("hecho", "dimension") or item.get("historia") not in HISTORY:
            found.append("{}: tipo hecho o dimension, e historia {}".format(label, ", ".join(HISTORY)))
        elif item["tipo"] == "dimension" and item["historia"] == "no aplica":
            found.append(label + ": una dimensión decide si 'sobrescribe' o 'versiona' su historia")
        found += ["{}: la llave '{}' no está en sus columnas".format(label, k) for k in item.get("llave", []) if k not in columns]
        found += ["{}: tipo de columna desconocido en '{}'".format(label, c.get("nombre")) for c in item.get("columnas", []) if c.get("tipo") not in TYPES]
        if item.get("consulta") and item["consulta"] not in queries:
            found.append("{} apunta a la consulta '{}', que no existe".format(label, item["consulta"]))
        for kind in ("unico", "no_nulo"):
            if not [r for r in rules if r.get("tipo") == kind and r.get("tabla") == item.get("consulta") and set(item.get("llave", [])) <= set(r.get("columnas", []))
                    and (kind == "no_nulo" or set(r.get("columnas", [])) == set(item.get("llave", [])))]:
                found.append("calidad.json: falta la prueba '{}' sobre la llave de '{}'".format(kind, name))
    for link in model.get("relaciones", []):
        (a, x), (b, y) = _split(link.get("de"), tables), _split(link.get("a"), tables)
        label = "modelo.json: relación {} → {}".format(link.get("de"), link.get("a"))
        if not a or not b or link.get("cardinalidad") not in CARDINALITY:
            found.append("{}: usa tabla.columna existentes y cardinalidad {}".format(label, " o ".join(CARDINALITY)))
        elif tables[b].get("llave") != [y]:
            found.append(label + ": el destino debe ser la llave de la dimensión")
        elif not [r for r in rules if r.get("tipo") == "referencia" and (r.get("tabla"), r.get("columna"), r.get("a_tabla"), r.get("a_columna"))
                  == (tables[a].get("consulta"), x, tables[b].get("consulta"), y)]:
            found.append(label + ": falta su prueba 'referencia' en calidad.json")
    found += ["modelo.json: pipeline sin '{}'".format(k) for k in ("frecuencia", "incremental_por", "reproceso", "responsable") if not model.get("pipeline", {}).get(k)]
    if not [r for r in rules if r.get("tipo") in ("recalculo", "suma_igual")]:
        found.append("calidad.json: falta conciliar el hecho con su fuente ('recalculo' o 'suma_igual')")
    return found


def model_ddl(model):
    """Diseño en SQL estándar. El toolkit no lo ejecuta."""
    out = ["-- Diseño generado desde modelo.json. No se ejecuta desde el toolkit: lo despliega el equipo dueño de la base."]
    keys = {l["de"]: l["a"] for l in model.get("relaciones", [])}
    for item in sorted(model["tablas"], key=lambda t: t["tipo"] == "hecho"):
        lines = ["  {} {}{}".format(c["nombre"], TYPES[c["tipo"]], " NOT NULL" if c["nombre"] in item["llave"] else "") for c in item["columnas"]]
        if item["historia"] == "versiona":
            present = {c["nombre"] for c in item["columnas"]}
            lines += ["  {} DATE".format(c) for c in ("valido_desde", "valido_hasta") if c not in present]
        # Con historia versionada la llave de negocio se repite: necesita la fecha de inicio.
        key = item["llave"] + (["valido_desde"] if item["historia"] == "versiona" and "valido_desde" not in item["llave"] else [])
        lines.append("  PRIMARY KEY ({})".format(", ".join(key)))
        for source, target in keys.items():
            if source.split(".")[0] == item["nombre"]:
                name, column = target.split(".")
                versioned = next(t for t in model["tablas"] if t["nombre"] == name)["historia"] == "versiona"
                if not versioned:
                    lines.append("  FOREIGN KEY ({}) REFERENCES {} ({})".format(source.split(".")[1], name, column))
        out.append("\n-- Grano: {}\nCREATE TABLE {} (\n{}\n);".format(item["grano"], item["nombre"], ",\n".join(lines)))
    return "\n".join(out) + "\n"


def model_diagram(model, title="Modelo de datos"):
    """Hechos a la izquierda y dimensiones a la derecha."""
    nodes = [{"id": t["nombre"], "texto": "{} ({})".format(t["nombre"].replace("_", " "), t["grano"]), "grupo": "Hechos" if t["tipo"] == "hecho" else "Dimensiones",
              "destacar": t["tipo"] == "hecho"} for t in model["tablas"]]
    links = [{"de": l["de"].split(".")[0], "a": l["a"].split(".")[0]} for l in model.get("relaciones", [])]
    return {"tipo": "arquitectura", "titulo": title, "descripcion": "Tablas de hechos y dimensiones con su grano", "grupos": ["Hechos", "Dimensiones"],
            "nodos": nodes, "conexiones": [l for i, l in enumerate(links) if l not in links[:i]]}


def model_document(case, brand):
    from .diagrams import MAX_NODES, draw
    model = read_json(os.path.join(case, "modelo.json"))
    write_text(os.path.join(case, "entregables", "modelo.sql"), model_ddl(model))
    out = ["<h1>Modelo de datos</h1><p class='lead'>{} tablas y {} relaciones. El diseño en SQL está en <code>modelo.sql</code>; el toolkit no lo despliega.</p>".format(
        len(model["tablas"]), len(model.get("relaciones", [])))]
    if len(model["tablas"]) <= MAX_NODES:
        out.append("<h2>Vista general</h2><div class='card'>{}</div>".format(draw(model_diagram(model), brand)))
    for item in model["tablas"]:
        rows = len(load_result(case, item["consulta"]))
        out.append("<h2>{}</h2><p class='sub'>{}. Grano: {}. Llave: {}. Historia: {}. {} filas construidas.</p>".format(
            esc(item["nombre"]), esc(item["tipo"].capitalize()), esc(item["grano"]), esc(", ".join(item["llave"])), esc(item["historia"]), rows))
        out.append(table(["Columna", "Tipo", "Descripción"], [[c["nombre"], c["tipo"], c.get("descripcion", "")] for c in item["columnas"]], "text"))
    flow = model["pipeline"]
    out.append("<h2>Carga</h2>" + table(["Tema", "Decisión"], [["Frecuencia", flow["frecuencia"]], ["Incremental por", flow["incremental_por"]],
                                                              ["Reproceso", flow["reproceso"]], ["Responsable", flow["responsable"]]], "text"))
    return out


METRIC_CARD = ("sentido", "umbral", "frecuencia", "fuente", "contrapeso", "tipo")


def semantic_problems(case, model):
    metrics = {m["id"]: m for m in read_json(os.path.join(case, "metricas.json")).get("metricas", [])}
    entities, found = {e.get("nombre"): e for e in model.get("entidades", [])}, []
    if model.get("herramienta") not in TOOLS:
        found.append("modelo_semantico.json: herramienta desconocida. Usa: " + ", ".join(TOOLS))
    found += ["modelo_semantico.json: entidad '{}' sin '{}'".format(n, k) for n, e in entities.items() for k in ("tabla", "grano", "llave") if not e.get(k)]
    for link in model.get("relaciones", []):
        if not _split(link.get("de"), entities)[0] or not _split(link.get("a"), entities)[0] or link.get("cardinalidad") not in CARDINALITY:
            found.append("modelo_semantico.json: relación {} → {} con entidad o cardinalidad no válida".format(link.get("de"), link.get("a")))
    if not entities or not model.get("metricas"):
        found.append("modelo_semantico.json: faltan entidades o métricas")
    for name in model.get("metricas", []):
        if name not in metrics:
            found.append("modelo_semantico.json: la métrica '{}' no está definida en metricas.json".format(name))
        else:
            found += ["metricas.json: '{}' necesita '{}' para un tablero recurrente".format(name, k) for k in METRIC_CARD if not metrics[name].get(k)]
            if metrics[name].get("sentido") not in (None, "", "sube", "baja", "rango"):
                found.append("metricas.json: '{}' usa sentido sube, baja o rango".format(name))
    found += ["modelo_semantico.json: '{}' vacío".format(k) for k in ("permisos", "actualizacion") if not model.get(k)]
    return found


def semantic_document(case, brand):
    model, metrics = read_json(os.path.join(case, "modelo_semantico.json")), {m["id"]: m for m in read_json(os.path.join(case, "metricas.json"))["metricas"]}
    label, how = TOOLS[model["herramienta"]]
    out = ["<h1>Especificación de BI</h1><p class='lead'>Destino: {}. Describe qué construir; no genera archivos de la herramienta.</p>".format(esc(label)), "<h2>Entidades</h2>",
           table(["Entidad", "Tabla", "Grano", "Llave"], [[e["nombre"], e["tabla"], e["grano"], e["llave"]] for e in model["entidades"]], "text")]
    if model.get("relaciones"):
        out += ["<h2>Relaciones</h2>", table(["De", "A", "Cardinalidad", "Cómo se construye"], [[r["de"], r["a"], r["cardinalidad"].replace("_", " "), how["relacion"]] for r in model["relaciones"]], "text")]
    out += ["<h2>Métricas</h2><p class='sub'>Se construyen como: {}. La definición oficial es la de esta tabla.</p>".format(esc(how["metrica"])),
            table(["Métrica", "Fórmula", "Mejor si", "Umbral", "Frecuencia", "Contrapeso", "Dueño"],
                  [[metrics[m]["nombre"], metrics[m]["formula"], metrics[m]["sentido"], metrics[m]["umbral"], metrics[m]["frecuencia"], metrics[m]["contrapeso"], metrics[m]["dueno"]] for m in model["metricas"]], "text")]
    if model.get("jerarquias"):
        out += ["<h2>Jerarquías</h2>", table(["Jerarquía", "Niveles", "Cómo se construye"], [[j["nombre"], " › ".join(j["niveles"]), how["jerarquia"]] for j in model["jerarquias"]], "text")]
    refresh = model["actualizacion"]
    out += ["<h2>Permisos y actualización</h2>", table(["Rol", "Alcance", "Cómo se construye"], [[p["rol"], p["alcance"], how["permiso"]] for p in model["permisos"]], "text"),
            "<p>Actualización: {}. Responsable: {}.</p>".format(esc(refresh["frecuencia"]), esc(refresh["responsable"]))]
    return out
