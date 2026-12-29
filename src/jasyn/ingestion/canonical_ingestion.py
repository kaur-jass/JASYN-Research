"""Streaming canonical post ingestion with deduplication, rejection logging, and mapping."""

from __future__ import annotations

import csv
import json
import time
from collections import Counter
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from jasyn.core.paths import ProjectPaths
from jasyn.ingestion.canonical_post import (
    CANONICAL_POST_SCHEMA_VERSION,
    CanonicalPost,
    canonicalize_post_record,
)


@dataclass
class IngestionStats:
    """Summary metrics produced by a canonical post ingestion run."""

    schema_version: str = CANONICAL_POST_SCHEMA_VERSION
    records_seen: int = 0
    records_emitted: int = 0
    records_rejected: int = 0
    duplicate_exact_skipped: int = 0
    duplicate_cross_source_skipped: int = 0
    author_top_level: int = 0
    author_nested_fallback: int = 0
    author_unresolved: int = 0
    spam_true: int = 0
    spam_false: int = 0
    spam_absent_or_null: int = 0
    spam_invalid: int = 0
    timestamp_valid: int = 0
    timestamp_invalid_or_missing: int = 0
    elapsed_seconds: float = 0.0
    variant_counts: Counter[str] = field(default_factory=Counter)
    rejection_reasons: Counter[str] = field(default_factory=Counter)

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema_version": self.schema_version,
            "records_seen": self.records_seen,
            "records_emitted": self.records_emitted,
            "records_rejected": self.records_rejected,
            "duplicate_exact_skipped": self.duplicate_exact_skipped,
            "duplicate_cross_source_skipped": self.duplicate_cross_source_skipped,
            "author_resolution": {
                "top_level_author_id": self.author_top_level,
                "nested_author_id_fallback": self.author_nested_fallback,
                "unresolved": self.author_unresolved,
            },
            "spam_state_counts": {
                "true": self.spam_true,
                "false": self.spam_false,
                "absent_or_null": self.spam_absent_or_null,
                "invalid": self.spam_invalid,
            },
            "timestamp_counts": {
                "valid": self.timestamp_valid,
                "invalid_or_missing": self.timestamp_invalid_or_missing,
            },
            "elapsed_seconds": self.elapsed_seconds,
            "variant_counts": dict(self.variant_counts.most_common()),
            "rejection_reasons": dict(self.rejection_reasons.most_common()),
        }


def run_canonical_post_ingestion(
    records: Iterable[tuple[str, str, Any]],
    *,
    output_jsonl: Path | str,
    mapping_csv: Path | str,
    rejected_csv: Path | str,
    provenance_ref: str,
    paths: ProjectPaths | None = None,
    max_records: int | None = None,
) -> IngestionStats:
    """Stream ``(source_dataset, source_archive, raw_dict)`` items into canonical outputs.

    Deduplicates strictly by ``canonical_post_id`` (NEVER merges distinct posts
    that share identical text). Preserves full source-to-canonical mapping and
    rejections without mutating any source input.
    """
    out_j = Path(output_jsonl).expanduser().resolve()
    out_m = Path(mapping_csv).expanduser().resolve()
    out_r = Path(rejected_csv).expanduser().resolve()
    if paths is not None:
        paths.assert_writable(out_j)
        paths.assert_writable(out_m)
        paths.assert_writable(out_r)

    for target in (out_j, out_m, out_r):
        target.parent.mkdir(parents=True, exist_ok=True)

    stats = IngestionStats()
    seen_origin: dict[str, str] = {}
    t0 = time.monotonic()

    with (
        out_j.open("w", encoding="utf-8") as fj,
        out_m.open("w", encoding="utf-8", newline="") as fm,
        out_r.open("w", encoding="utf-8", newline="") as fr,
    ):
        map_writer = csv.writer(fm)
        map_writer.writerow(
            [
                "source_dataset",
                "source_archive",
                "source_record_id",
                "canonical_post_id",
                "schema_variant",
                "status",
                "author_resolution_method",
            ]
        )
        rej_writer = csv.writer(fr)
        rej_writer.writerow(["source_dataset", "source_archive", "raw_id", "reason"])

        for source_dataset, source_archive, raw in records:
            if max_records is not None and stats.records_seen >= max_records:
                break
            stats.records_seen += 1
            if not isinstance(raw, Mapping):
                stats.records_rejected += 1
                stats.rejection_reasons["non_object_record"] += 1
                rej_writer.writerow([source_dataset, source_archive, "", "non_object_record"])
                continue

            post, reason = canonicalize_post_record(
                raw,
                source_dataset=source_dataset,
                source_archive=source_archive,
                provenance_ref=provenance_ref,
            )
            if post is None:
                err_key = reason or "unknown_rejection"
                stats.records_rejected += 1
                stats.rejection_reasons[err_key] += 1
                rej_writer.writerow([source_dataset, source_archive, raw.get("id", ""), err_key])
                continue

            stats.variant_counts[post.source_schema_variant] += 1
            prev_dataset = seen_origin.get(post.canonical_post_id)
            if prev_dataset is not None:
                if prev_dataset == source_dataset:
                    stats.duplicate_exact_skipped += 1
                    dup_status = "duplicate_same_source"
                else:
                    stats.duplicate_cross_source_skipped += 1
                    dup_status = "duplicate_cross_source"
                map_writer.writerow(
                    [
                        source_dataset,
                        source_archive,
                        post.source_record_id,
                        post.canonical_post_id,
                        post.source_schema_variant,
                        dup_status,
                        post.author_resolution_method,
                    ]
                )
                continue

            seen_origin[post.canonical_post_id] = source_dataset
            stats.records_emitted += 1
            if post.author_resolution_method == "top_level_author_id":
                stats.author_top_level += 1
            elif post.author_resolution_method == "nested_author_id":
                stats.author_nested_fallback += 1
            else:
                stats.author_unresolved += 1

            spam_state = post.field_states["is_spam"]
            if post.is_spam is True:
                stats.spam_true += 1
            elif post.is_spam is False:
                stats.spam_false += 1
            elif spam_state == "invalid":
                stats.spam_invalid += 1
            else:
                stats.spam_absent_or_null += 1

            if post.created_at_utc is not None:
                stats.timestamp_valid += 1
            else:
                stats.timestamp_invalid_or_missing += 1

            fj.write(json.dumps(post.to_dict(), ensure_ascii=False) + "\n")
            map_writer.writerow(
                [
                    source_dataset,
                    source_archive,
                    post.source_record_id,
                    post.canonical_post_id,
                    post.source_schema_variant,
                    "emitted",
                    post.author_resolution_method,
                ]
            )

    stats.elapsed_seconds = round(time.monotonic() - t0, 3)
    return stats
