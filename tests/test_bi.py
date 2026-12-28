"""Modelo de datos, modelo semántico y Excel."""
import os
import sqlite3
import tempfile
import unittest
import zipfile
import xml.etree.ElementTree as ET

from helpers import Solved, edit_json, quiet
import tk
from tkit import case as cases, modeling, plan, review, run, xlsx


class OrdersModelTests(Solved):
    example = "orders-model"

    def rows(self, name):
        result = cases.read_json(self.path("resultados", name + ".json"))
        return [dict(zip(result["columns"], r)) for r in result["rows"]]

    def test_history_is_right(self):
        versions = {r["cliente_version"]: r for r in self.rows("dim_cliente")}
        for sale in self.rows("hecho_venta"):
            version = versions[sale["cliente_version"]]
            self.assertTrue(version["valido_desde"] <= sale["fecha"] < version["valido_hasta"])
        self.assertIn("frecuente", {versions[s["cliente_version"]]["segmento"] for s in self.rows("hecho_venta")})

    def test_no_sale_is_lost(self):
        states = {r["id"]: r["estado"] for r in self.rows("calidad")}
        self.assertEqual(states.pop("productos_con_ficha"), "aviso")
        self.assertEqual(set(states.values()), {"pasa"})
        self.assertEqual(sum(1 for r in self.rows("hecho_venta") if r["producto_id"] == "sin_ficha"), 12)

    def test_design_is_valid_sql_and_accepts_the_data(self):
        base = sqlite3.connect(":memory:")
        base.execute("PRAGMA foreign_keys = ON")
        base.executescript(self.text("entregables", "modelo.sql"))
        for name in ("dim_cliente", "dim_producto", "dim_fecha", "hecho_venta"):
            rows = self.rows(name)
            base.executemany("INSERT INTO {} ({}) VALUES ({})".format(name, ",".join(rows[0]), ",".join("?" * len(rows[0]))), [list(r.values()) for r in rows])
        self.assertEqual(base.execute("SELECT COUNT(*) FROM hecho_venta").fetchone()[0], len(self.rows("hecho_venta")))

    def problems(self, change, name="modelo.json"):
        edit_json(self.path(name), change)
        return " ".join(plan.problems(self.case))

    def test_model_rules(self):
        self.assertEqual(plan.problems(self.case), [])
        self.assertIn("llave", self.problems(lambda m: m["tablas"][0].update(llave=["otra"])))
        self.assertIn("valido_desde", self.problems(lambda m: m["tablas"][2].update(historia="versiona")))
        self.assertIn("reproceso", self.problems(lambda m: m["pipeline"].pop("reproceso")))

    def test_every_key_and_link_needs_its_test(self):
        found = self.problems(lambda q: q.update(pruebas=[r for r in q["pruebas"] if r["tipo"] not in ("unico", "referencia", "suma_igual")]), "calidad.json")
        for text in ("'unico' sobre la llave de 'hecho_venta'", "falta su prueba 'referencia'", "conciliar"):
            self.assertIn(text, found)


class SupportServiceTests(Solved):
    example = "support-service"

    def test_delivers_board_specification_and_workbook(self):
        self.assertEqual(sorted(os.listdir(self.path("entregables"))), ["documento.html", "resultados.xlsx", "tablero.html"])
        self.assertIn("Medida DAX", self.text("entregables", "documento.html"))
        self.assertIn("15,3 pp frente a", self.text("entregables", "tablero.html"))

    def test_metrics_are_linked_not_redefined(self):
        edit_json(self.path("modelo_semantico.json"), lambda m: m["metricas"].append("inventada"))
        edit_json(self.path("metricas.json"), lambda m: m["metricas"][1].pop("contrapeso"))
        found = " ".join(plan.problems(self.case))
        self.assertIn("'inventada' no está definida", found)
        self.assertIn("'sla' necesita 'contrapeso'", found)


class WorkbookTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder, self.book = folder.name, os.path.join(folder.name, "a.xlsx")

    def test_round_trip_and_safe_text(self):
        rows = [["=1+1", 0.25], ["ñ & <b>", None], ["-5", 1e-7]]
        xlsx.write_workbook(self.book, [("Hoja/1", ["texto", "tasa"], rows, {"tasa": "pct"}, False), ("Hoja 1", ["a"], [[3]], {}, False)])
        with zipfile.ZipFile(self.book) as book:
            for name in book.namelist():
                ET.fromstring(book.read(name))
            self.assertNotIn(b"<f>", book.read("xl/worksheets/sheet1.xml"))
        read = xlsx.read_workbook(self.book)
        self.assertEqual(list(read), ["Hoja 1", "Hoja 1 2"])
        self.assertEqual([r[0] for r in read["Hoja 1"]], ["texto", "=1+1", "ñ & <b>", "-5"])
        self.assertEqual(float(read["Hoja 1"][3][1]), 1e-7)

    def test_dates_and_gaps(self):
        xlsx.write_workbook(self.book, [("d", ["f", "g", "h"], [[46023, None, 5]], {}, False)])
        with zipfile.ZipFile(self.book) as book:
            files = {n: book.read(n).decode("utf-8") for n in book.namelist()}
        files["xl/styles.xml"] = files["xl/styles.xml"].replace('<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>', '<xf numFmtId="14" fontId="0" fillId="0" borderId="0" xfId="0"/>', 1)
        with zipfile.ZipFile(self.book, "w") as book:
            for name, text in files.items():
                book.writestr(name, text)
        self.assertEqual(xlsx.read_workbook(self.book)["d"][1][:2], ["2026-01-01", ""])

    def test_import_never_overwrites_raw(self):
        case = os.path.join(self.folder, "casos", "x")
        xlsx.write_workbook(self.book, [("Ventas Año", ["Código", "Total US$"], [["007", 5]], {}, False), ("vacía", ["a"], [], {}, False)])
        args = ["import", "--case", case, "--file", self.book, "--sheet"]
        self.assertEqual(quiet(tk.main, args + ["Ventas Año"]), 0)
        self.assertEqual(cases.read_text(os.path.join(case, "datos", "raw", "ventas_ano.csv")), "codigo,total_us\n007,5\n")
        for sheet in ("Ventas Año", "vacía", "otra"):
            self.assertEqual(quiet(tk.main, args + [sheet]), 2, sheet)

    def test_broken_files_explain_themselves(self):
        with open(self.book, "w") as handle:
            handle.write("no es excel")
        with self.assertRaisesRegex(cases.GateError, "No se pudo leer"):
            xlsx.read_workbook(self.book)


if __name__ == "__main__":
    unittest.main()
