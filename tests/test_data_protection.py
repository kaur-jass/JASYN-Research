"""Tests for protected-resource exclusion policy and safe directory traversal."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from jasyn.core.data_protection import (
    DEFAULT_PROTECTED_EXACT_PATHS,
    ProtectionPolicy,
    default_protection_policy,
)
from jasyn.core.exceptions import DataProtectionError


class TestDataProtection(unittest.TestCase):
    def test_known_restricted_key_paths_are_blocked(self) -> None:
        policy = default_protection_policy()
        for rel in DEFAULT_PROTECTED_EXACT_PATHS:
            with self.subTest(path=rel):
                decision = policy.evaluate(rel)
                self.assertFalse(decision.allowed)
                self.assertIsNotNone(decision.rule_id)
                with self.assertRaises(DataProtectionError):
                    policy.assert_allowed(rel)

    def test_protected_directories_and_tokens_blocked(self) -> None:
        policy = default_protection_policy()
        blocked = [
            "data/processed/phase10_validation/checkpoints/anything.csv",
            "data/processed/phase10_validation/checkpoints/backups/old.md",
            "data/processed/annotation/human_annotation_pilot_20_R1.csv",
            "data/processed/phase10_validation/phase10_reviewer_R2.csv",
            "data/processed/phase9_prohibited_marketplace/checkpoints/phase9_candidates.sqlite-wal",
            "some/dir/sample_unblinding_map.csv",
            "some/dir/file_DO_NOT_SHARE.csv",
        ]
        for rel in blocked:
            with self.subTest(path=rel):
                self.assertTrue(policy.is_protected(rel))

    def test_normal_source_files_allowed(self) -> None:
        policy = default_protection_policy()
        allowed = [
            "data/raw/posts.json",
            "data/raw/submolts.json",
            "data/history/manifest/manifest-2026-02.json",
            "data/processed/cleaned/agents_cleaned.csv",
            "data/processed/indexes/jasyn_catalog.sqlite",
        ]
        for rel in allowed:
            with self.subTest(path=rel):
                self.assertFalse(policy.is_protected(rel))

    def test_allowlist_prefixes_restrict_discovery(self) -> None:
        policy = ProtectionPolicy(allowed_prefixes=("data/raw", "data/history/manifest"))
        self.assertFalse(policy.is_protected("data/raw/metadata.json"))
        self.assertFalse(policy.is_protected("data/history/manifest/manifest-2026-02.json"))
        self.assertTrue(policy.is_protected("data/processed/cleaned/agents_cleaned.csv"))

    def test_iter_allowed_files_prunes_protected_directories(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            safe_file = root / "data" / "raw" / "synthetic.csv"
            safe_file.parent.mkdir(parents=True)
            safe_file.write_text("a,b\n1,2\n", encoding="utf-8")

            secret_dir = root / "data" / "processed" / "checkpoints"
            secret_dir.mkdir(parents=True)
            (secret_dir / "synthetic_unblinding_key.csv").write_text("k,v\n", encoding="utf-8")

            policy = default_protection_policy()
            discovered = [p.resolve() for p in policy.iter_allowed_files(root / "data", root=root)]
            self.assertEqual(discovered, [safe_file.resolve()])


if __name__ == "__main__":
    unittest.main()
