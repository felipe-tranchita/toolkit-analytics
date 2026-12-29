"""Coherencia del toolkit: un responsable por archivo, sin solapamientos, sin referencias rotas ni nombres viejos."""
import ast
import glob
import itertools
import os
import re
import unittest
from xml.etree import ElementTree

import build_examples
from helpers import PLUGIN
from tkit import case as cases, charts, connect, models, private, quality, routes, stats
import tk

REPO = os.path.dirname(os.path.dirname(PLUGIN))
SKILLS = {os.path.basename(os.path.dirname(p)): cases.read_text(p) for p in glob.glob(os.path.join(PLUGIN, "skills", "*", "SKILL.md"))}
AGENTS = {os.path.basename(p)[:-3]: cases.read_text(p) for p in glob.glob(os.path.join(PLUGIN, "agents", "*.md"))}
GUIDES = sorted(os.path.relpath(p, PLUGIN).replace(os.sep, "/") for f in ("skills/**/*.md", "agents/*.md", "rules/*.md") for p in glob.glob(os.path.join(PLUGIN, f), recursive=True))
DOMAINS = {"marketing", "cs-ops", "finance"}
STOP = set("de la el los las un una y o a en con para por que se si del al lo su cuando usa usalo pidan the skill ya no es son como sobre".split())


def commands():
    parser = tk.build_parser()
    return set(next(a for a in parser._actions if a.dest == "command").choices)


def text(name):
    return cases.read_text(os.path.join(PLUGIN, name))


def declared(body, label):
    line = re.search(label + r":((?:.|\n)*?)(?:\n\n|\(se aprueba|$)", body)
    # casos/marca.json la comparten todos los casos: no pertenece a ninguno.
    return {f for f in re.findall(r"`([^`]+)`", line.group(1)) if "." in f and f != "casos/marca.json"} if line else set()


class Ownership(unittest.TestCase):
    def test_agents_write_exactly_what_routes_assign(self):
        for name, body in AGENTS.items():
            expected = {f for f, who in routes.WRITERS.items() if who == name}
            with self.subTest(name):
                self.assertEqual(declared(body, "Escribe solo") & set(routes.WRITERS), expected)

    def test_each_written_file_is_explained_by_one_skill(self):
        owners = {}
        for name, body in SKILLS.items():
            for file in declared(body, "Archivos?"):
                owners.setdefault(file, []).append(name)
        written = {f for f, who in routes.WRITERS.items() if who not in ("tk", "persona")}
        self.assertEqual({f: o for f, o in owners.items() if len(o) > 1}, {})
        self.assertEqual(written - set(owners), set())
        self.assertEqual(set(owners) - set(routes.WRITERS), set())

    def test_domain_skills_own_no_files(self):
        for name in DOMAINS:
            self.assertEqual(declared(SKILLS[name], "Archivos?"), set())

    def test_every_gate_file_has_a_writer(self):
        for route, gate in itertools.product(routes.ROUTES, routes.ORDER):
            for pattern in routes.patterns([route], gate, routes.FORMATS):
                self.assertIn(pattern.lstrip("?"), routes.WRITERS)

    def test_reviewer_cannot_edit(self):
        tools = re.search(r"^tools:(.*)$", AGENTS["reviewer"], re.M).group(1)
        self.assertFalse({"Write", "Edit", "Agent"} & {t.strip() for t in tools.split(",")})


class References(unittest.TestCase):
    def test_commands_exist(self):
        known, used = commands(), {}
        for name in GUIDES + ["../../README.md", "../../docs/demo.md"]:
            for word in re.findall(r"`tk(?:\.py)? ([a-z][a-z-]*)", text(name)) + re.findall(r"tk\.py\"? ([a-z][a-z-]*)", text(name)):
                used.setdefault(word, name)
        for source in glob.glob(os.path.join(PLUGIN, "scripts", "tkit", "*.py")):
            for word in re.findall(r"'tk ([a-z][a-z-]*)", cases.read_text(source)):
                used.setdefault(word, source)
        self.assertEqual({w: f for w, f in used.items() if w not in known}, {})
        self.assertEqual(known - set(used) - {"metrics"}, set(), "comandos que ninguna guía menciona")

    def test_each_sheet_is_opened_by_its_own_skill_only(self):
        for path in [g for g in GUIDES if "/references/" in g]:
            owner, sheet = path.split("/")[1], path.split("/references/")[1]
            with self.subTest(path):
                self.assertTrue(sheet in SKILLS[owner] or any(sheet in text(g) for g in GUIDES if g.startswith("skills/{}/references".format(owner)) and g != path))
                self.assertEqual([n for n, b in SKILLS.items() if n != owner and "references/" + sheet in b], [])

    def test_mentioned_sheets_skills_and_agents_exist(self):
        for name in GUIDES:
            body = text(name)
            owner = name.split("/")[1]
            for sheet in re.findall(r"(?<![\w/-])references/([\w-]+\.md)", body):
                self.assertTrue(os.path.exists(os.path.join(PLUGIN, "skills", owner, "references", sheet)), (name, sheet))
            for skill in re.findall(r"skill `([\w-]+)`", body) + re.findall(r"skills/([\w-]+)/SKILL", body):
                self.assertIn(skill, SKILLS, name)
            for agent in re.findall(r"analytics-toolkit:([\w-]+)", body):
                self.assertIn(agent, AGENTS, name)

    def test_methods_charts_checks_and_engines_are_documented(self):
        methods = text("skills/statistics/references/metodos.md") + SKILLS["cs-ops"]
        for name in stats.methods():
            self.assertIn("`{}`".format(name), methods)
        for name in charts.TYPES:
            self.assertIn("`{}`".format(name), text("skills/visual-design/references/graficas.md"))
        for name in quality.RULES:
            self.assertIn("`{}`".format(name), SKILLS["data-quality"])
        for name in connect.ENGINES:
            self.assertIn("`{}`".format(name), text("skills/sql-python/references/conexiones.md"))
        for name in models.METHODS:
            self.assertIn(name, stats.methods())

    def test_every_guideline_has_a_source(self):
        sources = cases.read_text(os.path.join(REPO, "docs", "fuentes.md"))
        for name in ["skills/" + s for s in SKILLS] + [g[:-3] for g in GUIDES if g.startswith("rules/")]:
            self.assertIn("`{}`".format(name), sources)


class Overlap(unittest.TestCase):
    def description(self, body):
        return re.search(r"^description:\s*(.+)$", body, re.M).group(1)

    def words(self, body):
        plain = self.description(body).lower().translate(str.maketrans("áéíóúñ", "aeioun"))
        return {w for w in re.findall(r"[a-z]{3,}", plain) if w not in STOP}

    def test_skill_descriptions_are_distinct(self):
        for one, two in itertools.combinations(sorted(SKILLS), 2):
            a, b = self.words(SKILLS[one]), self.words(SKILLS[two])
            self.assertLess(len(a & b) / len(a | b), 0.25, (one, two, sorted(a & b)))

    def test_boundaries_name_real_skills(self):
        for name, body in SKILLS.items():
            for other in re.findall(r"\busa ([a-z]+(?:-[a-z]+)*)", self.description(body)):
                self.assertIn(other, SKILLS, name)

    def test_no_guideline_is_written_twice(self):
        seen = {}
        for name in GUIDES:
            for line in text(name).splitlines():
                line = line.strip(" -*").strip()
                if line.startswith("Conocimiento de dominio:"):
                    continue
                if len(line) > 60 and not line.startswith(("|", "`", "description")):
                    self.assertNotIn(line, seen, "{} repite a {}".format(name, seen.get(line)))
                    seen[line] = name

    def test_size_limits(self):
        for name in GUIDES:
            limit = 60 if "/references/" in name or name.startswith("rules/") else 150
            self.assertLessEqual(len(text(name).splitlines()), limit, name)
        self.assertLess(sum(len(self.description(b)) for b in SKILLS.values()), 8000)

    def test_start_lists_every_agent_and_domain(self):
        for name in list(AGENTS) + sorted(DOMAINS):
            self.assertIn("`{}`".format(name), SKILLS["start"])


class Repository(unittest.TestCase):
    def test_no_secrets_or_personal_paths(self):
        pattern = re.compile(r"/Users/[a-z]|[\w.]+@(gmail|hotmail|outlook)\.|gh[pousr]_\w{20}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY")
        for path in glob.glob(os.path.join(REPO, "**", "*.*"), recursive=True):
            if path.endswith((".md", ".py", ".json", ".sql", ".html", ".svg")) and "test_coherence" not in path:
                self.assertIsNone(pattern.search(cases.read_text(path)), path)

    def test_readme_images_exist_and_are_accessible(self):
        images = re.findall(r"!\[([^\]]+)\]\(([^)]+)\)", cases.read_text(os.path.join(REPO, "README.md")))
        self.assertTrue(images)
        for alt, name in images:
            root = ElementTree.parse(os.path.join(REPO, name)).getroot()
            self.assertEqual([t for t in ("title", "desc") if root.find("{http://www.w3.org/2000/svg}" + t) is None], [], alt)

    def test_no_user_output_is_tracked(self):
        tracked = private.exposed(REPO)
        self.assertEqual([f for f in tracked if re.search(r"(^|/)(casos|entregas|referencias|datos)/|\.(csv|xlsx?|parquet|db|sqlite3?|pdf|env|pem|key)$", f)], [])

    def test_code_parses_on_the_oldest_supported_python(self):
        for path in glob.glob(os.path.join(REPO, "**", "*.py"), recursive=True):
            ast.parse(cases.read_text(path), feature_version=(3, 8))

    def test_skill_cases_name_real_skills(self):
        items = cases.read_json(os.path.join(REPO, "tests", "skill_cases.json"))
        self.assertEqual({i["skill"] for i in items}, set(SKILLS))

    def test_published_examples_are_up_to_date(self):
        for name in tk.example_names():
            with self.subTest(name):
                folder = os.path.join(build_examples.TARGET, name)
                current = {f: cases.read_text(os.path.join(folder, f)) for f in cases.find(folder, "**")}
                fresh = build_examples.outputs(name)
                changed = [(f, a[:300], b[:300]) for f in sorted(set(fresh) | set(current))
                           for a, b in itertools.zip_longest(current.get(f, "").splitlines(), fresh.get(f, "").splitlines(), fillvalue="") if a != b]
                self.assertEqual(changed[:3], [], "ejecuta: python3 tests/build_examples.py")

    def test_every_route_has_a_solved_example(self):
        used = {r for name in tk.example_names() for r in cases.case_routes(os.path.join(tk.EXAMPLES, name))}
        self.assertEqual(used, set(routes.ROUTES))


if __name__ == "__main__":
    unittest.main()
