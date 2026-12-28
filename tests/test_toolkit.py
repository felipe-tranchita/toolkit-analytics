"""Pruebas. Ejecutar desde la raíz: python3 -m unittest discover tests"""
import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLUGIN = os.path.join(ROOT, "plugins", "analytics-toolkit")
sys.path.insert(0, os.path.join(PLUGIN, "scripts"))
sys.path.insert(0, os.path.join(PLUGIN, "hooks"))

import tk  # noqa: E402
from tkit import case as cases, data, render, review, sql, stats  # noqa: E402
import guard  # noqa: E402
import load_rules  # noqa: E402


def quiet(function, *args, **kwargs):
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        return function(*args, **kwargs)


def edit_json(path, change):
    value = cases.read_json(path)
    change(value)
    cases.write_json(path, value)


class Solved(unittest.TestCase):
    """Un caso de ejemplo resuelto, copiado para cada prueba."""

    @classmethod
    def setUpClass(cls):
        cls.base = tempfile.mkdtemp()
        path = os.path.join(cls.base, "casos", "base")
        tk.init_case(path, "growth-funnel", with_findings=True)
        tk.run_all(path, "Prueba", simulated=False)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.base)

    def setUp(self):
        self.work = tempfile.mkdtemp()
        self.case = os.path.join(self.work, "caso")
        shutil.copytree(os.path.join(self.base, "casos", "base"), self.case)
        self.addCleanup(shutil.rmtree, self.work)

    def path(self, *parts):
        return os.path.join(self.case, *parts)


class DataTests(unittest.TestCase):
    def test_generator_is_reproducible(self):
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            data.generate(a)
            data.generate(b)
            for name in ("leads.csv", "spend.csv"):
                with open(os.path.join(a, name), "rb") as x, open(os.path.join(b, name), "rb") as y:
                    self.assertEqual(x.read(), y.read())


class PipelineTests(Solved):
    def test_cleaning_removes_defects_and_keeps_raw(self):
        raw = data.read_csv(self.path("datos", "raw", "leads.csv"))
        clean = data.read_csv(self.path("datos", "limpios", "leads.csv"))
        self.assertGreater(len(raw), len(clean))
        self.assertEqual(len(clean), len({r["lead_id"] for r in clean}))
        self.assertEqual({r["channel"] for r in clean}, set(data.CHANNELS))
        self.assertFalse([r for r in clean if r["is_test"] == "1"])
        self.assertFalse([r for r in clean if r["paid_date"] and r["paid_date"] < r["signup_date"]])

    def test_story_is_in_the_data(self):
        periods = {r["period"]: r for r in sql.load_result(self.case, "05_paid_social_periods")}
        self.assertLess(periods["jul-sep"]["activation_rate"], periods["ene-jun"]["activation_rate"] - 0.1)
        self.assertGreater(periods["jul-sep"]["cac"], periods["ene-jun"]["cac"] * 1.5)

    def test_dashboard_is_self_contained_with_gates(self):
        with open(self.path("entregables", "tablero.html"), encoding="utf-8") as handle:
            page = handle.read()
        for gate in ("G1", "G2", "G3", "G4"):
            self.assertIn(gate + " · ", page)
        self.assertIn("Datos sintéticos", page)
        for external in ("http://", "https://", "<script", "src="):
            self.assertNotIn(external, page)
        self.assertNotRegex(page, r"\{[a-z0-9_]+\}[^;:]")

    def test_queries_are_read_only(self):
        connection = sql.load_database(self.case)
        for statement in ("DELETE FROM leads", "DROP TABLE leads", "UPDATE leads SET mrr_usd = 0",
                          "ATTACH DATABASE 'x.db' AS x", "PRAGMA table_info(leads)", "SELECT 1; DELETE FROM leads"):
            with self.assertRaises(cases.GateError, msg=statement):
                sql.run_select(connection, statement)


class GateTests(Solved):
    def test_nothing_runs_without_approval(self):
        fresh = os.path.join(self.work, "nuevo")
        tk.init_case(fresh, "growth-funnel", with_findings=True)
        for step in (sql.run_queries, stats.run_analyses, review.review, render.render):
            with self.assertRaises(cases.GateError):
                step(fresh)
        self.assertEqual(quiet(tk.main, ["clean", "--case", fresh]), 2)

    def test_gates_are_ordered_and_need_a_person(self):
        fresh = os.path.join(self.work, "nuevo")
        tk.init_case(fresh, "growth-funnel")
        with self.assertRaises(cases.GateError):
            cases.decide(fresh, "G2", "Ana")
        for name in ("", "Claude", "IA"):
            with self.assertRaises(cases.GateError):
                cases.decide(fresh, "G1", name)

    def test_changing_a_definition_expires_later_gates(self):
        edit_json(self.path("metricas.json"), lambda m: m["parametros"].update(margen_bruto=0.6))
        state = {g: i["state"] for g, i in cases.status(self.case).items()}
        self.assertEqual([state["G1"], state["G2"], state["G3"]], ["vencida"] * 3)
        with self.assertRaises(cases.GateError):
            render.render(self.case)

    def test_changing_findings_expires_g3_only(self):
        edit_json(self.path("hallazgos.json"), lambda f: f.update(titulo="Otro"))
        state = cases.status(self.case)
        self.assertEqual(state["G2"]["state"], "aprobada")
        self.assertEqual(state["G3"]["state"], "vencida")

    def test_rejection_is_recorded(self):
        cases.decide(self.case, "G3", "Ana", "falta contexto", approve=False)
        self.assertEqual(cases.status(self.case)["G3"]["state"], "rechazada")
        with open(self.path("decisiones.md"), encoding="utf-8") as handle:
            self.assertIn("falta contexto", handle.read())


class ReviewTests(Solved):
    def failing(self, change, control):
        edit_json(self.path("hallazgos.json"), change)
        report = review.review(self.case)
        self.assertEqual(report["veredicto"], "rechazado")
        self.assertIn(control, [c["control"] for c in report["controles"] if not c["ok"]])
        with self.assertRaises(cases.GateError):
            cases.decide(self.case, "G3", "Ana")

    def test_hand_written_number_is_rejected(self):
        self.failing(lambda f: f["hallazgos"][0].update(texto="La activación cayó 13 puntos"),
                     "Sin cifras escritas a mano en los hallazgos")

    def test_unknown_placeholder_is_rejected(self):
        self.failing(lambda f: f.update(resumen="CAC de {inventado}"),
                     "Toda cifra de los hallazgos sale de un resultado")

    def test_undefined_metric_is_rejected(self):
        edit_json(self.path("metricas.json"), lambda m: m["metricas"].pop(5))
        cases.decide(self.case, "G1", "Ana")
        cases.decide(self.case, "G2", "Ana")
        sql.run_queries(self.case)
        report = review.review(self.case)
        self.assertEqual(report["veredicto"], "rechazado")

    def test_tampered_result_fails_reconciliation(self):
        edit_json(self.path("resultados", "06_totals.json"), lambda r: r["rows"][0].__setitem__(0, 1))
        report = review.review(self.case)
        self.assertEqual(report["veredicto"], "rechazado")


class StatsTests(unittest.TestCase):
    def test_proportions(self):
        same = stats.compare_proportions(50, 100, 50, 100)
        self.assertAlmostEqual(same["p_value"], 1.0)
        different = stats.compare_proportions(40, 100, 60, 100)
        self.assertLess(different["p_value"], 0.01)
        self.assertAlmostEqual(different["diff"], 0.2)

    def test_means_and_describe(self):
        self.assertLess(stats.compare_means([1, 2, 3, 2, 1, 2], [8, 9, 7, 8, 9, 8])["p_value"], 0.01)
        self.assertEqual(stats.describe([1, 2, 3, 4])["median"], 2.5)


class HookTests(unittest.TestCase):
    def setUp(self):
        self.plain = tempfile.mkdtemp()
        self.work = tempfile.mkdtemp()
        tk.mark_workspace(self.work)
        self.addCleanup(shutil.rmtree, self.plain)
        self.addCleanup(shutil.rmtree, self.work)

    def decision(self, command, cwd=None, tool="Bash"):
        result = guard.decide(tool, {"command": command}, cwd or self.work)
        return result[0] if result else None

    def test_approval_always_asks(self):
        command = 'python3 "/x/scripts/tk.py" approve --case c --gate G1 --by Ana'
        self.assertEqual(self.decision(command, self.plain), "ask")
        self.assertEqual(self.decision('$TK approve --case c --gate G1 --by Ana', self.plain), "ask")

    def test_gate_file_is_protected(self):
        self.assertEqual(guard.decide("Write", {"file_path": "/c/gates.json"}, self.plain)[0], "deny")
        self.assertEqual(self.decision("echo '{}' > casos/x/gates.json"), "ask")

    def test_workspace_rules(self):
        self.assertEqual(self.decision("psql -c 'DELETE FROM users'"), "deny")
        self.assertEqual(self.decision("rm -rf casos"), "deny")
        self.assertEqual(self.decision("git push origin main"), "ask")
        self.assertEqual(self.decision("curl -X POST https://example.test"), "ask")
        self.assertEqual(guard.decide("mcp__slack__send_message", {}, self.work)[0], "ask")
        self.assertIsNone(self.decision("ls casos"))

    def test_other_projects_are_not_affected(self):
        for command in ("git push", "rm -rf build", "psql -c 'DELETE FROM users'"):
            self.assertIsNone(self.decision(command, self.plain))

    def test_rules_injection_fits_the_limit(self):
        full = load_rules.build_context(self.work, "SessionStart")
        self.assertIn("Human in the loop", full)
        self.assertLess(len(full), 10000)
        self.assertLess(len(load_rules.build_context(self.plain, "SessionStart")), 500)

    def test_hook_commands_speak_json(self):
        for script, payload in (("load_rules.py", {"hook_event_name": "SubagentStart", "cwd": self.work}),
                                ("guard.py", {"tool_name": "Bash", "cwd": self.work,
                                              "tool_input": {"command": "git push"}})):
            out = subprocess.run([sys.executable, os.path.join(PLUGIN, "hooks", script)], input=json.dumps(payload),
                                 capture_output=True, text=True, check=True).stdout
            self.assertIn("hookSpecificOutput", json.loads(out))


class ManifestTests(unittest.TestCase):
    def test_components_exist(self):
        market = cases.read_json(os.path.join(ROOT, ".claude-plugin", "marketplace.json"))
        entry = market["plugins"][0]
        manifest = cases.read_json(os.path.join(ROOT, entry["source"], ".claude-plugin", "plugin.json"))
        self.assertEqual(entry["name"], manifest["name"])
        cases.read_json(os.path.join(PLUGIN, "hooks", "hooks.json"))
        for skill in ("start", "setup", "data-quality", "sql-python", "metrics", "statistics", "dashboard", "marketing"):
            with open(os.path.join(PLUGIN, "skills", skill, "SKILL.md"), encoding="utf-8") as handle:
                self.assertIn("name: " + skill + "\n", handle.read())
        for agent in ("data-engineer", "analyst", "storyteller", "reviewer"):
            self.assertTrue(os.path.exists(os.path.join(PLUGIN, "agents", agent + ".md")))

    def test_setup_doctor(self):
        with tempfile.TemporaryDirectory() as folder:
            quiet(tk.doctor, folder)
            quiet(tk.doctor, folder)
            self.assertTrue(os.path.exists(os.path.join(folder, ".analytics-toolkit")))
            with open(os.path.join(folder, "casos", "_ejemplo", "entregables", "tablero.html"), encoding="utf-8") as h:
                self.assertIn("aprobaciones simuladas", h.read())


if __name__ == "__main__":
    unittest.main()
