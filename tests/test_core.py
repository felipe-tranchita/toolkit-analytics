"""Pruebas. Ejecutar desde la raíz: python3 -m unittest discover tests"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

from helpers import PLUGIN, ROOT, Solved, edit_json, quiet
import guard
import load_rules
import tk
from tkit import case as cases, data, flow, intake, package, plan, render, review, routes, run, samples, sql, stats


class DataTests(unittest.TestCase):
    def test_generator_is_reproducible(self):
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            samples.growth_funnel(a)
            samples.growth_funnel(b)
            for name in ("leads.csv", "spend.csv"):
                with open(os.path.join(a, name), "rb") as x, open(os.path.join(b, name), "rb") as y:
                    self.assertEqual(x.read(), y.read())


class PipelineTests(Solved):
    def test_cleaning_removes_defects_and_keeps_raw(self):
        raw = data.read_csv(self.path("datos", "raw", "leads.csv"))
        clean = data.read_csv(self.path("datos", "limpios", "leads.csv"))
        self.assertGreater(len(raw), len(clean))
        self.assertEqual(len(clean), len({r["lead_id"] for r in clean}))
        self.assertEqual({r["channel"] for r in clean}, set(samples.CHANNELS))
        self.assertFalse([r for r in clean if r["is_test"] == "1"])
        self.assertFalse([r for r in clean if r["paid_date"] and r["paid_date"] < r["signup_date"]])

    def test_story_is_in_the_data(self):
        periods = {r["period"]: r for r in sql.load_result(self.case, "05_paid_social_periods")}
        self.assertLess(periods["jul-sep"]["activation_rate"], periods["ene-jun"]["activation_rate"] - 0.1)
        self.assertGreater(periods["jul-sep"]["cac"], periods["ene-jun"]["cac"] * 1.5)

    def test_dashboard_is_self_contained_with_gates(self):
        with open(self.path("entregables", "tablero.html"), encoding="utf-8") as handle:
            page = handle.read().replace('xmlns="http://www.w3.org/2000/svg"', "")
        for gate in ("G1", "G2", "G3", "G4"):
            self.assertIn(gate + " · ", page)
        self.assertIn("Datos sintéticos", page)
        for external in ("http://", "https://", "<script", "src="):
            self.assertNotIn(external, page)
        self.assertNotRegex(page, r"\{[a-z0-9_]+\}[^;:]")

    def test_queries_are_read_only(self):
        connection = sql.load_database(self.case, data.cleaned(self.case)[0])
        for statement in ("DELETE FROM leads", "DROP TABLE leads", "UPDATE leads SET mrr_usd = 0",
                          "ATTACH DATABASE 'x.db' AS x", "PRAGMA table_info(leads)", "SELECT 1; DELETE FROM leads"):
            with self.assertRaises(cases.GateError, msg=statement):
                sql.run_select(connection, statement)


class GateTests(Solved):
    def test_nothing_runs_without_approval(self):
        fresh = os.path.join(self.work, "nuevo")
        tk.init_case(fresh, "growth-funnel", with_results=True)
        for step in (run.execute, review.review, render.render):
            with self.assertRaises(cases.GateError):
                step(fresh)
        self.assertEqual(quiet(tk.main, ["run", "--case", fresh]), 2)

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
        run.execute(self.case)
        report = review.review(self.case)
        self.assertIn("Ninguna cifra sin métrica definida", [c["control"] for c in report["controles"] if not c["ok"]])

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
        for skill in os.listdir(os.path.join(PLUGIN, "skills")):
            with open(os.path.join(PLUGIN, "skills", skill, "SKILL.md"), encoding="utf-8") as handle:
                self.assertIn("name: " + skill + "\n", handle.read())
        for agent in ("business-analyst", "data-engineer", "analyst", "storyteller", "reviewer"):
            self.assertTrue(os.path.exists(os.path.join(PLUGIN, "agents", agent + ".md")))

    def test_setup_doctor(self):
        with tempfile.TemporaryDirectory() as folder:
            quiet(tk.doctor, folder)
            quiet(tk.doctor, folder)
            self.assertTrue(os.path.exists(os.path.join(folder, ".analytics-toolkit")))
            with open(os.path.join(folder, "casos", "_ejemplo", "entregables", "tablero.html"), encoding="utf-8") as h:
                self.assertIn("aprobaciones simuladas", h.read())


def answer(path, **changes):
    values = {key: "dato" for key, _ in intake.FIELDS}
    values["formatos"] = "No lo sé"
    values.update(changes)
    edit_json(os.path.join(path, "caso.json"), lambda c: c.update(entrevista=values))


def fill(path, *names):
    for name in names:
        file = os.path.join(path, name)
        with open(file, encoding="utf-8") as handle:
            text = handle.read()
        cases.write_text(file, text.replace("[COMPLETAR", "[listo"))


class IntakeTests(unittest.TestCase):
    def setUp(self):
        self.work = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.work)
        self.case = os.path.join(self.work, "casos", "x")

    def test_g1_is_blocked_by_an_empty_field(self):
        tk.init_case(self.case, "growth-funnel")
        for empty in ("", "  ", "Pendiente", "N/A", None, []):
            edit_json(os.path.join(self.case, "caso.json"), lambda c: c["entrevista"].update(permisos=empty))
            with self.assertRaisesRegex(cases.GateError, "Permisos"):
                cases.decide(self.case, "G1", "Ana")
        edit_json(os.path.join(self.case, "caso.json"), lambda c: c["entrevista"].update(permisos="No lo sé"))
        cases.decide(self.case, "G1", "Ana")

    def test_unknown_answers_become_visible_assumptions(self):
        tk.init_case(self.case, route=["business-analyst"])
        self.assertEqual(quiet(tk.main, ["intake", "--case", self.case]), 1)
        self.assertFalse(os.path.exists(os.path.join(self.case, "brief.md")))
        answer(self.case, fecha="No lo sé: fin de mes")
        self.assertEqual(quiet(tk.main, ["intake", "--case", self.case]), 0)
        with open(os.path.join(self.case, "brief.md"), encoding="utf-8") as handle:
            self.assertIn("- Fecha de entrega: No lo sé: fin de mes", handle.read())

    def test_unknown_route_is_rejected(self):
        tk.init_case(self.case)
        edit_json(os.path.join(self.case, "caso.json"), lambda c: c.update(rutas=["otra"]))
        with self.assertRaises(cases.GateError):
            cases.case_routes(self.case)


class RouteTests(unittest.TestCase):
    def setUp(self):
        self.work = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.work)
        self.case = os.path.join(self.work, "casos", "x")

    def start(self, *route):
        tk.init_case(self.case, route=list(route))
        answer(self.case)
        intake.write_brief(self.case)

    def write(self, name, value):
        cases.write_json(os.path.join(self.case, name), value)

    def tree(self):
        leaf = lambda text: {"nombre": text, "hipotesis": [{"texto": text, "evidencia": "e", "fuente": "f", "prioridad": "alta"}]}
        self.write("arbol.json", {"problema": "Demora", "ramas": [leaf("Una"), leaf("Dos")], "fuera_de_alcance": []})

    def step(self):
        return flow.next_step(self.case)

    def test_business_analyst_without_data(self):
        self.start("business-analyst")
        self.assertEqual(self.step()["paso"], "G1")
        cases.decide(self.case, "G1", "Ana")
        self.assertEqual(self.step()["responsable"], "business-analyst")
        with self.assertRaisesRegex(cases.GateError, "sin completar"):
            cases.decide(self.case, "G2", "Ana")
        self.tree()
        cases.decide(self.case, "G2", "Ana")
        run.execute(self.case)
        self.assertEqual(self.step()["paso"], "resultado")
        self.assertEqual(review.review(self.case)["veredicto"], "rechazado")
        fill(self.case, "recomendacion.md")
        self.assertEqual(self.step()["responsable"], "reviewer")
        self.assertEqual(review.review(self.case)["veredicto"], "aprobado")
        cases.decide(self.case, "G3", "Ana")
        self.assertEqual(self.step()["paso"], "entrega")
        render.render(self.case)
        self.assertEqual(self.step()["paso"], "cierre")
        target = package.package(self.case, "Proyecto Ñandú", "Entrega 1")
        self.assertIn(os.path.join("entregas", "proyecto-nandu"), target)
        self.assertEqual(sorted(os.listdir(target)), ["documento.html", "ficha.md"])

    def test_tree_rules_block_g2(self):
        self.start("business-analyst")
        cases.decide(self.case, "G1", "Ana")
        self.tree()
        edit_json(os.path.join(self.case, "arbol.json"), lambda t: t["ramas"][1].update(hipotesis=t["ramas"][0]["hipotesis"]))
        with self.assertRaisesRegex(cases.GateError, "repetida"):
            cases.decide(self.case, "G2", "Ana")

    def test_combined_routes_need_every_file(self):
        self.start("business-analyst", "data-analyst")
        self.assertEqual(self.step()["responsable"], "metrics")
        wanted = routes.patterns(["business-analyst", "data-analyst"], "G2")
        self.assertIn("arbol.json", wanted)
        self.assertIn("consultas/*.sql", wanted)
        self.assertEqual(len(wanted), len({w.lstrip("?") for w in wanted}))

    def test_every_template_starts_incomplete(self):
        for name in {t for names in routes.TEMPLATES.values() for t in names}:
            with open(os.path.join(PLUGIN, "templates", name), encoding="utf-8") as handle:
                self.assertIn(cases.INCOMPLETE, handle.read(), name)


class FlowTests(Solved):
    def test_example_walks_step_by_step(self):
        fresh, seen = os.path.join(self.work, "casos", "paso"), []
        tk.init_case(fresh, "growth-funnel")
        actions = {
            "perfil": lambda: data.profile(fresh),
            "ejecucion": lambda: run.execute(fresh), "resultado": lambda: tk.copy_example(fresh, "growth-funnel", "resultado"),
            "revision": lambda: review.review(fresh), "entrega": lambda: render.render(fresh)}
        for _ in range(12):
            step = flow.next_step(fresh)
            seen.append(step["paso"])
            if step["paso"] == "cierre":
                break
            actions.get(step["paso"], lambda: cases.decide(fresh, step["paso"], "Ana"))()
        self.assertEqual(seen, ["G1", "perfil", "G2", "ejecucion", "resultado", "revision", "G3", "entrega", "cierre"])

    def test_changes_send_the_case_back(self):
        self.assertEqual(flow.next_step(self.case)["paso"], "cierre")
        edit_json(self.path("hallazgos.json"), lambda f: f.update(titulo="Otro"))
        self.assertEqual(flow.next_step(self.case)["paso"], "revision")
        with open(self.path("consultas", "06_totals.sql"), "a", encoding="utf-8") as handle:
            handle.write("-- cambio\n")
        self.assertEqual(flow.next_step(self.case)["paso"], "G2")

    def test_drift_is_detected(self):
        self.assertEqual(run.drift(self.case), [])
        edit_json(self.path("resultados", "02_unit_economics.json"), lambda r: r["rows"][0].__setitem__(1, 1))
        self.assertEqual(len(run.drift(self.case)), 1)
        cases.write_json(self.path("resultados", "extra.json"), {"consulta": "extra", "columns": ["id"], "rows": []})
        self.assertEqual(len(run.drift(self.case)), 2)
        edit_json(self.path("ejecucion.json"), lambda r: r.update(version="0.0"))
        self.assertIn("run", run.drift(self.case)[0])


class SqlGuideTests(unittest.TestCase):
    HEAD = "-- Pregunta: x\n-- Grano: y\n\n"

    def test_errors(self):
        for body, expected in (("SELECT * FROM t", "SELECT *"), ("DELETE FROM t", "escritura"), ("SELECT a FROM t; SELECT b FROM t", "sentencia"),
                               ("SELECT a FROM t JOIN u", "JOIN"), ("WITH x AS (SELECT t.* FROM t) SELECT a FROM x", "SELECT *")):
            self.assertTrue([e for e in plan.lint_sql(self.HEAD + body)[0] if expected in e], body)
        self.assertTrue(plan.lint_sql("SELECT a FROM t")[0])

    def test_text_and_comments_are_not_commands(self):
        self.assertEqual(plan.lint_sql(self.HEAD + "-- no delete\nSELECT a, COUNT(*) AS n FROM t WHERE b = 'drop; update' GROUP BY a"), ([], []))

    def test_warnings(self):
        found = plan.lint_sql(self.HEAD + "SELECT a / SUM(b) AS r FROM t WHERE c LIKE '%x' AND d BETWEEN '2026-01-01' AND '2026-02-01'")[1]
        self.assertEqual(len(found), 3)


class PackageTests(Solved):
    def test_package_versions_and_requires_approval(self):
        tk.mark_workspace(self.work)
        first = package.package(self.case, "Growth", "Tablero Q3")
        second = package.package(self.case, "Growth", "Tablero Q3")
        self.assertEqual(second, first + "_v2")
        with open(os.path.join(first, "ficha.md"), encoding="utf-8") as handle:
            text = handle.read()
        for expected in ("tablero.html", "leads.csv", "Uso interno", "Fecha de entrega: No lo sé"):
            self.assertIn(expected, text)
        edit_json(self.path("hallazgos.json"), lambda f: f.update(titulo="Otro"))
        with self.assertRaises(cases.GateError):
            package.package(self.case, "Growth", "Tablero Q3")

    def test_review_must_match_what_is_approved(self):
        edit_json(self.path("hallazgos.json"), lambda f: f.update(titulo="Otro"))
        with self.assertRaisesRegex(cases.GateError, "versión actual"):
            cases.decide(self.case, "G3", "Ana")
        review.review(self.case)
        cases.decide(self.case, "G3", "Ana")

    def test_g4_covers_any_format(self):
        cases.decide(self.case, "G4", "Ana")
        cases.write_text(self.path("entregables", "sub", "one_pager.svg"), "<svg/>")
        self.assertEqual(cases.status(self.case)["G4"]["state"], "vencida")

    def test_protect_keeps_the_existing_gitignore(self):
        path = os.path.join(self.work, ".gitignore")
        cases.write_text(path, "/casos/\n*.log")
        self.assertEqual(package.protect(self.work), ["entregas/", "referencias/"])
        self.assertEqual(package.protect(self.work), [])
        with open(path, encoding="utf-8") as handle:
            self.assertTrue(handle.read().startswith("/casos/\n*.log\n#"))


class GuidelineTests(unittest.TestCase):
    def test_every_rule_and_skill_declares_its_source(self):
        with open(os.path.join(ROOT, "docs", "fuentes.md"), encoding="utf-8") as handle:
            text = handle.read()
        names = ["rules/" + n[:-3] for n in os.listdir(os.path.join(PLUGIN, "rules")) if n.endswith(".md")]
        names += ["skills/" + n for n in os.listdir(os.path.join(PLUGIN, "skills")) if not n.startswith(".")]
        for name in names:
            self.assertIn("`" + name + "`", text)

    def test_size_and_model(self):
        for name in os.listdir(os.path.join(PLUGIN, "skills")):
            path = os.path.join(PLUGIN, "skills", name, "SKILL.md")
            if os.path.exists(path):
                with open(path, encoding="utf-8") as handle:
                    self.assertLessEqual(len(handle.readlines()), 150, name)
        for name in os.listdir(os.path.join(PLUGIN, "agents")):
            with open(os.path.join(PLUGIN, "agents", name), encoding="utf-8") as handle:
                self.assertRegex(handle.read(), r"\nmodel: \w+\n", name)

    def test_routing_cases_are_balanced(self):
        items = cases.read_json(os.path.join(ROOT, "tests", "routing_cases.json"))
        for route in routes.ROUTES:
            self.assertEqual(sum(1 for i in items if i["ruta"] == route), 10)


if __name__ == "__main__":
    unittest.main()
