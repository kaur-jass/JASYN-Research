"""Synthetic unit tests for Stage 6 C + G statistical, survival, network, and rewiring helpers."""

from __future__ import annotations

import math
import random
import unittest
from collections import Counter

from jasyn.research.cross_community_pipeline import (
    _fast_bipartite_rewire_step,
    _fast_directed_rewire,
)
from jasyn.research.cross_community_stats import (
    benjamini_hochberg_adjust,
    connected_component_shares,
    cox_ph_fit_breslow,
    exact_permutation_diff,
    holm_bonferroni_adjust,
    kaplan_meier,
    log_rank_test,
    moving_block_bootstrap_diff,
    normalized_mutual_information,
    spearman_rho_and_p,
    two_sided_permutation_diff,
    weighted_louvain_undirected,
)


class TestStage6CrossCommunityStats(unittest.TestCase):
    def test_holm_bonferroni_and_bh(self) -> None:
        ps = [0.01, 0.04, 0.03, 0.20]
        hb = holm_bonferroni_adjust(ps)
        self.assertAlmostEqual(hb[0], 0.04, places=6)
        self.assertAlmostEqual(hb[2], 0.09, places=6)
        self.assertAlmostEqual(hb[1], 0.09, places=6)
        self.assertAlmostEqual(hb[3], 0.20, places=6)

        bh = benjamini_hochberg_adjust(ps)
        self.assertAlmostEqual(bh[0], 0.04, places=6)
        self.assertAlmostEqual(bh[3], 0.20, places=6)
        self.assertTrue(all(0.0 <= p <= 1.0 for p in bh))

    def test_bootstrap_and_permutation_reproducible(self) -> None:
        a = [1.0, 1.1, 0.9, 1.05, 0.95, 1.0, 1.1, 0.9]
        b = [2.0, 2.1, 1.9, 2.05, 1.95, 2.0, 2.1, 1.9]
        r1 = moving_block_bootstrap_diff(a, b, block_length=2, n_boot=500, seed=6101)
        r2 = moving_block_bootstrap_diff(a, b, block_length=2, n_boot=500, seed=6101)
        self.assertEqual(r1["ci_low_95"], r2["ci_low_95"])
        self.assertGreater(r1["ci_low_95"], 0.8)

        perm = two_sided_permutation_diff(a, b, n_perm=1000, seed=6102)
        self.assertLess(perm["p_value"], 0.01)

        # Exact C(9,2)=36 asymmetric split yields 1/36 = 0.027778 (only {10,11} attains |diff|>=9.0).
        ex = exact_permutation_diff([10.0, 11.0], [1.0, 2.0, 1.5, 1.2, 1.8, 1.1, 1.4])
        self.assertEqual(ex["combinations"], 36)
        self.assertAlmostEqual(ex["p_value"], 1.0 / 36.0, places=6)

    def test_kaplan_meier_and_log_rank_right_censored(self) -> None:
        # Group A persists longer (many censored at 9), Group B exits early.
        dur_a = [9, 9, 9, 8, 7, 9, 6, 9, 8, 9]
        ev_a = [0, 0, 0, 1, 1, 0, 1, 0, 0, 0]
        dur_b = [1, 1, 2, 2, 3, 1, 2, 3, 1, 2]
        ev_b = [1, 1, 1, 1, 1, 1, 1, 1, 1, 0]
        km_a = kaplan_meier(dur_a, ev_a)
        km_b = kaplan_meier(dur_b, ev_b)
        self.assertEqual(km_a["censored"], 7)
        self.assertEqual(km_b["median_survival"], 2.0)
        self.assertIsNone(km_a["median_survival"])

        lr = log_rank_test(dur_a, ev_a, dur_b, ev_b)
        self.assertGreater(lr["chi2"], 8.0)
        self.assertLess(lr["p_value"], 0.005)

    def test_cox_ph_breslow_direction_and_schoenfeld(self) -> None:
        rng = random.Random(7)
        durations: list[float] = []
        events: list[int] = []
        covs: list[list[float]] = []
        for i in range(120):
            is_dual = 1.0 if i < 60 else 0.0
            act = rng.uniform(1.0, 5.0)
            # Overlapping stochastic survival times so MLE is finite (no separation).
            base_t = 3.0 + 2.0 * is_dual + 0.3 * act + rng.gauss(0.0, 2.2)
            t = max(1.0, min(9.0, round(base_t)))
            ev = 0 if t == 9.0 else 1
            durations.append(t)
            events.append(ev)
            covs.append([is_dual, act])
        fit = cox_ph_fit_breslow(durations, events, covs, ["is_dual_bridge", "log_activity"])
        self.assertTrue(fit["converged"])
        self.assertLess(fit["coefficients"]["is_dual_bridge"]["hazard_ratio"], 0.65)
        self.assertIn("is_dual_bridge", fit["ph_test_schoenfeld"])

    def test_connected_components_wcc_and_scc(self) -> None:
        # Cycle 0->1->2->0 plus dangling edge 2->3 and isolated pair 4->5.
        edges = [("a", "b"), ("b", "c"), ("c", "a"), ("c", "d"), ("e", "f")]
        res = connected_component_shares(edges)
        self.assertEqual(res["nodes"], 6)
        self.assertEqual(res["wcc_count"], 2)
        self.assertEqual(res["lcc_weak_size"], 4)
        self.assertEqual(res["lcc_strong_size"], 3)
        self.assertAlmostEqual(res["lcc_weak_share"], 4.0 / 6.0, places=6)
        self.assertAlmostEqual(res["lcc_strong_share"], 0.5, places=6)

    def test_louvain_and_nmi_stability(self) -> None:
        # Two dense triangles connected by a weak bridge.
        edges = [
            (0, 1, 10.0), (1, 2, 10.0), (0, 2, 10.0),
            (3, 4, 10.0), (4, 5, 10.0), (3, 5, 10.0),
            (2, 3, 0.5),
        ]
        p1, q1 = weighted_louvain_undirected(edges, 6, seed=6201)
        p2, q2 = weighted_louvain_undirected(edges, 6, seed=6202)
        self.assertGreater(q1, 0.4)
        self.assertGreater(q2, 0.4)
        self.assertAlmostEqual(normalized_mutual_information(p1, p2), 1.0, places=6)

    def test_spearman_monotonic(self) -> None:
        rho, p = spearman_rho_and_p([1, 2, 3, 4, 5, 6, 7, 8], [10, 12, 15, 22, 30, 45, 70, 99])
        self.assertAlmostEqual(rho, 1.0, places=6)
        self.assertLess(p, 0.01)

    def test_fast_directed_and_bipartite_rewire_invariants(self) -> None:
        # Directed ring + chords (no self-loops).
        n = 12
        u_arr = [i for i in range(n)] + [i for i in range(n)]
        v_arr = [(i + 1) % n for i in range(n)] + [(i + 2) % n for i in range(n)]
        shift = 5
        ul, vl, acc, _rej, cfrac = _fast_directed_rewire(u_arr, v_arr, shift, swaps=100, seed=42)
        self.assertGreater(acc, 0)
        self.assertGreater(cfrac, 0.0)
        self.assertEqual(Counter(ul), Counter(u_arr))
        self.assertEqual(Counter(vl), Counter(v_arr))
        self.assertTrue(all(u != v for u, v in zip(ul, vl, strict=True)))
        self.assertEqual(len({(u, v) for u, v in zip(ul, vl, strict=True)}), len(u_arr))

        # Bipartite degree preservation.
        a_arr = [0, 0, 1, 1, 2, 2, 3, 3, 4, 4]
        c_arr = [0, 1, 1, 2, 2, 3, 3, 4, 4, 0]
        orig_a = Counter(a_arr)
        orig_c = Counter(c_arr)
        eset = {(a_arr[i] << 4) | c_arr[i] for i in range(len(a_arr))}
        acc_b, _ = _fast_bipartite_rewire_step(
            a_arr, c_arr, eset, 4, swaps=50, rng=random.Random(44)
        )
        self.assertGreater(acc_b, 0)
        self.assertEqual(Counter(a_arr), orig_a)
        self.assertEqual(Counter(c_arr), orig_c)
        self.assertEqual(len(eset), len(a_arr))
        self.assertFalse(math.isnan(cfrac))


if __name__ == "__main__":
    unittest.main()
