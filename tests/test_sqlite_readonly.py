"""Tests for read-only SQLite access, write blocking, and schema inspection."""

from __future__ import annotations

import sqlite3
import tempfile
import unittest
from pathlib import Path

from jasyn.core.exceptions import DataProtectionError
from jasyn.storage.sqlite import inspect_sqlite_schema, open_sqlite_readonly


class TestSqliteReadOnly(unittest.TestCase):
    def _create_synthetic_db(self, db_path: Path) -> None:
        conn = sqlite3.connect(db_path)
        try:
            conn.execute(
                "CREATE TABLE synthetic_edges ("
                "source_id TEXT NOT NULL, "
                "target_id TEXT NOT NULL, "
                "weight INTEGER NOT NULL, "
                "PRIMARY KEY (source_id, target_id)) WITHOUT ROWID;"
            )
            conn.execute("CREATE INDEX idx_weight ON synthetic_edges(weight);")
            conn.execute("CREATE VIEW heavy_edges AS SELECT * FROM synthetic_edges WHERE weight >= 2;")
            conn.execute(
                "INSERT INTO synthetic_edges (source_id, target_id, weight) VALUES (?, ?, ?);",
                ("agent_a", "agent_b", 3),
            )
            conn.commit()
        finally:
            conn.close()

    def test_readonly_allows_select_and_blocks_writes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "synthetic.sqlite"
            self._create_synthetic_db(db_path)

            with open_sqlite_readonly(db_path) as conn:
                rows = conn.execute("SELECT source_id, target_id, weight FROM synthetic_edges;").fetchall()
                self.assertEqual(rows, [("agent_a", "agent_b", 3)])

                with self.assertRaises(sqlite3.OperationalError):
                    conn.execute(
                        "INSERT INTO synthetic_edges (source_id, target_id, weight) VALUES (?, ?, ?);",
                        ("agent_c", "agent_d", 1),
                    )
                with self.assertRaises(sqlite3.OperationalError):
                    conn.execute("CREATE TABLE forbidden (id INTEGER);")

    def test_schema_inspection_reports_tables_columns_indexes_views(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "schema_test.sqlite"
            self._create_synthetic_db(db_path)

            schema = inspect_sqlite_schema(db_path)
            self.assertEqual([t.name for t in schema.tables], ["synthetic_edges"])
            self.assertEqual([c.name for c in schema.tables[0].columns], ["source_id", "target_id", "weight"])
            self.assertEqual(schema.indexes, ("idx_weight",))
            self.assertEqual(schema.views, ("heavy_edges",))

    def test_missing_and_protected_sqlite_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with self.assertRaises(FileNotFoundError):
                inspect_sqlite_schema(root / "missing.sqlite")

            protected_db = root / "data" / "processed" / "checkpoints" / "blocked.sqlite"
            protected_db.parent.mkdir(parents=True)
            self._create_synthetic_db(protected_db)
            with self.assertRaises(DataProtectionError):
                inspect_sqlite_schema(protected_db, project_root=root)


if __name__ == "__main__":
    unittest.main()
