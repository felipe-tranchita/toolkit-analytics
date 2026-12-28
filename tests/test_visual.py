"""Gráficas, diagramas, marca e historia."""
import copy
import os
import re
import tempfile
import unittest

from helpers import Solved, edit_json
from tkit import case as cases, charts, diagrams, document, review, svg, theme

BRAND = copy.deepcopy(theme.DEFAULT)
BASE = {"titulo": "Un título", "descripcion": "Una descripción"}


def sizes(text):
    return [float(v) for v in re.findall(r'<rect x="[\d.]+" y="[\d.]+" width="([\d.]+)"', text)]


class ChartTests(unittest.TestCase):
    def draw(self, rows, **spec):
        return charts.draw(rows, dict({"titulo": "T", "subtitulo": "S"}, **spec), BRAND, {})

    def test_every_type_draws_and_passes_controls(self):
        rows = [{"c": "a", "s": "x", "v": 3, "w": 2}, {"c": "a", "s": "y", "v": 1, "w": 4}, {"c": "b", "s": "x", "v": 2, "w": 1}, {"c": "b", "s": "y", "v": 5, "w": 3}]
        one = [{"a": 10, "b": -4, "d": 6}]
        cols = [{"column": "a", "texto": "Inicio", "total": True}, {"column": "b", "texto": "Baja"}, {"column": "d", "texto": "Fin", "total": True}]
        for result in (self.draw(rows[:1] + rows[2:3], tipo="barras", categoria="c", valor="v"), self.draw(rows, tipo="lineas", x="c", y="v", serie="s"),
                       self.draw(rows, tipo="apilada", categoria="c", serie="s", valor="v"), self.draw([{"v": i} for i in range(20)], tipo="histograma", valor="v"),
                       self.draw(rows, tipo="dispersion", x="v", y="w", nombre_x="v", nombre_y="w"), self.draw(one, tipo="cascada", columnas=cols),
                       self.draw([{"a": 10, "b": 4}], tipo="embudo", columnas=cols[:2]), self.draw(rows[:1], tipo="calor", fila="c", columnas=[{"column": "v", "texto": "V"}])):
            self.assertEqual(svg.svg_problems(result), [])
        self.assertIn("<table", self.draw(rows, tipo="tabla", columnas=[{"column": "v", "texto": "V", "format": "int"}]))

    def test_bars_are_proportional_from_zero(self):
        big, small = sizes(self.draw([{"c": "a", "v": 100}, {"c": "b", "v": 25}], tipo="barras", categoria="c", valor="v"))
        self.assertAlmostEqual(big / small, 4, delta=0.02)

    def test_long_labels_and_negatives_fit(self):
        rows = [{"c": "a", "v": -9990205}, {"c": "b", "v": 8937446}]
        for kind in ({"tipo": "barras", "categoria": "c", "valor": "v"}, {"tipo": "lineas", "x": "c", "y": "v"}):
            self.assertIn("-US$ 9.990.205" if kind["tipo"] == "barras" else "US$ 8.937.446", self.draw(rows, format="usd", **kind))
        one = [{"a": 9990205, "b": -46552, "d": 9943653}]
        cols = [{"column": "a", "texto": "Inicio", "total": True}, {"column": "b", "texto": "Baja"}, {"column": "d", "texto": "Fin", "total": True}]
        self.assertIn("-US$ 46.552", self.draw(one, tipo="cascada", columnas=cols, format="usd"))
        low, high, _ = charts.nice_range(-0.084, -0.036)
        self.assertTrue(-0.13 < low <= -0.084 and high == 0)

    def test_dishonest_or_unreadable_charts_are_rejected(self):
        with self.assertRaises(cases.GateError):  # la cascada no cuadra
            self.draw([{"a": 10, "b": -4, "d": 9}], tipo="cascada", columnas=[{"column": "a", "texto": "I", "total": True}, {"column": "b", "texto": "B"}, {"column": "d", "texto": "F", "total": True}])
        with self.assertRaises(cases.GateError):  # el embudo crece
            self.draw([{"a": 4, "b": 10}], tipo="embudo", columnas=[{"column": "a", "texto": "A"}, {"column": "b", "texto": "B"}])
        many = [{"x": i, "y": 1, "s": s} for i in range(2) for s in "abcd"]
        with self.assertRaisesRegex(cases.GateError, "destacar"):
            self.draw(many, tipo="lineas", x="x", y="y", serie="s")
        self.assertIn("<svg", self.draw(many, tipo="lineas", x="x", y="y", serie="s", destacar="a"))

    def test_values_are_escaped(self):
        self.assertNotIn("<b>", self.draw([{"c": "<b>x</b>", "v": 1}], tipo="barras", categoria="c", valor="v"))


class DiagramTests(unittest.TestCase):
    SPECS = [
        dict(BASE, tipo="flujo", nodos=[{"id": i, "texto": "Paso " + i} for i in "abcd"], conexiones=[{"de": "a", "a": "b", "texto": "aprobado"}, {"de": "b", "a": "c"}, {"de": "a", "a": "d", "texto": "rechazado"}, {"de": "c", "a": "a", "texto": "no"}]),
        dict(BASE, tipo="arquitectura", grupos=["Fuentes", "Proceso", "Uso"], nodos=[{"id": "a", "texto": "CRM", "grupo": "Fuentes"}, {"id": "b", "texto": "Limpieza", "grupo": "Proceso"}, {"id": "c", "texto": "Tablero", "grupo": "Uso"}], conexiones=[{"de": "a", "a": "b"}, {"de": "b", "a": "c"}]),
        dict(BASE, tipo="proceso", carriles=["Uno", "Dos"], pasos=[{"id": "a", "texto": "Pide", "carril": "Uno"}, {"id": "b", "texto": "Revisa", "carril": "Dos"}], conexiones=[{"de": "a", "a": "b"}]),
        dict(BASE, tipo="arbol", raiz={"texto": "Raíz", "hijos": [{"texto": "A"}, {"texto": "B", "hijos": [{"texto": "C"}]}]}),
        dict(BASE, tipo="decision", raiz={"nombre": "Elegir", "opciones": [{"nombre": "Sí", "azar": [{"probabilidad": 0.5, "nodo": {"nombre": "Bien", "valor": 10}}, {"probabilidad": 0.5, "nodo": {"nombre": "Mal", "valor": -4}}]}, {"nombre": "No", "valor": 0}]}),
        dict(BASE, tipo="matriz", eje_x="X", eje_y="Y", cuadrantes=list("ABCD"), puntos=[{"texto": "Uno", "x": 0.1, "y": 0.9}, {"texto": "Dos", "x": 0.12, "y": 0.88}]),
        dict(BASE, tipo="hoja_de_ruta", periodos=["Ene", "Feb", "Mar"], carriles=[{"nombre": "Datos", "barras": [{"texto": "Modelo", "desde": "Ene", "hasta": "Feb"}, {"texto": "Uso", "desde": "Feb", "hasta": "Mar"}]}]),
    ]

    def test_every_type_passes_controls(self):
        self.assertEqual({s["tipo"] for s in self.SPECS}, set(diagrams.TYPES))
        for spec in self.SPECS:
            self.assertEqual(svg.svg_problems(diagrams.draw(spec, BRAND)), [], spec["tipo"])

    def test_boxes_never_overlap(self):
        for spec in self.SPECS:
            if spec["tipo"] in ("matriz",):
                continue
            text = diagrams.draw(spec, BRAND)
            boxes = [tuple(map(float, b)) for b in re.findall(r'<rect x="([\d.]+)" y="([\d.]+)" width="([\d.]+)" height="([\d.]+)"[^>]*stroke=', text)]
            for i, a in enumerate(boxes):
                for b in boxes[i + 1:]:
                    self.assertFalse(a[0] < b[0] + b[2] and a[0] + a[2] > b[0] and a[1] < b[1] + b[3] and a[1] + a[3] > b[1], spec["tipo"])

    def test_link_text_never_touches_a_box(self):
        canvas = diagrams.Canvas(BRAND)
        canvas.node("a", 0, 0, 100, "A")
        canvas.arrow([(0, 60), (100, 20)], "encima")
        with self.assertRaisesRegex(cases.GateError, "choca"):
            canvas.finish(300, 300, BASE)

    def test_bad_diagrams_explain_why(self):
        crowded = dict(self.SPECS[0], nodos=[{"id": str(i), "texto": "n"} for i in range(13)], conexiones=[])
        for spec, message in ((crowded, "divide"), (dict(BASE, tipo="otro"), "desconocido"), (dict(self.SPECS[0], conexiones=[{"de": "a", "a": "zz"}]), "mal referidos"),
                              (dict(self.SPECS[3], titulo=""), "falta titulo")):
            with self.assertRaisesRegex(cases.GateError, message):
                diagrams.draw(spec, BRAND)

    def test_controls_catch_defects(self):
        good = diagrams.draw(self.SPECS[3], BRAND)
        for bad, expected in ((good.replace('font-size="14"', 'font-size="8"'), "12 px"), (good.replace("<desc>", "<g>").replace("</desc>", "</g>"), "desc"),
                              (good.replace("</svg>", "<script/></svg>"), "script"), (good.replace("viewBox", "data-x"), "viewBox")):
            self.assertTrue([p for p in svg.svg_problems(bad) if expected in p], expected)


class BrandTests(unittest.TestCase):
    def load(self, value):
        with tempfile.TemporaryDirectory() as folder:
            cases.write_json(os.path.join(folder, "marca.json"), value)
            return theme.load(os.path.join(folder, "casos", "x"))

    def test_brand_is_shared_and_validated(self):
        self.assertEqual(self.load({"colores": {"principal": "#7a1fa2"}})["colores"]["texto"], "#191919")
        for bad in ({"colores": {"texto": "#cccccc"}}, {"colores": {"principal": "azul"}}, {"color": 1}, {"tipografia": "x;}</style>"}):
            with self.assertRaises(cases.GateError):
                self.load(bad)
        self.assertEqual(theme.problems(theme.DEFAULT), [])


class StoryTests(Solved):
    def problems(self, change):
        edit_json(self.path("historia.json"), change)
        return [d for c in review.review(self.case)["controles"] if not c["ok"] for d in c["detalle"]]

    def test_three_formats_tell_the_same(self):
        names = sorted(os.listdir(self.path("entregables")))
        self.assertEqual(names, ["mensaje.md", "one_pager.html", "presentacion.html", "tablero.html"])
        for name in ("one_pager.html", "presentacion.html"):
            page = self.text("entregables", name)
            self.assertIn("US$ 1.172", page)
            self.assertIn("--principal:" + theme.DEFAULT["colores"]["principal"], page)
            self.assertNotIn("<script", page)
            self.assertNotRegex(page, r"\{[a-z][a-z0-9_]*\}")
        self.assertTrue(self.text("entregables", "mensaje.md").startswith("Pausar la campaña"))

    def test_story_rules(self):
        self.assertTrue(self.problems(lambda s: s["decision"].update(accion="Mover 30 % del gasto")))
        self.assertTrue(self.problems(lambda s: s.update(limite="")))
        self.assertTrue(self.problems(lambda s: s["argumentos"][0]["visual"].update(query="no_existe")))

    def test_board_rules(self):
        edit_json(self.path("tablero.json"), lambda b: b["bloques"].append(b["bloques"].pop(0)))
        self.assertEqual(review.review(self.case)["veredicto"], "rechazado")


class MarkdownTests(unittest.TestCase):
    def test_conversion(self):
        html = document.markdown("# T\n\nuno\ndos **n** <b>\n\n- a\n- b\n\n| x | y |\n|---|---|\n| 1 | 2 |\n")
        for part in ("<h1>T</h1>", "<p>uno dos <strong>n</strong> &lt;b&gt;</p>", "<li>b</li>", "<td>2</td>"):
            self.assertIn(part, html)


if __name__ == "__main__":
    unittest.main()
