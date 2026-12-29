"""Lo que produce la persona no llega a git, se cree donde se cree."""
import os
import shutil
import subprocess
import tempfile
import unittest

import helpers  # noqa: F401
import guard
import tk
from tkit import case as cases, package, private


def git(folder, *arguments):
    identity = ["-c", "user.name=Prueba", "-c", "user.email=prueba@example.invalid", "-c", "core.excludesFile="]
    return subprocess.run(["git"] + identity + list(arguments), cwd=folder, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout.decode()


@unittest.skipUnless(shutil.which("git"), "sin git")
class PrivateTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = temp.name
        git(self.root, "init", "-q")

    def staged(self):
        git(self.root, "add", "-A")
        return git(self.root, "diff", "--cached", "--name-only").split()

    def test_nothing_reaches_git_in_a_full_run(self):
        cases.write_text(os.path.join(self.root, ".gitignore"), "propio\n")
        tk.doctor(self.root)
        for name in tk.example_names():
            case = os.path.join(self.root, "casos", name)
            tk.init_case(case, name, with_results=True)
            tk.run_all(case, "Persona", True)
        self.assertTrue(os.path.exists(os.path.join(package.package(case, "Proyecto", "Entrega"), "ficha.md")))
        cases.write_text(os.path.join(self.root, "referencias", "libro.pdf"), "x")
        cases.write_text(os.path.join(self.root, "casos", "marca.json"), "{}")
        self.assertEqual(self.staged(), [".analytics-toolkit", ".gitignore"])
        self.assertEqual(cases.read_text(os.path.join(self.root, ".gitignore")), "propio\n")

    def test_case_outside_casos_is_private_too(self):
        tk.init_case(os.path.join(self.root, "otra", "caso"), "growth-funnel")
        self.assertEqual(self.staged(), ["otra/.analytics-toolkit"])

    def test_old_case_is_covered_by_its_next_command(self):
        case = os.path.join(self.root, "viejo", "caso")
        tk.init_case(case, "growth-funnel")
        os.remove(os.path.join(case, ".gitignore"))
        self.assertTrue(private.exposed(case))
        tk.main(["next", "--case", case])
        self.assertEqual(private.exposed(case), [])

    def test_already_tracked_files_are_reported(self):
        cases.write_text(os.path.join(self.root, "casos", "c", "datos.csv"), "a\n1\n")
        git(self.root, "add", "-A")
        git(self.root, "commit", "-qm", "x")
        private.shield_workspace(self.root)
        self.assertIn("casos/c/datos.csv", private.warning(self.root, *private.FOLDERS))

    def test_never_hides_work_of_others(self):
        private.shield(self.root)
        self.assertFalse(os.path.exists(os.path.join(self.root, ".gitignore")))
        folder = os.path.join(self.root, "codigo")
        cases.write_text(os.path.join(folder, "app.py"), "")
        with self.assertRaisesRegex(cases.GateError, "ya tiene archivos"):
            tk.init_case(folder)

    def test_without_repository_there_is_no_warning(self):
        with tempfile.TemporaryDirectory() as folder:
            private.shield_workspace(folder)
            self.assertIsNone(private.warning(folder, *private.FOLDERS))

    def test_guard_asks_before_forcing_ignored_files(self):
        tk.mark_workspace(self.root)
        for command in ("git add -f casos", "git add --force .", "git -C . add -Af casos/c"):
            self.assertEqual(guard.decide("Bash", {"command": command}, self.root)[0], "ask", command)
        self.assertIsNone(guard.decide("Bash", {"command": "git add README.md docs/a-f.md"}, self.root))


if __name__ == "__main__":
    unittest.main()
