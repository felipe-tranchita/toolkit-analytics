"""Casos por dominio: soporte y finanzas."""
import unittest

from helpers import Solved, edit_json
from tkit import case as cases, flow, review, run


class StaffingExample(Solved):
    example = "support-staffing"

    def summary(self, key):
        result = cases.read_json(self.path("resultados", "estadistica.json"))
        return next(r for r in (dict(zip(result["columns"], x)) for x in result["rows"]) if r["id"] == key)

    def test_forecast_beats_baseline_and_feeds_staffing(self):
        self.assertEqual(self.summary("llamadas")["apto"], 1)
        self.assertGreaterEqual(self.summary("agentes_alto")["programados_maximo"], self.summary("agentes")["programados_maximo"])

    def test_unfit_model_cannot_be_presented(self):
        result = cases.read_json(self.path("resultados", "estadistica.json"))
        fit = result["columns"].index("apto")
        for row in result["rows"]:
            row[fit] = 0
        cases.write_json(self.path("resultados", "estadistica.json"), result)
        failed = {c["control"] for c in review.review(self.case)["controles"] if not c["ok"]}
        self.assertIn("Ningún hallazgo se apoya en un modelo que no validó", failed)
        self.assertIn("Ningún visual ni relato usa un modelo que no validó", failed)
        self.assertIn("Resultados idénticos al repetir el plan aprobado", failed)

    def test_machine_rounding_is_not_drift_but_a_real_change_is(self):
        path = self.path("resultados", "02_hora.json")
        result = cases.read_json(path)
        column, original = result["columns"].index("hour_share"), result["rows"][0][:]
        for factor, expected in ((1 + 1e-13, []), (1.0001, ["02_hora: el resultado guardado no coincide con repetir el plan"])):
            result["rows"][0][column] = original[column] * factor
            cases.write_json(path, result)
            self.assertEqual(run.drift(self.case), expected)

    def test_changing_the_service_target_needs_approval(self):
        edit_json(self.path("metricas.json"), lambda m: m["parametros"].update(nivel_servicio=0.95))
        self.assertEqual(flow.next_step(self.case)["paso"], "G1")
        with self.assertRaises(cases.GateError):
            run.execute(self.case)


class BudgetExample(Solved):
    example = "budget-variance"

    def test_variation_has_no_residual(self):
        result = cases.read_json(self.path("resultados", "estadistica.json"))
        row = dict(zip(result["columns"], result["rows"][0]))
        total = cases.read_json(self.path("resultados", "02_total.json"))
        self.assertAlmostEqual(row["volumen"] + row["mezcla"] + row["precio"], dict(zip(total["columns"], total["rows"][0]))["variance"], places=4)
        self.assertIn("-US$ 65.136", self.text("entregables", "mensaje.md"))


if __name__ == "__main__":
    unittest.main()
