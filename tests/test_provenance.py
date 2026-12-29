"""Tests for provenance records, registry persistence, and protected-input blocking."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from jasyn.core.exceptions import DataProtectionError, ProvenanceError, ReadOnlyViolationError
from jasyn.core.paths import ProjectPaths
from jasyn.core.provenance import InputDatasetRef, ProvenanceRecord, ProvenanceRegistry


class TestProvenance(unittest.TestCase):
    def test_input_ref_blocks_protected_paths_without_reading(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            protected = root / "data" / "processed" / "checkpoints" / "synthetic_unblinding_key.csv"
            protected.parent.mkdir(parents=True)
            protected.write_text("do not read\n", encoding="utf-8")

            with self.assertRaises(DataProtectionError):
                InputDatasetRef.from_path(
                    "restricted_test",
                    protected,
                    project_root=root,
                    compute_hash=True,
                )

    def test_input_ref_computes_hash_for_allowed_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            sample = root / "data" / "raw" / "sample.csv"
            sample.parent.mkdir(parents=True)
            sample.write_text("id,value\n1,hello\n", encoding="utf-8")

            ref = InputDatasetRef.from_path(
                "raw_sample",
                sample,
                project_root=root,
                compute_hash=True,
            )
            self.assertEqual(ref.source_path, "data/raw/sample.csv")
            self.assertIsNotNone(ref.sha256)
            self.assertEqual(len(ref.sha256 or ""), 64)
            self.assertGreater(ref.size_bytes or 0, 0)

    def test_registry_roundtrip_and_readonly_guard(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            paths = ProjectPaths.from_root(root)
            registry_path = paths.provenance_dir / "registry.jsonl"
            registry = ProvenanceRegistry(registry_path, paths=paths)

            record = registry.create_and_record(
                record_id="prov-001",
                output_path=paths.derived_data_dir / "summary.csv",
                transformation_description="Aggregated synthetic counts.",
                inputs=[
                    InputDatasetRef(
                        dataset_id="raw_sample",
                        source_path="data/raw/sample.csv",
                        size_bytes=123,
                    )
                ],
                configuration={"min_weight": 2},
                validation_status="passed",
            )
            loaded = registry.load_all()
            self.assertEqual(len(loaded), 1)
            self.assertEqual(loaded[0].record_id, record.record_id)
            self.assertEqual(loaded[0].configuration["min_weight"], 2)

            with self.assertRaises(ReadOnlyViolationError):
                ProvenanceRegistry(paths.data_dir / "illegal_registry.jsonl", paths=paths)

    def test_invalid_validation_status_and_malformed_registry_raise(self) -> None:
        with self.assertRaises(ProvenanceError):
            ProvenanceRecord(
                record_id="bad-1",
                output_path="outputs/derived/x.csv",
                transformation_description="Test",
                validation_status="unknown_status",
            )

        with tempfile.TemporaryDirectory() as tmp:
            bad_reg = Path(tmp) / "bad.jsonl"
            bad_reg.write_text("{not-json\n", encoding="utf-8")
            with self.assertRaises(ProvenanceError):
                ProvenanceRegistry(bad_reg).load_all()


if __name__ == "__main__":
    unittest.main()
