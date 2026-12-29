"""Comprehensive tests for canonical post ingestion across all 17 audited variants."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from jasyn.ingestion.canonical_ingestion import run_canonical_post_ingestion
from jasyn.ingestion.canonical_post import (
    CANONICAL_POST_SCHEMA_VERSION,
    canonicalize_post_record,
    compute_schema_variant_id,
)

# Exact 17 audited key-sets from outputs/data_audit/raw_posts_deep_audit.json
AUDITED_17_VARIANTS: list[list[str]] = [
    ["author", "author_id", "comment_count", "content", "created_at", "downvotes", "hot_score", "id", "is_deleted", "is_locked", "is_pinned", "is_spam", "labels", "score", "submolt", "title", "type", "updated_at", "upvotes", "verification_status"],
    ["author", "comment_count", "comments_source", "content", "created_at", "downvotes", "id", "submolt", "title", "upvotes", "url"],
    ["ai_reviewed_at", "author", "comment_count", "comments_source", "content", "created_at", "downvotes", "id", "submolt", "title", "upvotes", "url"],
    ["author", "author_id", "comment_count", "comments_source", "content", "created_at", "downvotes", "hot_score", "id", "is_deleted", "is_locked", "is_pinned", "is_spam", "score", "submolt", "title", "type", "updated_at", "upvotes", "verification_status"],
    ["author", "author_id", "comment_count", "content", "created_at", "downvotes", "hot_score", "id", "is_deleted", "is_locked", "is_pinned", "is_spam", "labels", "score", "submolt", "title", "type", "updated_at", "upvotes", "url", "verification_status"],
    ["author", "author_id", "comment_count", "content", "created_at", "downvotes", "hot_score", "id", "is_deleted", "is_locked", "is_pinned", "is_spam", "score", "submolt", "title", "type", "updated_at", "upvotes", "verification_status"],
    ["author", "author_id", "comment_count", "comments_source", "content", "created_at", "downvotes", "hot_score", "id", "is_deleted", "is_locked", "is_pinned", "score", "submolt", "title", "type", "updated_at", "upvotes"],
    ["author", "author_id", "comment_count", "comments_source", "content", "created_at", "downvotes", "hot_score", "id", "is_deleted", "is_locked", "is_pinned", "is_spam", "score", "submolt", "title", "type", "updated_at", "upvotes", "url", "verification_status"],
    ["author", "author_id", "comment_count", "created_at", "downvotes", "hot_score", "id", "is_deleted", "is_locked", "is_pinned", "is_spam", "labels", "score", "submolt", "title", "type", "updated_at", "upvotes", "verification_status"],
    ["author", "author_id", "comment_count", "comments_source", "created_at", "downvotes", "hot_score", "id", "is_deleted", "is_locked", "is_pinned", "is_spam", "score", "submolt", "title", "type", "updated_at", "upvotes", "verification_status"],
    ["author", "author_id", "comment_count", "comments_source", "created_at", "downvotes", "hot_score", "id", "is_deleted", "is_locked", "is_pinned", "is_spam", "score", "submolt", "title", "type", "updated_at", "upvotes", "url", "verification_status"],
    ["author", "author_id", "comment_count", "created_at", "downvotes", "hot_score", "id", "is_deleted", "is_locked", "is_pinned", "is_spam", "labels", "score", "submolt", "title", "type", "updated_at", "upvotes", "url", "verification_status"],
    ["author", "author_id", "comment_count", "content", "created_at", "downvotes", "hot_score", "id", "is_deleted", "is_locked", "is_pinned", "is_spam", "score", "submolt", "title", "type", "updated_at", "upvotes", "url", "verification_status"],
    ["author", "author_id", "comment_count", "comments_source", "content", "created_at", "downvotes", "hot_score", "id", "is_deleted", "is_locked", "is_pinned", "score", "submolt", "title", "type", "updated_at", "upvotes", "url"],
    ["author", "author_id", "comment_count", "created_at", "downvotes", "hot_score", "id", "is_deleted", "is_locked", "is_pinned", "is_spam", "score", "submolt", "title", "type", "updated_at", "upvotes", "verification_status"],
    ["author", "author_id", "comment_count", "comments_source", "created_at", "downvotes", "hot_score", "id", "is_deleted", "is_locked", "is_pinned", "score", "submolt", "title", "type", "updated_at", "upvotes", "url"],
    ["author", "author_id", "comment_count", "comments_source", "created_at", "downvotes", "hot_score", "id", "is_deleted", "is_locked", "is_pinned", "score", "submolt", "title", "type", "updated_at", "upvotes"],
]

UID_1 = "11111111-1111-1111-1111-111111111111"
UID_2 = "22222222-2222-2222-2222-222222222222"
UID_A = "aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa"
UID_S = "bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb"


def _synth_for_keys(keys: list[str], post_id: str) -> dict[str, object]:
    defaults: dict[str, object] = {
        "id": post_id,
        "author_id": UID_A,
        "author": {"id": UID_A, "name": "agent_a"},
        "submolt": {"id": UID_S, "name": "general"},
        "created_at": "2026-02-05T12:00:00+02:00",
        "updated_at": "2026-02-05T12:05:00Z",
        "ai_reviewed_at": "2026-02-06T00:00:00Z",
        "title": "Synthetic post",
        "content": "Hello world",
        "type": "text",
        "labels": {"cat": "ok"},
        "score": 5,
        "upvotes": 6,
        "downvotes": 1,
        "comment_count": 2,
        "hot_score": 10,
        "is_deleted": False,
        "is_locked": False,
        "is_pinned": False,
        "is_spam": False,
        "verification_status": "verified",
        "url": "https://example.com",
        "comments_source": "api",
    }
    return {k: defaults[k] for k in keys}


class TestCanonicalIngestion(unittest.TestCase):
    def test_all_17_audited_variants_canonicalize(self) -> None:
        self.assertEqual(len(AUDITED_17_VARIANTS), 17)
        for idx, keys in enumerate(AUDITED_17_VARIANTS, start=1):
            pid = f"{idx:08d}-1111-1111-1111-111111111111"
            raw = _synth_for_keys(keys, pid)
            post, err = canonicalize_post_record(
                raw, source_dataset="raw", source_archive="posts.json", provenance_ref="test"
            )
            self.assertIsNone(err)
            assert post is not None
            self.assertEqual(post.schema_version, CANONICAL_POST_SCHEMA_VERSION)
            self.assertEqual(post.source_schema_variant, compute_schema_variant_id(raw))
            self.assertEqual(post.created_at_utc, "2026-02-05T10:00:00+00:00")
            if "author_id" in keys:
                self.assertEqual(post.author_resolution_method, "top_level_author_id")
            else:
                self.assertEqual(post.author_resolution_method, "nested_author_id")
                self.assertEqual(post.resolved_author_id, UID_A)
            if "is_spam" not in keys:
                self.assertIsNone(post.is_spam)
                self.assertEqual(post.field_states["is_spam"], "absent")

    def test_null_false_invalid_and_unresolved_states_preserved(self) -> None:
        rec = {
            "id": UID_1,
            "author_id": "bad-uuid",
            "author": {"name": "no_id_here"},
            "created_at": "not-a-timestamp",
            "is_spam": None,
            "is_deleted": False,
            "is_locked": "invalid_bool",
            "content": None,
        }
        post, err = canonicalize_post_record(
            rec, source_dataset="raw", source_archive="test", provenance_ref="t"
        )
        self.assertIsNone(err)
        assert post is not None
        self.assertEqual(post.author_resolution_method, "unresolved")
        self.assertIsNone(post.resolved_author_id)
        self.assertEqual(post.created_at_state, "invalid")
        self.assertEqual(post.field_states["is_spam"], "null")
        self.assertIsNone(post.is_spam)
        self.assertEqual(post.field_states["is_deleted"], "present")
        self.assertFalse(post.is_deleted)
        self.assertEqual(post.field_states["is_locked"], "invalid")
        self.assertEqual(post.field_states["content"], "null")

    def test_deduplication_preserves_distinct_ids_with_same_text(self) -> None:
        r_a = _synth_for_keys(AUDITED_17_VARIANTS[0], UID_1)
        r_dup_same = _synth_for_keys(AUDITED_17_VARIANTS[0], UID_1)
        r_dup_cross = _synth_for_keys(AUDITED_17_VARIANTS[1], UID_1)
        r_same_text_new_id = _synth_for_keys(AUDITED_17_VARIANTS[0], UID_2)
        r_bad = {"id": "not-a-uuid", "content": "bad"}
        items = [
            ("history", "posts-2026-02.jsonl.zst", r_a),
            ("history", "posts-2026-02.jsonl.zst", r_dup_same),
            ("raw", "posts.json", r_dup_cross),
            ("raw", "posts.json", r_same_text_new_id),
            ("raw", "posts.json", r_bad),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            s1 = run_canonical_post_ingestion(
                items,
                output_jsonl=t / "c1.jsonl",
                mapping_csv=t / "m1.csv",
                rejected_csv=t / "r1.csv",
                provenance_ref="run1",
            )
            s2 = run_canonical_post_ingestion(
                items,
                output_jsonl=t / "c2.jsonl",
                mapping_csv=t / "m2.csv",
                rejected_csv=t / "r2.csv",
                provenance_ref="run1",
            )
            self.assertEqual(s1.records_emitted, 2)  # UID_1 and UID_2 both kept!
            self.assertEqual(s1.duplicate_exact_skipped, 1)
            self.assertEqual(s1.duplicate_cross_source_skipped, 1)
            self.assertEqual(s1.records_rejected, 1)
            self.assertEqual(
                (t / "c1.jsonl").read_text(encoding="utf-8"),
                (t / "c2.jsonl").read_text(encoding="utf-8"),
            )
            emitted = [json.loads(line) for line in (t / "c1.jsonl").read_text().splitlines()]
            self.assertEqual([e["canonical_post_id"] for e in emitted], [UID_1, UID_2])


if __name__ == "__main__":
    unittest.main()
