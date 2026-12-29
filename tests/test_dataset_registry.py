"""Tests for metadata-only dataset discovery and role classification."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from jasyn.core.exceptions import DataProtectionError
from jasyn.storage.dataset_registry import DatasetRegistry, classify_dataset_role


class TestDatasetRegistry(unittest.TestCase):
    def test_discover_excludes_protected_directories_and_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            raw = root / "data" / "raw" / "posts.json"
            raw.parent.mkdir(parents=True)
            raw.write_text("[]", encoding="utf-8")

            manifest = root / "data" / "history" / "manifest" / "manifest-2026-02.json"
            manifest.parent.mkdir(parents=True)
            manifest.write_text("{}", encoding="utf-8")

            secret = root / "data" / "processed" / "checkpoints" / "phase10_unblinding_key_231.csv"
            secret.parent.mkdir(parents=True)
            secret.write_text("a,b\n", encoding="utf-8")

            reviewer = root / "data" / "processed" / "annotation" / "human_annotation_pilot_20_R1.csv"
            reviewer.parent.mkdir(parents=True)
            reviewer.write_text("a,b\n", encoding="utf-8")

            registry = DatasetRegistry.discover_from_directory(root / "data", project_root=root)
            rel_paths = [entry.relative_path for entry in registry.list_entries()]
            self.assertEqual(
                rel_paths,
                ["data/history/manifest/manifest-2026-02.json", "data/raw/posts.json"],
            )
            self.assertEqual(
                [e.relative_path for e in registry.list_entries(role="raw_snapshot_source")],
                ["data/raw/posts.json"],
            )

    def test_discover_rejects_protected_root_directory(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cp = root / "data" / "processed" / "checkpoints"
            cp.mkdir(parents=True)
            with self.assertRaises(DataProtectionError):
                DatasetRegistry.discover_from_directory(cp, project_root=root)

    def test_classify_dataset_role(self) -> None:
        self.assertEqual(classify_dataset_role("data/raw/posts.json"), "raw_snapshot_source")
        self.assertEqual(
            classify_dataset_role("data/history/manifest/manifest-2026-02.json"),
            "historical_manifest",
        )
        self.assertEqual(
            classify_dataset_role("data/history/posts/posts-2026-02.jsonl.zst"),
            "historical_source_archive",
        )
        self.assertEqual(
            classify_dataset_role("data/processed/indexes/jasyn_catalog.sqlite"),
            "derived_index",
        )
        self.assertEqual(
            classify_dataset_role("data/processed/cleaned/agents_cleaned.csv"),
            "derived_cleaned",
        )


if __name__ == "__main__":
    unittest.main()
