"""Safe streaming completeness profiling for CSV, JSON arrays/objects, and SQLite."""

from __future__ import annotations

import csv
import json
import sys
import time
from collections import Counter
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from jasyn.core.data_protection import ProtectionPolicy, default_protection_policy
from jasyn.data_quality.audit_metrics import stream_json_array
from jasyn.data_quality.schema_drift import observe_value_type
from jasyn.storage.sqlite import inspect_sqlite_schema, open_sqlite_readonly


def _ensure_large_csv_field_limit() -> None:
    limit = sys.maxsize
    while limit > 131_072:
        try:
            csv.field_size_limit(limit)
            return
        except OverflowError:
            limit //= 10


@dataclass
class DatasetProfile:
    """Completeness and structural profile for one accessible dataset file."""

    relative_path: str
    file_name: str
    file_format: str
    size_bytes: int
    status: str  # "completed", "partial", "failed", "not_inspected"
    count_status: str  # "exact", "estimated", "unavailable", "not_inspected"
    record_count: int | None = None
    column_count: int | None = None
    field_names: list[str] = field(default_factory=list)
    null_or_empty_counts: dict[str, int] = field(default_factory=dict)
    observed_types: dict[str, list[str]] = field(default_factory=dict)
    malformed_records: int = 0
    inconsistent_row_lengths: int = 0
    table_counts: dict[str, int] = field(default_factory=dict)
    reached_eof: bool = False
    elapsed_seconds: float = 0.0
    errors: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def profile_csv_file(
    path: Path | str,
    *,
    project_root: Path | None = None,
    policy: ProtectionPolicy | None = None,
    encoding: str = "utf-8-sig",
) -> DatasetProfile:
    """Stream a CSV file to collect exact row counts, missingness, and row-width issues."""
    _ensure_large_csv_field_limit()
    active_policy = policy if policy is not None else default_protection_policy()
    resolved = active_policy.assert_allowed(path, root=project_root)
    rel = (
        resolved.relative_to(project_root.resolve()).as_posix()
        if project_root is not None
        else resolved.as_posix()
    )
    prof = DatasetProfile(
        relative_path=rel,
        file_name=resolved.name,
        file_format="csv",
        size_bytes=resolved.stat().st_size,
        status="failed",
        count_status="unavailable",
    )

    null_counts: Counter[str] = Counter()
    start = time.monotonic()
    try:
        with resolved.open("r", encoding=encoding, newline="") as fh:
            reader = csv.reader(fh)
            header = next(reader, None)
            if header is None:
                prof.record_count = 0
                prof.column_count = 0
                prof.reached_eof = True
                prof.status = "completed"
                prof.count_status = "exact"
                prof.notes.append("Empty CSV file.")
                return prof

            prof.field_names = header
            prof.column_count = len(header)
            expected_len = len(header)
            row_count = 0
            for row in reader:
                row_count += 1
                if len(row) != expected_len:
                    prof.inconsistent_row_lengths += 1
                for idx, col in enumerate(header):
                    val = row[idx] if idx < len(row) else ""
                    if val == "" or val.strip() == "":
                        null_counts[col] += 1

            prof.record_count = row_count
            prof.null_or_empty_counts = {col: null_counts[col] for col in header if null_counts[col] > 0}
            prof.reached_eof = True
            prof.status = "completed"
            prof.count_status = "exact"
    except UnicodeDecodeError as exc:
        prof.errors.append(f"UnicodeDecodeError: {exc}")
    except Exception as exc:
        prof.errors.append(f"{type(exc).__name__}: {exc}")
    finally:
        prof.elapsed_seconds = round(time.monotonic() - start, 3)
    return prof


def profile_json_file(
    path: Path | str,
    *,
    project_root: Path | None = None,
    policy: ProtectionPolicy | None = None,
    encoding: str = "utf-8-sig",
) -> DatasetProfile:
    """Profile a JSON file, streaming arrays so large files never fill RAM."""
    active_policy = policy if policy is not None else default_protection_policy()
    resolved = active_policy.assert_allowed(path, root=project_root)
    rel = (
        resolved.relative_to(project_root.resolve()).as_posix()
        if project_root is not None
        else resolved.as_posix()
    )
    prof = DatasetProfile(
        relative_path=rel,
        file_name=resolved.name,
        file_format="json",
        size_bytes=resolved.stat().st_size,
        status="failed",
        count_status="unavailable",
    )

    start = time.monotonic()
    try:
        # Peek first non-whitespace byte.
        with resolved.open("r", encoding=encoding) as fh:
            prefix = fh.read(256).lstrip()

        if not prefix:
            prof.record_count = 0
            prof.status = "completed"
            prof.count_status = "exact"
            prof.reached_eof = True
            prof.notes.append("Empty JSON file.")
            return prof

        if prefix.startswith("["):
            count = 0
            null_counts: Counter[str] = Counter()
            types_map: dict[str, set[str]] = {}
            fields_seen: list[str] = []
            seen_set: set[str] = set()
            for item in stream_json_array(
                resolved, policy=active_policy, project_root=project_root, encoding=encoding
            ):
                count += 1
                if isinstance(item, dict):
                    for k, v in item.items():
                        ks = str(k)
                        if ks not in seen_set:
                            seen_set.add(ks)
                            fields_seen.append(ks)
                        types_map.setdefault(ks, set()).add(observe_value_type(v))
                        if v is None or (isinstance(v, str) and v == ""):
                            null_counts[ks] += 1
                else:
                    types_map.setdefault("<item>", set()).add(observe_value_type(item))

            prof.record_count = count
            prof.field_names = fields_seen
            prof.column_count = len(fields_seen) if fields_seen else None
            prof.observed_types = {k: sorted(v) for k, v in sorted(types_map.items())}
            prof.null_or_empty_counts = dict(sorted(null_counts.items()))
            prof.reached_eof = True
            prof.status = "completed"
            prof.count_status = "exact"
        else:
            data = json.loads(resolved.read_text(encoding=encoding))
            if isinstance(data, dict):
                prof.record_count = 1
                prof.field_names = list(data.keys())
                prof.column_count = len(data)
                prof.observed_types = {str(k): [observe_value_type(v)] for k, v in data.items()}
                prof.null_or_empty_counts = {
                    str(k): 1 for k, v in data.items() if v is None or v == ""
                }
            else:
                prof.record_count = 1
            prof.reached_eof = True
            prof.status = "completed"
            prof.count_status = "exact"
    except Exception as exc:
        prof.errors.append(f"{type(exc).__name__}: {exc}")
    finally:
        prof.elapsed_seconds = round(time.monotonic() - start, 3)
    return prof


def profile_sqlite_file(
    path: Path | str,
    *,
    project_root: Path | None = None,
    policy: ProtectionPolicy | None = None,
    count_rows: bool = True,
) -> DatasetProfile:
    """Inspect SQLite schema and (optionally) exact table row counts read-only."""
    active_policy = policy if policy is not None else default_protection_policy()
    resolved = active_policy.assert_allowed(path, root=project_root)
    rel = (
        resolved.relative_to(project_root.resolve()).as_posix()
        if project_root is not None
        else resolved.as_posix()
    )
    prof = DatasetProfile(
        relative_path=rel,
        file_name=resolved.name,
        file_format="sqlite",
        size_bytes=resolved.stat().st_size,
        status="failed",
        count_status="unavailable",
    )

    start = time.monotonic()
    try:
        schema = inspect_sqlite_schema(resolved, policy=active_policy, project_root=project_root)
        prof.field_names = [t.name for t in schema.tables]
        prof.column_count = sum(len(t.columns) for t in schema.tables)
        if count_rows:
            total = 0
            with open_sqlite_readonly(resolved, policy=active_policy, project_root=project_root) as conn:
                for table in schema.tables:
                    escaped = table.name.replace('"', '""')
                    row = conn.execute(f'SELECT COUNT(*) FROM "{escaped}";').fetchone()
                    cnt = int(row[0]) if row else 0
                    prof.table_counts[table.name] = cnt
                    total += cnt
            prof.record_count = total
            prof.count_status = "exact"
        prof.reached_eof = True
        prof.status = "completed"
    except Exception as exc:
        prof.errors.append(f"{type(exc).__name__}: {exc}")
    finally:
        prof.elapsed_seconds = round(time.monotonic() - start, 3)
    return prof


def detect_csv_numeric_inconsistencies(
    path: Path | str,
    numeric_columns: list[str],
    *,
    policy: ProtectionPolicy | None = None,
    project_root: Path | None = None,
) -> dict[str, dict[str, int]]:
    """Scan CSV numeric columns for non-numeric or negative values."""
    _ensure_large_csv_field_limit()
    active_policy = policy if policy is not None else default_protection_policy()
    resolved = active_policy.assert_allowed(path, root=project_root)
    stats: dict[str, dict[str, int]] = {
        col: {"valid": 0, "empty": 0, "non_numeric": 0, "negative": 0} for col in numeric_columns
    }
    with resolved.open("r", encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            for col in numeric_columns:
                raw = (row.get(col) or "").strip()
                if not raw:
                    stats[col]["empty"] += 1
                    continue
                try:
                    val = float(raw)
                except ValueError:
                    stats[col]["non_numeric"] += 1
                    continue
                stats[col]["valid"] += 1
                if val < 0:
                    stats[col]["negative"] += 1
    return stats
