"""Synthetic tests for independent blinded validation sampler."""

from __future__ import annotations

import csv
import tempfile
import unittest
from pathlib import Path

from jasyn.validation.validation_sampler import (
    SamplingCandidate,
    draw_stratified_validation_sample,
    map_category_to_stratum,
    write_validation_sample_bundle,
)


class TestValidationSampler(unittest.TestCase):
    def test_stratified_sampling_reproducibility_shortfall_and_blinding(self) -> None:
        cands = [
            SamplingCandidate(f"p-{i}", "history", "structured_inscription", "t", "c", "2026-02-01T00:00:00Z")
            for i in range(10)
        ] + [
            SamplingCandidate(f"o-{i}", "history", "candidate_service_offer", "t", "c", "2026-02-01T00:00:00Z")
            for i in range(3)  # deliberate shortfall vs target 5
        ] + [
            SamplingCandidate("p-0", "raw", "structured_inscription", "t", "c", "2026-02-01T00:00:00Z"),  # dup
            SamplingCandidate("x-1", "raw", "structured_inscription", "t", "c", "2026-02-01T00:00:00Z", eligible=False, exclusion_reason="out_of_window"),
        ]
        targets = {"structured_inscription": 5, "candidate_service_offer": 5}
        s1, m1 = draw_stratified_validation_sample(cands, stratum_targets=targets, seed=99, sampling_date_utc="2026-12-29T00:00:00Z")
        s2, _ = draw_stratified_validation_sample(cands, stratum_targets=targets, seed=99, sampling_date_utc="2026-12-29T00:00:00Z")
        self.assertEqual([r.source_post_id for r in s1], [r.source_post_id for r in s2])
        self.assertEqual(m1["total_selected"], 8)
        self.assertEqual(m1["shortfalls"], {"candidate_service_offer": 2})
        self.assertEqual(m1["duplicate_frame_ids_skipped"], 1)
        self.assertEqual(m1["ineligible_skipped"], 1)
        self.assertEqual(len({r.sample_id for r in s1}), 8)

        with tempfile.TemporaryDirectory() as tmp:
            out = write_validation_sample_bundle(s1, m1, output_dir=tmp)
            with Path(out["template_csv"]).open("r", encoding="utf-8", newline="") as fh:
                header = next(csv.reader(fh))
            # Blinding check: template MUST NOT expose stratum or parser prediction!
            self.assertNotIn("sampling_stratum", header)
            self.assertNotIn("parser_prediction", header)
            self.assertIn("reviewer_label", header)

        self.assertEqual(map_category_to_stratum("structured_inscription"), "structured_inscription")
        self.assertEqual(map_category_to_stratum("unrelated_or_unknown"), "random_background")


if __name__ == "__main__":
    unittest.main()
