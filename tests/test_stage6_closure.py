"""Regression and equivalence tests for Stage 6 Closure remediation workstreams."""

from __future__ import annotations

import csv
import tempfile
import unittest
from collections import Counter
from pathlib import Path

from jasyn.parsing.mbc20_parser import PARSER_VERSION, VERIFIED_MBC20_OPS
from jasyn.research.annotation_workflow import (
    ADJUDICATION_COLUMNS,
    VAL_0393_CORRECTED_REASON,
    compute_cohens_kappa,
    consolidate_final_annotation_dataset,
    prepare_adjudication_queue,
    validate_annotation_sheet,
    validate_dual_reviewer_agreement,
)
from jasyn.research.closure_diagnostics import _stratified_cox_fit
from jasyn.research.cross_community_pipeline import _fast_directed_rewire
from jasyn.research.cross_community_stats import holm_bonferroni_adjust
from jasyn.research.null_model_completion import c_nm01_single_rewire, compute_mcmc_diagnostics
from jasyn.research.october_boundary_audit import _ts_key, _walk_comments


class TestStage6ClosureRegression(unittest.TestCase):
    def test_h_cg_01_bonferroni2_and_holm_reconciliation(self) -> None:
        # Exact reproduction of Stage 6 numbers:
        p_epaa = 3 / 10001  # 0.00029997 (exceed=2 out of 10,000)
        p_lcc = 90 / 10001  # 0.00899910 (exceed=89 out of 10,000)
        h1_bonf2 = min(1.0, 2.0 * min(p_epaa, p_lcc))
        self.assertAlmostEqual(h1_bonf2, 0.0005999400059994, places=10)

        family = [h1_bonf2, 1 / 101, 0.0, 1 / 31]
        adj = holm_bonferroni_adjust(family)
        self.assertAlmostEqual(adj[0], 3.0 * h1_bonf2, places=10)
        self.assertAlmostEqual(adj[0], 0.0017998200179982, places=10)
        self.assertAlmostEqual(adj[2], 0.0, places=12)

    def test_c11_nm01_equivalence_and_invariants_vs_python_reference(self) -> None:
        n = 20
        u_arr = [i for i in range(n)] + [i for i in range(n)] + [i for i in range(n)]
        v_arr = (
            [(i + 1) % n for i in range(n)]
            + [(i + 2) % n for i in range(n)]
            + [(i + 3) % n for i in range(n)]
        )
        shift = 6
        py_u, py_v, py_acc, _, py_cf = _fast_directed_rewire(u_arr, v_arr, shift, swaps=300, seed=42)
        c_u, c_v, c_acc, _, c_cf = c_nm01_single_rewire(u_arr, v_arr, shift, swaps=300, seed=42)
        c_u2, c_v2, _, _, c_cf2 = c_nm01_single_rewire(u_arr, v_arr, shift, swaps=300, seed=42)

        # Both preserve exact in/out degree sequences, uniqueness, and no self-loops.
        self.assertEqual(Counter(py_u), Counter(u_arr))
        self.assertEqual(Counter(py_v), Counter(v_arr))
        self.assertEqual(Counter(c_u), Counter(u_arr))
        self.assertEqual(Counter(c_v), Counter(v_arr))
        self.assertTrue(all(u != v for u, v in zip(c_u, c_v, strict=True)))
        self.assertEqual(len({(u, v) for u, v in zip(c_u, c_v, strict=True)}), len(u_arr))
        self.assertGreater(py_acc, 200)
        self.assertGreater(c_acc, 200)
        self.assertGreater(c_cf, 0.5)
        self.assertGreater(py_cf, 0.5)
        # C kernel is strictly deterministic under fixed seed.
        self.assertEqual(c_u, c_u2)
        self.assertEqual(c_v, c_v2)
        self.assertEqual(c_cf, c_cf2)

    def test_mcmc_diagnostics_rhat_and_ess(self) -> None:
        converged = [
            [0.50, 0.51, 0.49, 0.50, 0.52, 0.48, 0.50, 0.51],
            [0.49, 0.50, 0.51, 0.49, 0.50, 0.52, 0.48, 0.50],
        ]
        diag = compute_mcmc_diagnostics(converged)
        self.assertLess(diag["gelman_rubin_r_hat"], 1.05)
        self.assertGreater(diag["ess_ar1_approx"], 10.0)

        diverged = [
            [0.10, 0.11, 0.09, 0.10, 0.11, 0.10, 0.09, 0.10],
            [0.90, 0.91, 0.89, 0.90, 0.91, 0.90, 0.89, 0.90],
        ]
        diag_bad = compute_mcmc_diagnostics(diverged)
        self.assertGreater(diag_bad["gelman_rubin_r_hat"], 5.0)

    def test_october_boundary_recursive_walk_and_ts_cutoff(self) -> None:
        self.assertEqual(_ts_key("2026-10-28T11:59:59.999+00:00"), "2026-10-28T11:59:59")
        self.assertEqual(_ts_key("2026-10-28 12:00:00Z"), "2026-10-28T12:00:00")
        events: list[tuple[str, str, str, str, bool]] = []
        comments = [
            {
                "author_id": "u2",
                "created_at": "2026-10-28T11:59:59Z",
                "is_deleted": False,
                "replies": [
                    {
                        "author": {"id": "u3"},
                        "created_at": "2026-10-28T12:00:00Z",
                        "is_deleted": False,
                        "replies": [],
                    }
                ],
            }
        ]
        _walk_comments(comments, "u1", None, lambda *args: events.append(args))
        self.assertEqual(len(events), 2)
        self.assertEqual(events[0][:4], ("u2", "u1", "post_comment", "2026-10-28T11:59:59"))
        self.assertEqual(events[1][:4], ("u3", "u2", "comment_reply", "2026-10-28T12:00:00"))

    def test_stratified_cox_fit_converges(self) -> None:
        durs = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0]
        evs = [1, 1, 1, 0, 1, 0, 1, 1, 0, 1, 1, 0]
        covs = [[0.0], [1.0], [0.0], [1.0], [0.0], [1.0], [0.0], [1.0], [0.0], [1.0], [0.0], [1.0]]
        strata = [0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1]
        fit = _stratified_cox_fit(durs, evs, covs, strata, ["is_dual_bridge"])
        self.assertTrue(fit["converged"])
        self.assertEqual(fit["strata_count"], 2)

    def test_annotation_validator_rejects_leaks_duplicates_and_copies(self) -> None:
        self.assertAlmostEqual(
            compute_cohens_kappa(["a", "a", "b", "b"], ["a", "a", "b", "b"]) or 0.0, 1.0, places=6
        )
        header = [
            "sample_id", "source_post_id", "created_at_utc", "title", "content",
            "reviewer_label", "uncertainty_flag", "mixed_content_flag", "notes",
        ]
        with tempfile.TemporaryDirectory() as td:
            r1 = Path(td) / "r1.csv"
            r2 = Path(td) / "r2.csv"
            bad = Path(td) / "bad.csv"
            rows1 = [
                ["VAL-1", "p1", "2026-02-01", "t", "c", "structured_inscription", "0", "0", ""],
                ["VAL-2", "p2", "2026-02-01", "t", "c", "economic_discussion", "0", "0", ""],
            ]
            rows2 = [
                ["VAL-1", "p1", "2026-02-01", "t", "c", "structured_inscription", "0", "0", ""],
                ["VAL-2", "p2", "2026-02-01", "t", "c", "ambiguous_mixed", "1", "1", "mixed"],
            ]
            for p, rr in ((r1, rows1), (r2, rows2)):
                with p.open("w", encoding="utf-8", newline="") as fh:
                    w = csv.writer(fh)
                    w.writerow(header)
                    w.writerows(rr)
            # Identical file rejected by independence guard.
            dup_res = validate_dual_reviewer_agreement(r1, r1, expected_sample_ids={"VAL-1", "VAL-2"})
            self.assertFalse(dup_res["ready_for_agreement"])
            # Valid pair computes exact agreement & flags VAL-2 for adjudication.
            ok_res = validate_dual_reviewer_agreement(r1, r2, expected_sample_ids={"VAL-1", "VAL-2"})
            self.assertTrue(ok_res["ready_for_agreement"])
            self.assertEqual(ok_res["adjudication_required_ids"], ["VAL-2"])
            self.assertAlmostEqual(ok_res["percent_agreement"] or 0.0, 0.5, places=6)
            # Forbidden column & duplicate IDs caught.
            with bad.open("w", encoding="utf-8", newline="") as fh:
                w = csv.writer(fh)
                w.writerow([*header, "sampling_stratum"])
                w.writerow([*rows1[0], "structured_inscription"])
                w.writerow([*rows1[0], "structured_inscription"])
            bv = validate_annotation_sheet(bad)
            self.assertFalse(bv["valid"])
            self.assertTrue(any("forbidden_columns" in e for e in bv["errors"]))
            self.assertTrue(any("duplicate_sample_ids" in e for e in bv["errors"]))

    def test_prepare_adjudication_queue_preserves_originals(self) -> None:
        header = [
            "sample_id", "source_post_id", "created_at_utc", "title", "content",
            "reviewer_label", "uncertainty_flag", "mixed_content_flag", "notes",
        ]
        with tempfile.TemporaryDirectory() as td:
            r1 = Path(td) / "r1.csv"
            r2 = Path(td) / "r2.csv"
            out_adj = Path(td) / "adj"
            rows1 = [
                ["VAL-1", "p1", "2026-02-01", "t1", "c1", "structured_inscription", "0", "0", ""],
                ["VAL-2", "p2", "2026-02-02", "t2", "c2", "ambiguous_mixed", "1", "1", "n"],
            ]
            rows2 = [
                ["VAL-1", "p1", "2026-02-01", "t1", "c1", "structured_inscription", "0", "0", ""],
                ["VAL-2", "p2", "2026-02-02", "t2", "c2", "structured_inscription", "0", "0", ""],
            ]
            for p, rr in ((r1, rows1), (r2, rows2)):
                with p.open("w", encoding="utf-8", newline="") as fh:
                    w = csv.writer(fh)
                    w.writerow(header)
                    w.writerows(rr)
            res = prepare_adjudication_queue(r1, r2, out_adj, expected_sample_ids={"VAL-1", "VAL-2"})
            self.assertTrue(res["reviewer_1_unchanged"])
            self.assertTrue(res["reviewer_2_unchanged"])
            self.assertEqual(res["written_row_count"], 1)
            self.assertEqual(res["agreements_count"], 1)
            self.assertEqual(res["forbidden_columns_present"], [])
            self.assertTrue(res["matches_exact_disagreement_id_set"])
            self.assertTrue(res["all_adjudicated_labels_blank"])
            self.assertTrue(res["all_adjudication_reasons_blank"])
            self.assertFalse(res["auto_resolved"])
            self.assertFalse(res["confirmatory_testing_started"])

    def test_consolidate_final_annotation_dataset_preserves_originals_and_stats(self) -> None:
        header = [
            "sample_id", "source_post_id", "created_at_utc", "title", "content",
            "reviewer_label", "uncertainty_flag", "mixed_content_flag", "notes",
        ]
        with tempfile.TemporaryDirectory() as td:
            r1 = Path(td) / "r1.csv"
            r2 = Path(td) / "r2.csv"
            adj_in = Path(td) / "adj_in.csv"
            out = Path(td) / "out"
            rows1 = [
                ["VAL-1", "p1", "2026-02-01", "t1", "c1", "structured_inscription", "0", "0", ""],
                ["VAL-2", "p2", "2026-02-02", "t2", "c2", "ambiguous_mixed", "1", "1", "n"],
            ]
            rows2 = [
                ["VAL-1", "p1", "2026-02-01", "t1", "c1", "structured_inscription", "0", "0", ""],
                ["VAL-2", "p2", "2026-02-02", "t2", "c2", "structured_inscription", "0", "0", ""],
            ]
            for p, rr in ((r1, rows1), (r2, rows2)):
                with p.open("w", encoding="utf-8", newline="") as fh:
                    w = csv.writer(fh)
                    w.writerow(header)
                    w.writerows(rr)
            with adj_in.open("w", encoding="utf-8", newline="") as fh:
                w = csv.writer(fh)
                w.writerow([*ADJUDICATION_COLUMNS, "extra_col_1", "extra_col_2"])
                w.writerow([
                    "VAL-2", "p2", "2026-02-02", "t2", "c2",
                    "ambiguous_mixed", "structured_inscription", "ambiguous_mixed",
                    "Old reason", "x", "y",
                ])
            res = consolidate_final_annotation_dataset(
                r1, r2, adj_in, out,
                expected_r1_sha256=None,
                expected_r2_sha256=None,
                reason_overrides={"VAL-2": VAL_0393_CORRECTED_REASON},
            )
            self.assertTrue(res["original_reviewer_files"]["reviewer_1_unchanged"])
            self.assertTrue(res["original_reviewer_files"]["reviewer_2_unchanged"])
            self.assertTrue(res["validation_checks"]["adjudication_exact_9_columns"])
            self.assertEqual(res["final_outputs"]["adjudication_final_columns"], list(ADJUDICATION_COLUMNS))
            self.assertEqual(res["final_outputs"]["consolidated_dataset_rows"], 2)
            self.assertEqual(res["independent_dual_reviewer_agreement_unchanged"]["disagreements"], 1)
            self.assertEqual(res["resolution_method_counts"]["independent_dual_reviewer_agreement"], 1)
            self.assertEqual(res["resolution_method_counts"]["owner_approved_ai_assisted_adjudication"], 1)
            self.assertEqual(res["reason_corrections_applied"][0]["corrected_reason"], VAL_0393_CORRECTED_REASON)
            self.assertFalse(res["confirmatory_testing_started"])

    def test_parser_v1_preserved_unchanged(self) -> None:
        self.assertEqual(PARSER_VERSION, "1.0.0")
        self.assertEqual(VERIFIED_MBC20_OPS, frozenset({"mint", "deploy", "transfer"}))


if __name__ == "__main__":
    unittest.main()
