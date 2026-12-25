"""Offline checks of the incremental queries and the DAG's shell commands."""

import ast
import importlib.util
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import tarfile
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class Cursor(sqlite3.Cursor):
    """Adapt DB-API parameter markers and cursor lifetimes for in-memory tests."""

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()

    def execute(self, query, args=()):
        return super().execute(query.replace("%s", "?"), args)

    def executemany(self, query, rows):
        return super().executemany(query.replace("%s", "?"), rows)


class Connection(sqlite3.Connection):
    def cursor(self):
        return super().cursor(factory=Cursor)


class IncrementalLoad(unittest.TestCase):
    def setUp(self):
        spec = importlib.util.spec_from_file_location(
            "automation", ROOT / "module5_etl/automation.py"
        )
        self.etl = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.etl)

        db = sqlite3.connect(":memory:", factory=Connection)
        self.addCleanup(db.close)
        db.execute("ATTACH DATABASE ':memory:' AS public")
        fields = "(rowid INTEGER PRIMARY KEY, product_id INT, customer_id INT, quantity INT)"
        db.execute("CREATE TABLE main.sales_data " + fields)
        db.execute("CREATE TABLE public.sales_data " + fields)
        self.rows = [(1, 10, 100, 3), (4, 12, 101, 2), (8, 14, 102, 1)]
        db.executemany("INSERT INTO main.sales_data VALUES (?, ?, ?, ?)", self.rows)
        self.db = db

    def test_empty_target_and_nonconsecutive_ids(self):
        self.assertEqual(self.etl.get_last_rowid(self.db), 0)
        self.assertEqual(self.etl.get_latest_records(self.db, 0), self.rows)
        self.assertEqual(self.etl.insert_records(self.db, self.rows[:2]), 2)
        self.assertEqual(self.etl.get_last_rowid(self.db), 4)
        self.assertEqual(self.etl.get_latest_records(self.db, 4), [self.rows[2]])

    def test_multiple_pages_and_rerun(self):
        self.assertEqual(self.etl.synchronize(self.db, self.db, batch_size=2), 3)
        self.assertEqual(self.etl.synchronize(self.db, self.db, batch_size=2), 0)
        self.assertEqual(self.etl.get_last_rowid(self.db), 8)

    def test_invalid_batch_size(self):
        with self.assertRaises(ValueError):
            self.etl.synchronize(self.db, self.db, batch_size=0)

    def test_replay_and_empty_batch(self):
        self.assertEqual(self.etl.insert_records(self.db, self.rows), 3)
        self.assertEqual(self.etl.insert_records(self.db, self.rows), 0)
        batch = self.etl.get_latest_records(self.db, self.etl.get_last_rowid(self.db))
        self.assertEqual(batch, [])
        self.assertEqual(self.etl.insert_records(self.db, batch), 0)
        target = self.db.execute("SELECT * FROM public.sales_data ORDER BY rowid")
        self.assertEqual(target.fetchall(), self.rows)


@unittest.skipUnless(all(shutil.which(x) for x in ("bash", "cut", "awk", "tar")),
                     "Needs a Unix shell with cut, awk and tar")
class WebLog(unittest.TestCase):
    def archive(self, sample, excluded=""):
        path = ROOT / "module5_airflow/dags/process_web_log.py"
        tree = ast.parse(path.read_text(encoding="utf-8"))
        jobs = {}
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and getattr(node.func, "id", None) == "BashOperator":
                args = {arg.arg: arg.value for arg in node.keywords}
                jobs[ast.literal_eval(args["task_id"])] = ast.literal_eval(args["bash_command"])

        with tempfile.TemporaryDirectory() as folder:
            tmp = Path(folder)
            (tmp / "accesslog.txt").write_bytes(sample.encode())
            env = {**os.environ, "WEB_LOG_EXCLUDE_IP": excluded}
            for name in ("extract_data", "transform_data", "load_data"):
                subprocess.run(["bash", "-c", jobs[name]], cwd=tmp, env=env, check=True)
            with tarfile.open(tmp / "weblog.tar") as bundle:
                self.assertEqual(bundle.getnames(), ["transformed_data.txt"])
                return bundle.extractfile("transformed_data.txt").read()

    def test_default_filter_preserves_similar_addresses_and_repeats(self):
        sample = ("192.0.2.100 GET /\n192.0.2.10 GET /health\n"
                  "198.51.100.5 GET /a\n192.0.2.10 GET /health\n192.0.2.100 GET /c\n")
        self.assertEqual(self.archive(sample), b"192.0.2.100\n198.51.100.5\n192.0.2.100\n")

    def test_custom_monitor_only_produces_empty_file(self):
        sample = "203.0.113.7 GET /health\n" * 2
        self.assertEqual(self.archive(sample, excluded="203.0.113.7"), b"")


if __name__ == "__main__":
    unittest.main()
