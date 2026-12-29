"""Catálogo de métricas: fórmulas que calculan lo que dicen y fichas al día."""
import unittest

import build_metrics
from tkit import case as cases, finance


def result(sheet, start):
    name, formula, inputs = next(m for m in build_metrics.SHEETS[sheet][2] if m[0].startswith(start))[:3]
    return build_metrics.value(formula, inputs)


class Catalog(unittest.TestCase):
    def test_sheets_are_up_to_date(self):
        for path, content in build_metrics.outputs().items():
            with self.subTest(path):
                self.assertEqual(cases.read_text(path), content, "ejecuta: python3 tests/build_metrics.py")

    def test_every_formula_uses_exactly_its_example_values(self):
        for (domain, name), (_, _, metrics) in build_metrics.SHEETS.items():
            for metric, formula, inputs, *_rest in metrics:
                with self.subTest(metric):
                    build_metrics.value(formula, inputs)
                    code = compile(formula, metric, "eval")
                    names = set(code.co_names) | {n for c in code.co_consts if hasattr(c, "co_names") for n in c.co_names}
                    self.assertEqual(set(inputs) - names, set(), "valores de ejemplo que la fórmula no usa")

    def test_known_results(self):
        expected = {("marketing", "revenue", "MRR neto"): 3900, ("marketing", "revenue", "Crecimiento mensual compuesto"): 0.1,
                    ("marketing", "retention", "NRR"): 0.985, ("marketing", "retention", "GRR"): 0.895,
                    ("marketing", "efficiency", "LTV ("): 800, ("marketing", "efficiency", "Payback"): 7.8125,
                    ("finance", "budget", "Efecto mezcla"): -11200, ("cs-ops", "quality", "NPS"): 25,
                    ("cs-ops", "capacity", "Agentes a programar"): 20, ("cs-ops", "capacity", "Error de pronóstico"): 0.1}
        for (domain, name, start), value in expected.items():
            with self.subTest(start):
                self.assertAlmostEqual(result((domain, name), start), value, places=4)

    def test_budget_effects_add_up_like_the_toolkit(self):
        rows = [{"linea": "a", "u0": 600, "r0": 18000, "u1": 800, "r1": 23200},
                {"linea": "b", "u0": 400, "r0": 32000, "u1": 300, "r1": 24600}]
        summary = finance.price_volume_mix(rows, "linea", "u0", "r0", "u1", "r1")[0]
        price = sum((r["r1"] / r["u1"] - r["r0"] / r["u0"]) * r["u1"] for r in rows)
        volume = (1100 - 1000) * (50000 / 1000)
        mix = sum((r["u1"] - 1100 * r["u0"] / 1000) * r["r0"] / r["u0"] for r in rows)
        self.assertAlmostEqual(summary["precio"], price)
        self.assertAlmostEqual(summary["volumen"], volume)
        self.assertAlmostEqual(summary["mezcla"], mix)
        self.assertAlmostEqual(price + volume + mix, sum(r["r1"] - r["r0"] for r in rows))


if __name__ == "__main__":
    unittest.main()
