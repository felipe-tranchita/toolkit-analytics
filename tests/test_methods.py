"""Cálculos comprobados contra resultados conocidos o hechos a mano."""
import csv
import os
import subprocess
import sys
import tempfile
import unittest

from helpers import PLUGIN, Solved, edit_json
from tkit import case as cases, finance, quality, review, run, stats


class DiagnosticTests(unittest.TestCase):
    def test_correlation_is_monotone(self):
        rows = [{"x": i, "y": i ** 3} for i in range(1, 31)]
        self.assertAlmostEqual(stats.correlation(rows, "x", "y")["rho"], 1.0)
        self.assertLess(stats.correlation([{"x": i, "y": -i} for i in range(30)], "x", "y")["ci_high"], 0)

    def test_concentration_is_measured(self):
        flat = stats.concentration([{"g": i, "v": 10} for i in range(10)], "g", "v")[0]
        self.assertEqual((flat["grupos_necesarios"], flat["concentrado"]), (8, 0))
        steep = stats.concentration([{"g": i, "v": v} for i, v in enumerate([90, 2, 2, 2, 2, 2])], "g", "v")[0]
        self.assertEqual((steep["grupos_necesarios"], steep["concentrado"]), (1, 1))

    def test_mix_effect_explains_the_whole_change(self):
        rows = [{"g": "a", "n0": 50, "d0": 100, "n1": 50, "d1": 100}, {"g": "b", "n0": 10, "d0": 100, "n1": 30, "d1": 300}]
        result = stats.mix_effect(rows, "g", "n0", "d0", "n1", "d1")[0]
        self.assertAlmostEqual(result["efecto_tasa"], 0)
        self.assertAlmostEqual(result["efecto_mezcla"], result["diff"])
        self.assertAlmostEqual(result["diff"], 0.2 - 0.3)

    def test_holm(self):
        rows = [{"p_value": p} for p in (0.01, 0.04, 0.03)]
        stats._adjust(rows)
        self.assertEqual([round(r["p_ajustado"], 4) for r in rows], [0.03, 0.06, 0.06])


class FinanceTests(unittest.TestCase):
    def spec(self):
        amount = lambda v: {"valor": v, "supuesto": "prueba"}
        option = lambda name, first: {"id": name, "nombre": name, "inversion": amount(first), "costo_mensual": amount(10), "beneficio_mensual": amount(110)}
        same = {"beneficio": 1, "costo": 1}
        return {"horizonte_meses": 12, "tasa_descuento_anual": 0, "escenarios": {"pesimista": {"beneficio": 0.5, "costo": 1}, "base": same, "optimista": same},
                "opciones": [option("a", 1000), option("b", 600)]}

    def test_business_case_by_hand(self):
        result = finance.business_case(self.spec())
        rows = {r[0]: dict(zip(result["columns"], r)) for r in result["rows"]}
        self.assertAlmostEqual(rows["a_base"]["van"], 200)
        self.assertEqual(rows["a_base"]["recuperacion_meses"], 10)
        self.assertAlmostEqual(rows["a_base"]["beneficio_minimo"], 1120 / 1320)
        self.assertAlmostEqual(rows["a_pesimista"]["van"], -460)
        self.assertIsNone(rows["a_pesimista"]["recuperacion_meses"])

    def test_amounts_need_a_source(self):
        spec = self.spec()
        spec["opciones"][0]["inversion"] = {"valor": 5}
        with self.assertRaisesRegex(cases.GateError, "supuesto"):
            finance.business_case(spec)

    def test_decision_tree(self):
        node = {"nombre": "x", "azar": [{"probabilidad": 0.25, "nodo": {"nombre": "a", "valor": 100}}, {"probabilidad": 0.75, "nodo": {"nombre": "b", "valor": -20}}]}
        self.assertAlmostEqual(finance.decision_tree(node), 10)
        node["azar"][0]["probabilidad"] = 0.5
        with self.assertRaises(cases.GateError):
            finance.decision_tree(node)

    def test_price_volume_mix_is_exact(self):
        rows = [{"p": "a", "u0": 100, "r0": 1000, "u1": 120, "r1": 1320}, {"p": "b", "u0": 50, "r0": 2500, "u1": 30, "r1": 1500}, {"p": "nuevo", "u0": 0, "r0": 0, "u1": 10, "r1": 200}]
        result = finance.price_volume_mix(rows, "p", "u0", "r0", "u1", "r1")[0]
        self.assertAlmostEqual(result["volumen"] + result["mezcla"] + result["precio"], 3020 - 3500)
        self.assertAlmostEqual(result["precio"], 120)


class QualityTests(unittest.TestCase):
    CLEAN = {"t": (["id", "g", "v", "f"], [{"id": "1", "g": "a", "v": "5", "f": "2026-01-01"}, {"id": "1", "g": "z", "v": "", "f": "2026-01-10"}])}
    RESULTS = {"tot": {"columns": ["n", "s"], "rows": [[2, 5]]}}

    def state(self, **rule):
        return quality.evaluate({"pruebas": [dict(rule, id="x")]}, self.CLEAN, self.RESULTS, {})["rows"][0][4]

    def test_each_rule_can_fail_and_pass(self):
        self.assertEqual(self.state(tipo="unico", tabla="t", columnas=["id"]), 1)
        self.assertEqual(self.state(tipo="unico", tabla="t", columnas=["id", "g"]), 0)
        self.assertEqual(self.state(tipo="no_nulo", tabla="t", columnas=["v"]), 1)
        self.assertEqual(self.state(tipo="valores", tabla="t", columna="g", permitidos=["a"]), 1)
        self.assertEqual(self.state(tipo="rango", tabla="t", columna="v", minimo=6), 1)
        self.assertEqual(self.state(tipo="frescura", tabla="t", columna="f", fecha_corte="2026-01-12", dias_max=1), 1)
        self.assertEqual(self.state(tipo="frescura", tabla="t", columna="f", fecha_corte="2026-01-12", dias_max=2), 0)
        self.assertEqual(self.state(tipo="recalculo", tabla="tot", columna="n", origen="t", operacion="contar"), 0)
        self.assertEqual(self.state(tipo="recalculo", tabla="tot", columna="s", origen="t", operacion="sumar", campo="v"), 0)
        self.assertEqual(self.state(tipo="recalculo", tabla="tot", columna="n", origen="t", operacion="contar_distintos", campo="id"), 1)

    def test_bad_rules_are_reported_before_running(self):
        self.assertTrue(quality.rule_problems({"pruebas": [{"id": "a", "tipo": "otra"}]}))
        self.assertTrue(quality.rule_problems({"pruebas": [{"id": "a", "tipo": "unico", "tabla": "t"}]}))
        with self.assertRaises(cases.GateError):
            self.state(tipo="unico", tabla="no_existe", columnas=["id"])


class BusinessAnalystExample(Solved):
    example = "refund-process"

    def test_document_uses_calculated_numbers(self):
        page = self.text("entregables", "documento.html")
        self.assertIn("US$ 28.452", page)
        self.assertNotIn("{caso_negocio", page)
        self.assertIn("<svg", page)

    def test_changing_an_amount_needs_approval_again(self):
        edit_json(self.path("caso_negocio.json"), lambda c: c["opciones"][0]["inversion"].update(valor=1))
        self.assertEqual(cases.status(self.case)["G2"]["state"], "vencida")
        with self.assertRaises(cases.GateError):
            run.execute(self.case)

    def test_broken_reference_is_rejected(self):
        cases.write_text(self.path("recomendacion.md"), self.text("recomendacion.md").replace("regla_base.van", "otra.van"))
        self.assertEqual(review.review(self.case)["veredicto"], "rechazado")


class ScriptTemplateTests(unittest.TestCase):
    def test_template_runs(self):
        with tempfile.TemporaryDirectory() as folder:
            source, target = os.path.join(folder, "a.csv"), os.path.join(folder, "b.csv")
            with open(source, "w", encoding="utf-8") as handle:
                handle.write("g,v\nx,1\nx,2\ny,\n")
            base = [sys.executable, os.path.join(PLUGIN, "templates", "script.py"), "--input", source, "--output", target, "--group", "g"]
            self.assertEqual(subprocess.run(base + ["--value", "v"]).returncode, 0)
            with open(target, encoding="utf-8") as handle:
                self.assertEqual(list(csv.reader(handle)), [["g", "v"], ["x", "3.0"]])
            self.assertEqual(subprocess.run(base + ["--value", "no"], capture_output=True).returncode, 2)


if __name__ == "__main__":
    unittest.main()
