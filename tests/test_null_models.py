"""Comprehensive synthetic tests for all seven Stage 4 null models (NM-01..NM-07)."""

from __future__ import annotations

import unittest
from collections import Counter
from datetime import datetime, timezone

from jasyn.null_models.models import (
    NullModelError,
    nm01_directed_degree_preserving,
    nm02_weight_shuffle,
    nm03_bipartite_rewire,
    nm04_temporal_block_permutation,
    nm05_activity_conditioned_layer_permutation,
    nm06_author_label_permutation,
    nm07_time_reverse_events,
)


class TestAllSevenNullModels(unittest.TestCase):
    def test_nm01_directed_rewiring_and_failures(self) -> None:
        edges = [(f"u{i}", f"u{(i + 1) % 10}") for i in range(10)] + [
            (f"u{i}", f"u{(i + 2) % 10}") for i in range(10)
        ]
        rew1, d1 = nm01_directed_degree_preserving(edges, swaps=100, seed=42)
        rew2, _ = nm01_directed_degree_preserving(edges, swaps=100, seed=42)
        self.assertEqual(rew1, rew2)
        self.assertTrue(d1.invariants_passed)
        self.assertGreater(d1.accepted_operations, 0)
        self.assertEqual(Counter(u for u, _ in rew1), Counter(u for u, _ in edges))
        self.assertEqual(Counter(v for _, v in rew1), Counter(v for _, v in edges))

        # Failure cases: empty, self-loop, duplicate, unswappable 2-edge star
        with self.assertRaises(NullModelError):
            nm01_directed_degree_preserving([], swaps=5)
        with self.assertRaises(NullModelError):
            nm01_directed_degree_preserving([("a", "a"), ("b", "c")], swaps=5)
        with self.assertRaises(NullModelError):
            nm01_directed_degree_preserving([("a", "b"), ("a", "b")], swaps=5)
        with self.assertRaises(NullModelError):
            nm01_directed_degree_preserving([("a", "b"), ("a", "c")], swaps=5)  # same source -> no valid swap

    def test_nm02_weight_shuffle_and_failures(self) -> None:
        edges = [("a", "b", 1), ("b", "c", 5), ("c", "d", 10), ("d", "a", 20)]
        res, diag = nm02_weight_shuffle(edges, seed=43)
        self.assertTrue(diag.invariants_passed)
        self.assertEqual([(u, v) for u, v, _ in res], [(u, v) for u, v, _ in edges])
        self.assertEqual(Counter(w for _, _, w in res), Counter(w for _, _, w in edges))

        with self.assertRaises(NullModelError):
            nm02_weight_shuffle([("a", "b", 2), ("b", "c", 2)])

    def test_nm03_bipartite_rewire_and_failures(self) -> None:
        edges = [("a1", "c1"), ("a2", "c2"), ("a3", "c3"), ("a1", "c2"), ("a2", "c3"), ("a3", "c4")]
        res, diag = nm03_bipartite_rewire(edges, swaps=30, seed=44)
        self.assertTrue(diag.invariants_passed)
        self.assertEqual(Counter(a for a, _ in res), Counter(a for a, _ in edges))
        self.assertEqual(Counter(c for _, c in res), Counter(c for _, c in edges))

        with self.assertRaises(NullModelError):
            nm03_bipartite_rewire([("a1", "c1"), ("a1", "c1")], swaps=5)
        with self.assertRaises(NullModelError):
            nm03_bipartite_rewire([("a1", "c1"), ("a1", "c2")], swaps=5)

    def test_nm04_temporal_block_permutation(self) -> None:
        events = [(f"e{i}", f"2026-W0{(i % 4) + 1}") for i in range(16)]
        res, diag = nm04_temporal_block_permutation(events, seed=45)
        self.assertTrue(diag.invariants_passed)
        self.assertEqual(Counter(b for _, b in res), Counter(b for _, b in events))
        self.assertGreater(diag.accepted_operations, 0)

        with self.assertRaises(NullModelError):
            nm04_temporal_block_permutation([("e1", "W1"), ("e2", "W1")])

    def test_nm05_activity_conditioned_layer_permutation(self) -> None:
        records = [
            ("r1", "a1", "inscription"),
            ("r2", "a1", "discourse"),
            ("r3", "a2", "inscription"),
            ("r4", "a2", "discourse"),
            ("r5", "a3", "discourse"),
            ("r6", "a4", "inscription"),
        ]
        bins = {"a1": "high", "a2": "high", "a3": "low", "a4": "low"}
        res, diag = nm05_activity_conditioned_layer_permutation(records, activity_bin_by_author=bins, seed=46)
        self.assertTrue(diag.invariants_passed)
        self.assertEqual([r[1] for r in res], [r[1] for r in records])

        with self.assertRaises(NullModelError):
            nm05_activity_conditioned_layer_permutation(records, activity_bin_by_author={"a1": "high"})

    def test_nm06_author_label_permutation_preserves_missing(self) -> None:
        occ = [
            ("pat1", "a1", "2026-02-01T00:00:00Z"),
            ("pat1", None, "2026-02-01T01:00:00Z"),
            ("pat1", "a2", "2026-02-01T02:00:00Z"),
            ("pat2", "a3", "2026-02-01T03:00:00Z"),
            ("pat2", "a1", "2026-02-01T04:00:00Z"),
        ]
        res, diag = nm06_author_label_permutation(occ, seed=47)
        self.assertTrue(diag.invariants_passed)
        self.assertIsNone(res[1][1])  # Missing stays anchored!
        self.assertEqual([x[2] for x in res], [x[2] for x in occ])

        with self.assertRaises(NullModelError):
            nm06_author_label_permutation([("p", "a1", "t1"), ("p", "a1", "t2")])

    def test_nm07_time_reverse_events(self) -> None:
        start = datetime(2026, 2, 1, 0, 0, 0, tzinfo=timezone.utc)
        end = datetime(2026, 2, 10, 0, 0, 0, tzinfo=timezone.utc)
        ev = [
            ("e1", "a1", datetime(2026, 2, 2, 0, 0, 0, tzinfo=timezone.utc)),
            ("e2", "a2", datetime(2026, 2, 9, 0, 0, 0, tzinfo=timezone.utc)),
        ]
        rev, diag = nm07_time_reverse_events(ev, window_start=start, window_end=end)
        self.assertTrue(diag.invariants_passed)
        self.assertEqual(rev[0][0], "e2")  # e2 was near end -> now near start!
        self.assertEqual(rev[1][0], "e1")
        self.assertEqual(rev[0][2], datetime(2026, 2, 2, 0, 0, 0, tzinfo=timezone.utc))

        with self.assertRaises(NullModelError):
            nm07_time_reverse_events(
                [("bad", "a1", datetime(2026, 3, 1, 0, 0, 0, tzinfo=timezone.utc))],
                window_start=start,
                window_end=end,
            )


if __name__ == "__main__":
    unittest.main()
