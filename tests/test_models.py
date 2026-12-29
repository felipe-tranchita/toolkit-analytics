"""Métodos avanzados: valores conocidos y, sobre todo, que rechacen patrones inventados en ruido."""
import math
import random
import unittest

import helpers  # noqa: F401
from tkit import case as cases, finance, models, stats


def noise(seed, n, columns):
    rng = random.Random(seed)
    return [{c: rng.gauss(0, 1) for c in columns} for _ in range(n)]


class CausalTests(unittest.TestCase):
    def ab(self, x0, n0, x1, n1, effect=0.02):
        rows = [{"g": "c", "x": x0, "n": n0}, {"g": "v", "x": x1, "n": n1}]
        return models.ab_test(rows, {"group_column": "g", "groups": ["c", "v"], "success": "x", "total": "n", "efecto_minimo": effect})[0]

    def test_sample_size_matches_reference(self):
        # Valor de referencia de la fórmula clásica: 10 % a 12 %, potencia 80 %, 5 %.
        self.assertEqual(models.sample_size(0.10, 0.02), 3841)

    def test_ab_needs_size_and_even_split(self):
        self.assertEqual(self.ab(400, 4000, 480, 4000)["apto"], 1)
        self.assertEqual(self.ab(40, 400, 60, 400)["apto"], 0)
        broken = self.ab(500, 5000, 480, 4000)
        self.assertLess(broken["p_reparto"], 0.001)
        self.assertEqual(broken["apto"], 0)

    def panel(self, effect, drift=0.0, seed=1):
        rng, rows = random.Random(seed), []
        for unit in range(20):
            treated, level = unit % 2, rng.gauss(50, 5)
            for month in range(1, 13):
                value = level + month + (drift * month if treated else 0) + (effect if treated and month >= 7 else 0) + rng.gauss(0, 1)
                rows.append({"u": unit, "g": "t" if treated else "c", "p": "2026-{:02d}".format(month), "v": value})
        return models.diff_in_diff(rows, {"group_column": "g", "groups": ["c", "t"], "unit": "u", "period": "p", "inicio": "2026-07", "column": "v"})[0]

    def test_diff_in_diff_recovers_effect_and_checks_trend(self):
        result = self.panel(5)
        self.assertTrue(result["ci_low"] < 5 < result["ci_high"])
        self.assertEqual(result["apto"], 1)
        self.assertEqual(self.panel(0, drift=1.5)["apto"], 0)


class RegressionTests(unittest.TestCase):
    def test_linear_recovers_coefficients(self):
        rows = noise(1, 300, ["a", "b", "e"])
        for r in rows:
            r["y"] = 3 + 2 * r["a"] - r["b"] + r["e"]
        summary, detail = models.regression(rows, {"x": ["a", "b"], "y": "y"})
        self.assertEqual(summary["apto"], 1)
        for row, true in zip(detail["rows"], (2, -1)):
            self.assertAlmostEqual(row[1], true, delta=0.2)
            self.assertTrue(row[2] < row[1] < row[3])

    def test_logistic_recovers_odds(self):
        rng, rows = random.Random(3), noise(2, 800, ["a", "b"])
        for r in rows:
            r["y"] = int(rng.random() < models._sigmoid(-0.5 + 1.0 * r["a"]))
        summary, detail = models.regression(rows, {"x": ["a", "b"], "y": "y"}, True)
        self.assertEqual(summary["apto"], 1)
        self.assertTrue(detail["rows"][0][2] < math.e < detail["rows"][0][3])
        self.assertTrue(0.65 < summary["auc_validada"] < 0.85)

    def test_noise_rarely_passes(self):
        passed = sum(models.regression(noise(s, 60, list("abcdefy")), {"x": list("abcdef"), "y": "y"})[0]["apto"] for s in range(40))
        self.assertLessEqual(passed, 3)

    def test_repeated_variable_is_explained(self):
        rows = [dict(r, b=2 * r["a"]) for r in noise(1, 60, ["a", "y"])]
        with self.assertRaisesRegex(cases.GateError, "dicen lo mismo"):
            models.regression(rows, {"x": ["a", "b"], "y": "y"})


class SegmentTests(unittest.TestCase):
    def test_real_groups_are_found(self):
        rng = random.Random(5)
        rows = [{"a": rng.gauss(cx, 1), "b": rng.gauss(cy, 1)} for cx, cy in ((0, 0), (8, 0), (0, 8)) for _ in range(60)]
        summary, detail = models.kmeans(rows, {"columns": ["a", "b"]})
        self.assertEqual((summary["k"], summary["apto"]), (3, 1))
        self.assertEqual(sum(r[1] for r in detail["rows"]), 180)

    def invented(self, kind, seeds):
        """Cuántas veces ve grupos donde no los hay."""
        passed = 0
        for seed in seeds:
            if kind == "nube":
                rows = [{"a": r["a"], "b": r["a"] + 0.5 * r["z"]} for r in noise(seed, 120, ["a", "z"])]
            else:
                rng = random.Random(seed)
                rows = [{"a": rng.random(), "b": rng.random()} for _ in range(120)]
            passed += models.kmeans(rows, {"columns": ["a", "b"]})[0]["apto"]
        return passed

    def test_one_cloud_is_not_split(self):
        self.assertEqual(self.invented("nube", range(3)), 0)

    def test_another_cloud_is_not_split(self):
        self.assertEqual(self.invented("nube", range(3, 6)), 0)

    def test_uniform_points_are_not_split(self):
        self.assertEqual(self.invented("uniforme", range(3)), 0)

    def test_more_uniform_points_are_not_split(self):
        self.assertEqual(self.invented("uniforme", range(3, 6)), 0)

    def test_skewed_values_must_be_transformed(self):
        rng = random.Random(4)
        rows = [{"a": rng.lognormvariate(0, 1), "b": rng.gauss(0, 1)} for _ in range(120)]
        with self.assertRaisesRegex(cases.GateError, "log"):
            models.kmeans(rows, {"columns": ["a", "b"]})
        self.assertEqual(models.kmeans(rows, {"columns": ["a", "b"], "log": ["a"]})[0]["apto"], 0)

    def test_rand_index(self):
        self.assertEqual(models._rand_index([0, 0, 1, 1], [1, 1, 0, 0]), 1)
        self.assertLess(models._rand_index([0, 0, 1, 1], [0, 1, 0, 1]), 0.1)

    def test_rfm_counts_everyone(self):
        rows = [{"r": i, "f": 100 - i, "v": 10} for i in range(100)]
        summary, detail = models.rfm(rows, {"recencia": "r", "frecuencia": "f", "valor": "v"})
        self.assertEqual(sum(r[1] for r in detail["rows"]), 100)
        self.assertEqual({r[0]: r[1] for r in detail["rows"]}["activos_frecuentes"], 40)


class ForecastTests(unittest.TestCase):
    def run_forecast(self, values, **spec):
        import datetime
        start = datetime.date(2025, 1, 1)
        rows = [{"d": (start + datetime.timedelta(days=i)).isoformat(), "v": v} for i, v in enumerate(values)]
        return models.forecast(rows, dict({"time": "d", "column": "v", "horizonte": 14, "estacionalidad": 7}, **spec))

    def weekly(self, seed=1, size=8):
        rng = random.Random(seed)
        return [100 + 30 * (i % 7 < 5) + rng.gauss(0, size) for i in range(200)]

    def test_beats_the_naive_baseline_on_unseen_data(self):
        summary, detail = self.run_forecast(self.weekly())
        self.assertEqual(summary["apto"], 1)
        self.assertLess(summary["error_final"], summary["error_ingenuo_final"])
        future = [r for r in detail["rows"] if r[1] == "pronostico"]
        self.assertEqual((len(future), future[0][0]), (14, "2025-07-20"))
        self.assertTrue(all(r[4] <= r[3] <= r[5] for r in future))

    def test_random_walk_is_mostly_rejected(self):
        passed = 0
        for seed in range(20):
            rng, value, walk = random.Random(seed), 500.0, []
            for _ in range(150):
                value += rng.gauss(0, 5)
                walk.append(value)
            passed += self.run_forecast(walk, estacionalidad=1)[0]["apto"]
        self.assertLessEqual(passed, 7)

    def test_hidden_stretch_does_not_choose_the_method(self):
        values = self.weekly()
        first = self.run_forecast(values)[0]
        second = self.run_forecast(values[:-14] + [900.0] * 14)[0]
        self.assertEqual((first["metodo"], first["error_validacion"]), (second["metodo"], second["error_validacion"]))

    def test_gaps_and_short_history(self):
        rows = [{"d": "2026-01-0{}".format(i), "v": 1} for i in (1, 2, 4)]
        with self.assertRaisesRegex(cases.GateError, "huecos"):
            models.forecast(rows, {"time": "d", "column": "v", "horizonte": 1})
        with self.assertRaisesRegex(cases.GateError, "historia corta"):
            self.run_forecast(self.weekly()[:40])
        self.assertEqual(models._future(["2026-11", "2026-12"], 2), ["2027-01", "2027-02"])


class StaffingTests(unittest.TestCase):
    def test_known_erlang_values(self):
        # 100 llamadas en 30 min de 180 s: 10 erlangs. Referencia conocida: 14 agentes para 80 % en 20 s.
        self.assertLess(models.erlang_c(100, 180, 30, 13, 20)[0], 0.8)
        level, busy = models.erlang_c(100, 180, 30, 14, 20)
        self.assertAlmostEqual(level, 0.888, places=3)
        self.assertAlmostEqual(busy, 10 / 14)

    def test_schedule_adds_shrinkage(self):
        spec = {"group_column": "d", "volumen": "v", "duracion_seg": 180, "espera_seg": 20, "nivel_servicio": 0.8, "reductores": 0.3, "intervalo_min": 30}
        summary, detail = models.staffing([{"d": "x", "v": 100}, {"d": "y", "v": None}], spec)
        self.assertEqual((summary["agentes_maximo"], summary["programados_maximo"], summary["n"]), (14, 20, 1))


class ChainTests(unittest.TestCase):
    RESULTS = {"q": {"columns": ["g", "v"], "rows": [["a", 90], ["b", 10]]}}

    def test_fields_can_point_to_parameters_and_results(self):
        spec = {"analisis": [{"id": "c", "pregunta": "?", "type": "concentration", "query": "q", "group_column": "g", "column": "v", "target": {"param": "meta"}},
                             {"id": "d", "pregunta": "?", "type": "describe", "query": "detalle_c", "column": "valor"}]}
        self.assertEqual(stats.analysis_problems(spec, ["q"]), [])
        self.assertTrue(stats.analysis_problems({"analisis": spec["analisis"][::-1]}, ["q"]))
        output = stats.analyze(spec, self.RESULTS, {"meta": 0.95})
        row = dict(zip(output["estadistica"]["columns"], output["estadistica"]["rows"][0]))
        self.assertEqual(row["grupos_necesarios"], 2)
        with self.assertRaisesRegex(cases.GateError, "no existe"):
            stats.analyze(spec, self.RESULTS, {})


class PropagationTests(unittest.TestCase):
    def test_result_of_an_unfit_model_is_unfit(self):
        rows = [["2026-01-{:02d}".format(i), 100] for i in range(1, 32)]
        spec = {"analisis": [{"id": "f", "pregunta": "?", "type": "forecast", "query": "q", "time": "d", "column": "v", "horizonte": 3},
                             {"id": "s", "pregunta": "?", "type": "describe", "query": "detalle_f", "column": "pronostico"}]}
        output = stats.analyze(spec, {"q": {"columns": ["d", "v"], "rows": rows}})["estadistica"]
        self.assertEqual([dict(zip(output["columns"], r))["apto"] for r in output["rows"]], [0, 0])


class SensitivityTests(unittest.TestCase):
    def test_moves_one_amount_at_a_time(self):
        amount = lambda v: {"valor": v, "supuesto": "x"}
        option = lambda i, b: {"id": i, "nombre": i, "inversion": amount(1000), "costo_mensual": amount(0), "beneficio_mensual": amount(b)}
        same = {"beneficio": 1, "costo": 1}
        spec = {"horizonte_meses": 10, "tasa_descuento_anual": 0, "sensibilidad": 0.2, "opciones": [option("a", 110), option("b", 500)],
                "escenarios": {"pesimista": same, "base": same, "optimista": same}}
        rows = {r[0]: r for r in finance.sensitivity(spec)["rows"]}
        self.assertAlmostEqual(rows["a_beneficio_mensual"][3], -120)
        self.assertAlmostEqual(rows["a_beneficio_mensual"][4], 320)
        self.assertEqual((rows["a_beneficio_mensual"][6], rows["b_inversion"][6]), (1, 0))


if __name__ == "__main__":
    unittest.main()
