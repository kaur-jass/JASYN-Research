"""Synthetic tests for Stage 5 shared F robustness utilities."""

from __future__ import annotations

import unittest
from datetime import datetime, timedelta, timezone

from jasyn.robustness.robustness_metrics import (
    compute_duplication_summary,
    compute_gini_coefficient,
    compute_goh_barabasi_burstiness,
    compute_top_k_share,
    compute_tristate_spam_bounds,
    detect_co_action_episodes,
    find_near_duplicate_pairs,
)


class TestRobustnessMetrics(unittest.TestCase):
    def test_burstiness_regular_vs_sparse(self) -> None:
        base = datetime(2026, 2, 1, 0, 0, 0, tzinfo=timezone.utc)
        regular = [base + timedelta(minutes=10 * i) for i in range(5)]
        self.assertEqual(compute_goh_barabasi_burstiness(regular), -1.0)
        self.assertIsNone(compute_goh_barabasi_burstiness(regular[:2]))

    def test_co_action_episode_window_boundary(self) -> None:
        t0 = datetime(2026, 2, 1, 12, 0, 0, tzinfo=timezone.utc)
        events = [
            ("e1", "a1", "payload_x", t0),
            ("e2", "a2", "payload_x", t0 + timedelta(seconds=30)),
            ("e3", "a3", "payload_x", t0 + timedelta(seconds=60)),  # inclusive boundary
            ("e4", "a4", "payload_x", t0 + timedelta(seconds=600)),
            ("e5", "a5", "payload_x", None),  # missing ts ignored
        ]
        eps = detect_co_action_episodes(events, window_seconds=60.0, min_distinct_actors=3)
        self.assertEqual(len(eps), 1)
        self.assertEqual(eps[0].distinct_actors, 3)
        self.assertEqual(eps[0].event_ids, ("e1", "e2", "e3"))

    def test_duplication_and_near_duplicates(self) -> None:
        texts = ["Hello World!", "hello world", "Hello World!", "Totally different text"]
        dup = compute_duplication_summary(texts)
        self.assertEqual(dup["unique_exact"], 3)
        self.assertEqual(dup["unique_normalized"], 2)
        self.assertEqual(dup["repeated_templates_ge3"], 1)

        pairs = find_near_duplicate_pairs(
            [
                ("p1", "alpha beta gamma delta epsilon"),
                ("p2", "alpha beta gamma delta zeta"),
                ("p3", "completely unrelated words"),
            ],
            min_jaccard=0.6,
        )
        self.assertEqual(len(pairs), 1)
        self.assertEqual(pairs[0][:2], ("p1", "p2"))

    def test_tristate_spam_bounds_and_concentration(self) -> None:
        bounds = compute_tristate_spam_bounds([True, False, False, None, None])
        self.assertEqual(bounds["spam_unknown"], 2)
        self.assertEqual(bounds["manski_lower_bound"], 0.2)
        self.assertEqual(bounds["manski_upper_bound"], 0.6)
        self.assertAlmostEqual(bounds["observed_rate_known_only"], 1 / 3, places=5)

        self.assertEqual(compute_gini_coefficient([10, 10, 10, 10]), 0.0)
        self.assertEqual(compute_top_k_share([100, 0, 0, 0], fraction=0.25), 1.0)


if __name__ == "__main__":
    unittest.main()
