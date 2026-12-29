"""Synthetic tests for authoritative read-only InteractionsLoader."""

from __future__ import annotations

import sqlite3
import tempfile
import unittest
from pathlib import Path

from jasyn.ingestion.interactions_loader import InteractionsLoader


class TestInteractionsLoader(unittest.TestCase):
    def _build_db(self, db_path: Path) -> None:
        conn = sqlite3.connect(db_path)
        conn.executescript(
            """
            CREATE TABLE global_edges (
                source_id TEXT NOT NULL, target_id TEXT NOT NULL, self_loop INTEGER NOT NULL,
                total_weight INTEGER NOT NULL, post_comment_weight INTEGER NOT NULL,
                comment_reply_weight INTEGER NOT NULL, deleted_count INTEGER NOT NULL,
                active_months INTEGER NOT NULL, first_ts TEXT, last_ts TEXT,
                PRIMARY KEY (source_id, target_id)
            ) WITHOUT ROWID;
            CREATE TABLE monthly_edges (
                month TEXT NOT NULL, source_id TEXT NOT NULL, target_id TEXT NOT NULL,
                interaction_type TEXT NOT NULL, self_loop INTEGER NOT NULL,
                weight INTEGER NOT NULL, deleted_count INTEGER NOT NULL,
                first_ts TEXT, last_ts TEXT,
                PRIMARY KEY (month, source_id, target_id, interaction_type)
            ) WITHOUT ROWID;
            CREATE TABLE weekly_edges (
                iso_week TEXT NOT NULL, source_id TEXT NOT NULL, target_id TEXT NOT NULL,
                interaction_type TEXT NOT NULL, self_loop INTEGER NOT NULL, weight INTEGER NOT NULL,
                PRIMARY KEY (iso_week, source_id, target_id, interaction_type)
            ) WITHOUT ROWID;
            CREATE TABLE node_degrees (
                agent_id TEXT PRIMARY KEY, out_degree INTEGER NOT NULL, in_degree INTEGER NOT NULL,
                out_weight INTEGER NOT NULL, in_weight INTEGER NOT NULL, self_loop_weight INTEGER NOT NULL
            ) WITHOUT ROWID;
            INSERT INTO global_edges VALUES ('a','b',0,3,2,1,0,2,'2026-02-01T00:00:00Z','2026-03-02T00:00:00Z');
            INSERT INTO global_edges VALUES ('a','a',1,1,1,0,0,1,'2026-02-05T00:00:00Z','2026-02-05T00:00:00Z');
            INSERT INTO monthly_edges VALUES ('2026-02','a','b','post_comment',0,2,0,'2026-02-01T00:00:00Z','2026-02-01T00:00:00Z');
            INSERT INTO monthly_edges VALUES ('2026-02','a','a','post_comment',1,1,0,'2026-02-05T00:00:00Z','2026-02-05T00:00:00Z');
            INSERT INTO monthly_edges VALUES ('2026-03','a','b','comment_reply',0,1,0,'2026-03-02T00:00:00Z','2026-03-02T00:00:00Z');
            INSERT INTO weekly_edges VALUES ('2026-W05','a','b','post_comment',0,2);
            INSERT INTO weekly_edges VALUES ('2026-W06','a','a','post_comment',1,1);
            INSERT INTO weekly_edges VALUES ('2026-W10','a','b','comment_reply',0,1);
            INSERT INTO node_degrees VALUES ('a',1,0,3,0,1),('b',0,1,0,3,0);
            """
        )
        conn.commit()
        conn.close()

    def test_loaders_filters_and_reconciliation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "inter.sqlite"
            self._build_db(db_path)
            loader = InteractionsLoader(db_path)

            all_g = list(loader.iter_global_edges(include_self_loops=True))
            no_self_g = list(loader.iter_global_edges(include_self_loops=False))
            self.assertEqual(len(all_g), 2)
            self.assertEqual(len(no_self_g), 1)
            self.assertEqual(no_self_g[0].total_weight, 3)

            m_feb = list(loader.iter_monthly_edges(month_start="2026-02", month_end="2026-02", include_self_loops=False))
            self.assertEqual(len(m_feb), 1)
            self.assertEqual(m_feb[0].interaction_type, "post_comment")

            w_sub = list(loader.iter_weekly_edges(week_start="2026-W06", week_end="2026-W10"))
            self.assertEqual(len(w_sub), 2)

            nodes = list(loader.iter_node_degrees())
            self.assertEqual([n.agent_id for n in nodes], ["a", "b"])

            rec = loader.reconcile()
            self.assertTrue(rec["all_invariants_passed"])
            self.assertEqual(rec["global_events"], 4)


if __name__ == "__main__":
    unittest.main()
