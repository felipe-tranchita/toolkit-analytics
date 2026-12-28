"""Marca y estilo compartidos por todos los entregables. Una sola fuente: marca.json."""
import html
import os
import re

from .case import MARKER, GateError, read_json

DEFAULT = {
    "nombre": "", "tipografia": 'system-ui,-apple-system,"Segoe UI",Roboto,sans-serif',
    "colores": {"fondo": "#f6f6f4", "superficie": "#ffffff", "texto": "#191919", "texto_suave": "#5c5c5c", "linea": "#e4e3df",
                "principal": "#1b64be", "neutro": "#8f8e88", "positivo": "#0b7a19", "alerta": "#8a5a00", "negativo": "#b3261e"},
    # Orden fijo: el color sigue a la categoría, nunca a su posición en el ranking.
    "series": ["#257de0", "#f47230", "#00b894"],
}
HEX = re.compile(r"^#[0-9a-fA-F]{6}$")


def esc(value):
    return html.escape(str(value), quote=True)


def luminance(color):
    parts = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    parts = [p / 12.92 if p <= 0.03928 else ((p + 0.055) / 1.055) ** 2.4 for p in parts]
    return 0.2126 * parts[0] + 0.7152 * parts[1] + 0.0722 * parts[2]


def contrast(a, b):
    high, low = sorted((luminance(a), luminance(b)), reverse=True)
    return (high + 0.05) / (low + 0.05)


def ink_on(color):
    return "#ffffff" if contrast("#ffffff", color) >= contrast("#191919", color) else "#191919"


def problems(brand):
    colors = brand["colores"]
    wrong = [k for k, v in list(colors.items()) + [("series", s) for s in brand["series"]] if not HEX.match(str(v))]
    if wrong:
        return ["marca.json: usa colores #rrggbb en " + ", ".join(sorted(set(wrong)))]
    found = []
    for key, minimum in (("texto", 4.5), ("texto_suave", 4.5), ("positivo", 4.5), ("alerta", 4.5), ("negativo", 4.5), ("principal", 3), ("neutro", 3)):
        for ground in ("superficie", "fondo"):
            value = contrast(colors[key], colors[ground])
            if value < minimum:
                found.append("marca.json: '{}' sobre '{}' tiene contraste {:.1f}, mínimo {}".format(key, ground, value, minimum))
    if max(contrast("#ffffff", colors["principal"]), contrast("#191919", colors["principal"])) < 4.5:
        found.append("marca.json: ningún texto se lee bien sobre 'principal'; oscurécelo o acláralo")
    if not 1 <= len(brand["series"]) <= 3:
        found.append("marca.json: define entre una y tres series; con más categorías se resalta una o se usan varias gráficas")
    if re.search(r"[<>{};]", brand["tipografia"] + brand["nombre"]):
        found.append("marca.json: nombre o tipografía con caracteres no permitidos")
    return found


def load(case):
    """marca.json del caso, o de la carpeta de trabajo, o la marca por defecto."""
    folder = os.path.abspath(case)
    custom = {}
    while True:
        path = os.path.join(folder, "marca.json")
        if os.path.exists(path):
            custom = read_json(path)
            break
        parent = os.path.dirname(folder)
        if parent == folder or os.path.exists(os.path.join(folder, MARKER)):
            break
        folder = parent
    unknown = set(custom) - set(DEFAULT) | set(custom.get("colores", {})) - set(DEFAULT["colores"])
    if unknown:
        raise GateError("marca.json: campos desconocidos " + ", ".join(sorted(unknown)))
    brand = dict(DEFAULT, **custom)
    brand["colores"] = dict(DEFAULT["colores"], **custom.get("colores", {}))
    found = problems(brand)
    if found:
        raise GateError("; ".join(found))
    return brand


CSS = """
:root{%s}*{box-sizing:border-box}
body{margin:0;background:var(--fondo);color:var(--texto);font:16px/1.5 var(--letra)}
main{max-width:1080px;margin:0 auto;padding:28px 22px 60px}h1{font-size:30px;line-height:1.2;margin:6px 0 10px}
h2{font-size:20px;margin:36px 0 12px}h3{font-size:16px;line-height:1.35;margin:0 0 4px}p{margin:6px 0}
.sub{color:var(--texto_suave);font-size:14px}.lead{font-size:18px;max-width:75ch}
.tag{display:inline-block;border:1px solid var(--linea);border-radius:99px;padding:2px 10px;font-size:12px;color:var(--texto_suave)}
.grid{display:grid;gap:14px;grid-template-columns:repeat(auto-fit,minmax(210px,1fr))}
.wide{grid-template-columns:repeat(2,minmax(0,1fr))}.full,.pares>.card:last-child:nth-child(odd){grid-column:1/-1}
@media screen and (max-width:760px){.wide{grid-template-columns:minmax(0,1fr)}}
.card{background:var(--superficie);border:1px solid var(--linea);border-radius:10px;padding:16px 18px;min-width:0}
.big{font-size:32px;font-weight:650;line-height:1.2}
.bueno{color:var(--positivo)}.malo{color:var(--negativo)}
.gate{border-top:4px solid var(--neutro)}.gate.aprobada{border-top-color:var(--positivo)}.gate.vencida,.gate.rechazada{border-top-color:var(--negativo)}
.state{font-weight:650}.aprobada .state{color:var(--positivo)}.pendiente .state{color:var(--alerta)}.vencida .state,.rechazada .state{color:var(--negativo)}
.watermark{background:#8a5a00;color:#fff;padding:8px 14px;border-radius:8px;font-weight:650}
table{width:100%%;border-collapse:collapse;font-size:14px;font-variant-numeric:tabular-nums}
th,td{padding:7px 8px;border-bottom:1px solid var(--linea);text-align:right}th{color:var(--texto_suave);font-weight:600}
th:first-child,td:first-child,.text th,.text td{text-align:left;vertical-align:top}.scroll{overflow-x:auto}
svg{width:100%%;height:auto;display:block}details{margin:8px 0}summary{cursor:pointer;color:var(--texto_suave);font-size:14px}
pre{background:var(--fondo);border:1px solid var(--linea);border-radius:8px;padding:10px;overflow-x:auto;font-size:12px}
@media print{body{background:#fff}main{padding:0}.card{break-inside:avoid}}
"""


def css(brand):
    values = ["--{}:{}".format(k, v) for k, v in brand["colores"].items()] + ["--letra:" + brand["tipografia"]]
    return CSS % ";".join(values)


def page(brand, title, body, extra=""):
    return ('<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            "<title>{}</title><style>{}{}</style></head><body>{}</body></html>").format(esc(title), css(brand), extra, body)


def table(headers, rows, kind=""):
    head = "".join("<th>{}</th>".format(esc(h)) for h in headers)
    body = "".join("<tr>" + "".join("<td>{}</td>".format(esc(c)) for c in r) + "</tr>" for r in rows)
    return '<div class="scroll"><table class="{}"><thead><tr>{}</tr></thead><tbody>{}</tbody></table></div>'.format(kind, head, body)
