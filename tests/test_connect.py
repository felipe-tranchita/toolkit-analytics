"""Extracción de solo lectura. SQLite se prueba de verdad; psql y bq, con programas simulados que registran lo que reciben."""
import json
import os
import sqlite3
import stat
import sys
import tempfile
import unittest
from unittest import mock

import helpers  # noqa: F401
import guard
import tk
from tkit import case as cases, connect, flow, plan

HEAD = "-- Pregunta: ¿?\n-- Grano: una fila por pedido\n\n"
FAKE = """#!{python}
import json, os, sys
with open({log!r}, "a") as handle:
    handle.write(json.dumps({{"args": sys.argv[1:], "service": os.environ.get("PGSERVICE")}}) + "\\n")
print({dry!r} if "--dry_run" in sys.argv else {out!r})
"""


class ConnectTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = self.temp.name
        self.case = os.path.join(self.root, "casos", "c")
        tk.init_case(self.case, "growth-funnel")
        for name in os.listdir(os.path.join(self.case, "datos", "raw")):
            os.remove(os.path.join(self.case, "datos", "raw", name))
        cases.decide(self.case, "G1", "Persona")
        self.db = os.path.join(self.root, "base de datos.db")
        with sqlite3.connect(self.db) as connection:
            connection.execute("CREATE TABLE pedidos (id, total)")
            connection.executemany("INSERT INTO pedidos VALUES (?, ?)", [(i, i * 10) for i in range(5)])
        connection.close()

    def declare(self, sql="SELECT id, total FROM pedidos", **item):
        item = item or {"motor": "sqlite", "archivo": self.db}
        cases.write_json(os.path.join(self.case, "fuentes.json"), {"conexiones": {"c": item}, "extracciones": {"orders": "c"}})
        cases.write_text(os.path.join(self.case, "extracciones", "orders.sql"), HEAD + sql + "\n")

    def fake(self, program, out="id,total\n1,10", dry=""):
        folder, log = os.path.join(self.root, "bin"), os.path.join(self.root, "log")
        os.makedirs(folder, exist_ok=True)
        path = os.path.join(folder, program)
        cases.write_text(path, FAKE.format(python=sys.executable, log=log, out=out, dry=dry))
        os.chmod(path, os.stat(path).st_mode | stat.S_IEXEC)
        patch = mock.patch.dict(os.environ, {"PATH": folder})
        patch.start()
        self.addCleanup(patch.stop)
        return lambda: [json.loads(line) for line in cases.read_text(log).splitlines()] if os.path.exists(log) else []

    def test_preview_reads_nothing_and_run_copies_once(self):
        self.declare()
        self.assertEqual(flow.next_step(self.case)["paso"], "extraccion")
        self.assertIn("hasta 200000 filas", connect.extract(self.case)[0])
        self.assertEqual(connect.pending(self.case), ["orders"])
        self.assertIn("5 filas", connect.extract(self.case, run=True)[0])
        self.assertEqual(flow.next_step(self.case)["paso"], "perfil")
        self.assertIn("Nada pendiente", connect.extract(self.case, run=True)[0])
        self.assertEqual(connect.drift_problems(self.case), [])

    def test_needs_g1(self):
        self.declare()
        os.remove(os.path.join(self.case, "gates.json"))
        with self.assertRaises(cases.GateError):
            connect.extract(self.case, run=True)

    def test_changed_query_or_data_is_detected(self):
        self.declare()
        connect.extract(self.case, run=True)
        self.declare("SELECT id, total FROM pedidos WHERE id > 1")
        self.assertIn("cambió después de extraer", connect.drift_problems(self.case)[0])
        self.declare()
        with open(os.path.join(self.case, "datos", "raw", "orders.csv"), "a") as handle:
            handle.write("9,9\n")
        self.assertIn("cambió después de extraer", " ".join(plan.problems(self.case)))

    def test_writes_are_rejected(self):
        for sql in ("DELETE FROM pedidos", "SELECT id FROM pedidos; DROP TABLE pedidos", "SELECT '--' AS a; DROP TABLE pedidos",
                    "SELECT id INTO copia FROM pedidos", "SELECT E'\\' ' AS a; DROP TABLE pedidos; --'", "SELECT * FROM pedidos",
                    "SELECT 1 AS a /* ' */ ; DELETE FROM pedidos -- '"):
            with self.subTest(sql):
                self.declare(sql)
                with self.assertRaises(cases.GateError):
                    connect.extract(self.case, run=True)
        connection = sqlite3.connect(self.db)
        self.assertEqual(connection.execute("SELECT COUNT(*) FROM pedidos").fetchone()[0], 5)
        connection.close()

    def test_words_inside_text_are_not_operations(self):
        self.assertEqual(plan.lint_sql(HEAD + "SELECT id, 'delete; -- x' AS nota FROM pedidos")[0], [])

    def test_row_limit(self):
        self.declare(motor="sqlite", archivo=self.db, maximo_filas=4)
        with self.assertRaisesRegex(cases.GateError, "supera 4 filas"):
            connect.extract(self.case, run=True)
        self.assertEqual(connect.pending(self.case), ["orders"])

    def test_credentials_are_rejected_without_repeating_them(self):
        for item in ({"motor": "postgresql", "servicio": "s", "password": "hola123"}, {"motor": "postgresql", "servicio": "postgres://u:hola123@h/d"}):
            self.declare(**item)
            found = connect.source_problems(self.case)
            self.assertIn("credencial", found[0])
            self.assertNotIn("hola123", " ".join(found))

    @unittest.skipIf(os.name == "nt", "el programa simulado es un script de Unix")
    def test_postgresql_runs_in_a_read_only_transaction(self):
        calls = self.fake("psql")
        self.declare(motor="postgresql", servicio="ventas_lectura", segundos=5)
        connect.extract(self.case, run=True)
        steps = [a for a in calls()[0]["args"] if not a.startswith("-")]
        self.assertEqual(calls()[0]["service"], "ventas_lectura")
        self.assertEqual([s for s in steps if s.startswith(("BEGIN", "SET", "ROLLBACK"))],
                         ["BEGIN TRANSACTION READ ONLY", "SET LOCAL statement_timeout = 5000", "ROLLBACK"])
        self.assertIn("LIMIT 200001", " ".join(steps))

    @unittest.skipIf(os.name == "nt", "el programa simulado es un script de Unix")
    def test_bigquery_checks_cost_first(self):
        calls = self.fake("bq", dry="this query will process 5000000000 bytes of data.")
        self.declare(motor="bigquery", proyecto="p")
        with self.assertRaisesRegex(cases.GateError, "5.00 GB"):
            connect.extract(self.case, run=True)
        self.assertEqual(len(calls()), 1)
        self.fake("bq", dry="respuesta rara")
        with self.assertRaisesRegex(cases.GateError, "no se ejecuta"):
            connect.extract(self.case, run=True)
        self.fake("bq", dry="this query will process 1000 bytes of data.")
        connect.extract(self.case, run=True)
        self.assertIn("--maximum_bytes_billed=1000000000", calls()[-1]["args"])

    def test_missing_client_offers_csv(self):
        self.declare(motor="postgresql", servicio="s")
        with mock.patch.dict(os.environ, {"PATH": self.root}), self.assertRaisesRegex(cases.GateError, "exporta el CSV"):
            connect.extract(self.case, run=True)

    def test_guard_asks_before_reading_a_database(self):
        self.assertEqual(guard.decide("Bash", {"command": "python3 tk.py extract --case c --run"}, self.root)[0], "ask")
        self.assertIsNone(guard.decide("Bash", {"command": "python3 tk.py extract --case c"}, self.root))


if __name__ == "__main__":
    unittest.main()
