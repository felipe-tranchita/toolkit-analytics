"""Documento HTML de las rutas sin tablero, y conversión mínima de Markdown."""
import os
import re

from .case import case_routes, find, read_json, read_text, write_text
from .diagrams import draw, tree_diagram
from .evidence import resolve_inline
from .theme import esc, load, page, table


def _inline(text):
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", esc(text))
    return re.sub(r"`(.+?)`", r"<code>\1</code>", text)


def markdown(text):
    """Títulos, párrafos, listas, tablas, negrita y código en línea. Todo lo demás se muestra como texto."""
    out, lines, i = [], text.split("\n"), 0
    while i < len(lines):
        current = lines[i].rstrip()
        heading = re.match(r"(#{1,4}) (.+)", current)
        if heading:
            level = len(heading.group(1))
            out.append("<h{0}>{1}</h{0}>".format(level, _inline(heading.group(2))))
        elif current.startswith("|"):
            block = []
            while i < len(lines) and lines[i].startswith("|"):
                block.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            rows = "".join("<tr>" + "".join("<td>{}</td>".format(_inline(c)) for c in r) + "</tr>" for r in block[2:])
            out.append('<div class="scroll"><table class="text"><thead><tr>{}</tr></thead><tbody>{}</tbody></table></div>'.format(
                "".join("<th>{}</th>".format(_inline(c)) for c in block[0]), rows))
            continue
        elif re.match(r"(- |\d+\. )", current):
            tag, items = "ul" if current.startswith("- ") else "ol", []
            while i < len(lines) and re.match(r"(- |\d+\. |  )\S", lines[i]):
                if lines[i].startswith("  ") and items:
                    items[-1] += " " + lines[i].strip()
                else:
                    items.append(re.sub(r"^(- |\d+\. )", "", lines[i].rstrip()))
                i += 1
            out.append("<{0}>{1}</{0}>".format(tag, "".join("<li>{}</li>".format(_inline(t)) for t in items)))
            continue
        elif current:
            paragraph = [current]
            while i + 1 < len(lines) and lines[i + 1].strip() and not re.match(r"[#|]|- |\d+\. ", lines[i + 1]):
                i += 1
                paragraph.append(lines[i].strip())
            out.append("<p>{}</p>".format(_inline(" ".join(paragraph))))
        i += 1
    return "".join(out)


def _business_analyst(case, brand):
    parts = [markdown(resolve_inline(case, read_text(os.path.join(case, "recomendacion.md"))))]
    tree = read_json(os.path.join(case, "arbol.json"))
    parts.append("<h2>Árbol de problema</h2><div class='card'>{}</div>".format(draw(tree_diagram(tree), brand)))
    rows = [[b["nombre"], h["texto"], h["evidencia"], h["fuente"], h["prioridad"]] for b in tree["ramas"] for h in b["hipotesis"]]
    parts.append(table(["Rama", "Hipótesis", "Evidencia que la confirma o descarta", "Fuente", "Prioridad"], rows, "text"))
    if tree["fuera_de_alcance"]:
        parts.append("<p class='sub'>Fuera de alcance: {}</p>".format(esc("; ".join(tree["fuera_de_alcance"]))))
    if find(case, "requisitos.md"):
        parts.append(markdown(read_text(os.path.join(case, "requisitos.md"))))
    return parts


def render_document(case):
    from .render import appendix, header
    brand, routes, parts = load(case), case_routes(case), []
    if "business-analyst" in routes:
        parts += _business_analyst(case, brand)
    if "data-engineer" in routes:
        from .modeling import model_document
        parts += model_document(case, brand)
    if "bi" in routes:
        from .modeling import semantic_document
        parts += semantic_document(case, brand)
    for name in find(case, "diagramas/*.json"):
        spec = read_json(os.path.join(case, name))
        parts.append("<h2>{}</h2><div class='card'>{}</div>".format(esc(spec["titulo"]), draw(spec, brand)))
    target = os.path.join(case, "entregables", "documento.html")
    write_text(target, page(brand, "Documento del caso", "<main>" + header(case) + "".join(parts) + appendix(case) + "</main>"))
    return target
