"""Streaming audit engine for compressed and uncompressed JSONL archives."""

from __future__ import annotations

import re
import time
from collections.abc import Sequence
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

from jasyn.core.data_protection import ProtectionPolicy, default_protection_policy
from jasyn.core.exceptions import DependencyUnavailableError
from jasyn.data_quality.duplicate_detection import DuplicateTracker
from jasyn.data_quality.schema_drift import SchemaAccumulator
from jasyn.data_quality.temporal_coverage import TemporalAccumulator
from jasyn.storage.file_readers import stream_compressed_jsonl, stream_jsonl

_MONTH_IN_NAME_RE = re.compile(r"(\d{4}-\d{2})")


@dataclass
class ArchiveAuditResult:
    """Complete audit outcome for one JSONL or compressed JSONL archive file."""

    relative_path: str
    file_name: str
    size_bytes: int
    expected_month: str | None
    status: str  # "completed", "partial", "empty", "not_inspected", "failed"
    reached_eof: bool
    records_parsed: int = 0
    malformed_json_lines: int = 0
    missing_id_records: int = 0
    duplicate_id_records: int = 0
    unique_ids_tracked: int = 0
    id_tracking_status: str = "not_inspected"
    missing_author_id: int = 0
    missing_post_id: int = 0
    missing_parent_id: int = 0
    missing_text_records: int = 0
    out_of_expected_month_records: int = 0
    earliest_utc: str | None = None
    latest_utc: str | None = None
    invalid_timestamps: int = 0
    missing_timestamps: int = 0
    future_dated_timestamps: int = 0
    out_of_order_transitions: int = 0
    monthly_counts: dict[str, int] = field(default_factory=dict)
    dominant_keys: list[str] = field(default_factory=list)
    schema_variant_count: int = 0
    field_types: dict[str, list[str]] = field(default_factory=dict)
    field_null_or_empty_counts: dict[str, int] = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)
    elapsed_seconds: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _extract_expected_month(filename: str) -> str | None:
    match = _MONTH_IN_NAME_RE.search(filename)
    return match.group(1) if match else None


def _pick_first_present(record: dict[str, Any], candidates: Sequence[str]) -> tuple[str | None, Any]:
    for key in candidates:
        if key in record:
            return key, record[key]
    return None, None


def audit_jsonl_archive(
    path: Path | str,
    *,
    project_root: Path | None = None,
    policy: ProtectionPolicy | None = None,
    id_fields: Sequence[str] = ("id", "comment_id", "post_id"),
    timestamp_fields: Sequence[str] = ("created_at", "timestamp_utc", "created_at_utc"),
    text_fields: Sequence[str] = ("content", "body", "text", "title"),
    author_fields: Sequence[str] = ("author_id", "source_id"),
    collection_cutoff_utc: datetime | None = None,
    track_duplicates: bool = True,
    max_unique_ids: int | None = 5_000_000,
    use_digest_for_ids: bool = True,
    max_records: int | None = None,
) -> ArchiveAuditResult:
    """Stream and audit one JSONL or compressed JSONL archive without full extraction."""
    active_policy = policy if policy is not None else default_protection_policy()
    resolved = active_policy.assert_allowed(path, root=project_root)

    if project_root is not None:
        try:
            rel_path = resolved.relative_to(project_root.resolve()).as_posix()
        except ValueError:
            rel_path = resolved.as_posix()
    else:
        rel_path = resolved.as_posix()

    size_bytes = resolved.stat().st_size if resolved.exists() else 0
    expected_month = _extract_expected_month(resolved.name)

    result = ArchiveAuditResult(
        relative_path=rel_path,
        file_name=resolved.name,
        size_bytes=size_bytes,
        expected_month=expected_month,
        status="not_inspected",
        reached_eof=False,
    )

    if not resolved.exists():
        result.status = "failed"
        result.errors.append(f"Archive does not exist: {resolved}")
        return result

    schema_acc = SchemaAccumulator()
    temporal_acc = TemporalAccumulator(collection_cutoff_utc=collection_cutoff_utc)
    dup_tracker = (
        DuplicateTracker(max_unique=max_unique_ids, use_digest=use_digest_for_ids)
        if track_duplicates
        else None
    )

    def _on_malformed(_line_no: int, _snippet: str, _exc: Exception) -> None:
        result.malformed_json_lines += 1

    suffix = resolved.suffix.lower()
    stream_fn = stream_jsonl if suffix == ".jsonl" else stream_compressed_jsonl

    start = time.monotonic()
    try:
        iterator = stream_fn(
            resolved,
            skip_malformed=True,
            on_malformed=_on_malformed,
            policy=active_policy,
            project_root=project_root,
        )
        truncated_by_limit = False
        for record in iterator:
            result.records_parsed += 1
            schema_acc.observe(record)

            _, rec_id = _pick_first_present(record, id_fields)
            if dup_tracker is not None:
                dup_tracker.observe(rec_id)
            elif rec_id is None or (isinstance(rec_id, str) and not rec_id.strip()):
                result.missing_id_records += 1

            author_key, author_val = _pick_first_present(record, author_fields)
            if author_key is None or author_val is None or str(author_val).strip() == "":
                result.missing_author_id += 1

            if "post_id" in record and (record["post_id"] is None or str(record["post_id"]).strip() == ""):
                result.missing_post_id += 1
            if "parent_id" in record and (record["parent_id"] is None or str(record["parent_id"]).strip() == ""):
                result.missing_parent_id += 1

            has_text = any(
                isinstance(record.get(tf), str) and record[tf].strip() for tf in text_fields
            )
            if not has_text:
                result.missing_text_records += 1

            _, ts_val = _pick_first_present(record, timestamp_fields)
            month = temporal_acc.observe(ts_val)
            if expected_month and month and month != expected_month:
                result.out_of_expected_month_records += 1

            if max_records is not None and result.records_parsed >= max_records:
                truncated_by_limit = True
                break

        result.reached_eof = not truncated_by_limit
        if truncated_by_limit:
            result.status = "partial"
        elif result.records_parsed == 0 and result.malformed_json_lines == 0:
            result.status = "empty"
        else:
            result.status = "completed"
    except DependencyUnavailableError as exc:
        result.status = "not_inspected"
        result.errors.append(str(exc))
    except Exception as exc:
        result.status = "partial" if result.records_parsed > 0 else "failed"
        result.errors.append(f"{type(exc).__name__}: {exc}")
    finally:
        result.elapsed_seconds = round(time.monotonic() - start, 3)

    schema_sum = schema_acc.summary()
    temp_sum = temporal_acc.summary()
    result.dominant_keys = schema_sum["dominant_keys"]
    result.schema_variant_count = schema_sum["unique_key_sets_tracked"]
    result.field_types = schema_sum["field_types"]
    result.field_null_or_empty_counts = schema_sum["field_null_or_empty_counts"]

    result.earliest_utc = temp_sum["earliest_utc"]
    result.latest_utc = temp_sum["latest_utc"]
    result.invalid_timestamps = temp_sum["invalid_timestamps"]
    result.missing_timestamps = temp_sum["missing_timestamps"]
    result.future_dated_timestamps = temp_sum["future_dated_timestamps"]
    result.out_of_order_transitions = temp_sum["out_of_order_transitions"]
    result.monthly_counts = temp_sum["monthly_counts"]

    if dup_tracker is not None:
        dup_sum = dup_tracker.summary()
        result.missing_id_records = dup_sum["missing_id_records"]
        result.duplicate_id_records = dup_sum["duplicate_records_detected"]
        result.unique_ids_tracked = dup_sum["unique_identifiers_tracked"]
        result.id_tracking_status = dup_sum["metric_status"]

    return result
