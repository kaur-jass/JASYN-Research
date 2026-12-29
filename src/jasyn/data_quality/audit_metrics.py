"""Shared audit primitives, timestamp parsing, streaming JSON arrays, and checkpoints."""

from __future__ import annotations

import json
import re
from collections.abc import Iterator
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Literal

from jasyn.core.data_protection import ProtectionPolicy, default_protection_policy
from jasyn.core.exceptions import DataFormatError, ReadOnlyViolationError
from jasyn.core.paths import ProjectPaths

MetricStatus = Literal["exact", "estimated", "sampled", "unavailable", "not_inspected"]

_ISO_TS_RE = re.compile(
    r"^(\d{4})-(\d{2})-(\d{2})(?:[T ](\d{2}):(\d{2}):(\d{2})(?:\.(\d+))?(Z|[+-]\d{2}:\d{2})?)?$"
)


@dataclass(frozen=True)
class AuditMetric:
    """Explicitly qualified measurement indicating exactness and provenance."""

    name: str
    value: Any
    status: MetricStatus
    method: str
    note: str | None = None


@dataclass
class AuditRunRecord:
    """Metadata-only checkpoint record for one audited dataset file."""

    relative_path: str
    status: str  # "completed", "partial", "failed", "not_inspected", "skipped_protected"
    records_processed: int = 0
    malformed_records: int = 0
    errors: list[str] = field(default_factory=list)
    elapsed_seconds: float = 0.0
    reached_eof: bool = False
    recorded_at_utc: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class AuditCheckpointLog:
    """Resumable, metadata-only JSONL checkpoint log kept strictly outside ``data/``."""

    def __init__(self, checkpoint_path: Path | str, *, paths: ProjectPaths | None = None) -> None:
        self._path = Path(checkpoint_path).expanduser().resolve()
        self._paths = paths
        if self._paths is not None and self._paths.is_read_only_path(self._path):
            raise ReadOnlyViolationError(
                f"Audit checkpoint cannot live inside read-only data directory: {self._path}"
            )
        self._completed: dict[str, AuditRunRecord] = {}
        self._load_existing()

    @property
    def path(self) -> Path:
        return self._path

    def _load_existing(self) -> None:
        if not self._path.exists():
            return
        with self._path.open("r", encoding="utf-8") as fh:
            for line in fh:
                stripped = line.strip()
                if not stripped:
                    continue
                try:
                    data = json.loads(stripped)
                except json.JSONDecodeError:
                    continue
                rel = data.get("relative_path")
                if not rel:
                    continue
                rec = AuditRunRecord(
                    relative_path=str(rel),
                    status=str(data.get("status", "unknown")),
                    records_processed=int(data.get("records_processed", 0)),
                    malformed_records=int(data.get("malformed_records", 0)),
                    errors=[str(e) for e in data.get("errors", [])],
                    elapsed_seconds=float(data.get("elapsed_seconds", 0.0)),
                    reached_eof=bool(data.get("reached_eof", False)),
                    recorded_at_utc=str(data.get("recorded_at_utc", "")),
                )
                self._completed[rec.relative_path] = rec

    def is_completed(self, relative_path: str) -> bool:
        rec = self._completed.get(relative_path)
        return rec is not None and rec.status == "completed" and rec.reached_eof

    def get(self, relative_path: str) -> AuditRunRecord | None:
        return self._completed.get(relative_path)

    def record(self, entry: AuditRunRecord) -> None:
        if self._paths is not None:
            self._paths.assert_writable(self._path)
        self._path.parent.mkdir(parents=True, exist_ok=True)
        with self._path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry.to_dict(), ensure_ascii=False, sort_keys=True) + "\n")
        self._completed[entry.relative_path] = entry

    def all_records(self) -> list[AuditRunRecord]:
        return list(self._completed.values())


def parse_iso_timestamp(value: Any) -> datetime | None:
    """Parse common ISO-8601 timestamp strings into timezone-aware UTC ``datetime``.

    Returns ``None`` for empty, non-string, or invalid values without raising.
    """
    if not isinstance(value, str):
        return None
    raw = value.strip()
    if not raw:
        return None
    normalized = raw[:-1] + "+00:00" if raw.endswith("Z") else raw
    try:
        dt = datetime.fromisoformat(normalized)
    except ValueError:
        match = _ISO_TS_RE.match(raw)
        if not match:
            return None
        year, month, day = int(match.group(1)), int(match.group(2)), int(match.group(3))
        hour = int(match.group(4) or 0)
        minute = int(match.group(5) or 0)
        second = int(match.group(6) or 0)
        frac = (match.group(7) or "0")[:6].ljust(6, "0")
        tz_str = match.group(8)
        try:
            dt = datetime(year, month, day, hour, minute, second, int(frac))
        except ValueError:
            return None
        if tz_str is None or tz_str == "Z":
            return dt.replace(tzinfo=timezone.utc)
        sign = 1 if tz_str[0] == "+" else -1
        tz_h, tz_m = int(tz_str[1:3]), int(tz_str[4:6])
        from datetime import timedelta

        return dt.replace(tzinfo=timezone(timedelta(hours=sign * tz_h, minutes=sign * tz_m))).astimezone(
            timezone.utc
        )

    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def extract_year_month(dt: datetime) -> str:
    """Format a datetime as ``YYYY-MM`` in UTC."""
    return dt.astimezone(timezone.utc).strftime("%Y-%m")


def stream_json_array(
    path: Path | str,
    *,
    chunk_size: int = 1024 * 1024,
    encoding: str = "utf-8-sig",
    policy: ProtectionPolicy | None = None,
    project_root: Path | None = None,
) -> Iterator[Any]:
    """Stream items from a top-level JSON array with bounded memory usage.

    Uses ``json.JSONDecoder.raw_decode`` incrementally over read chunks so
    multi-gigabyte JSON arrays (such as ``data/raw/posts.json``) are never
    loaded wholly into RAM.
    """
    active_policy = policy if policy is not None else default_protection_policy()
    resolved = active_policy.assert_allowed(path, root=project_root)
    if not resolved.exists():
        raise FileNotFoundError(f"JSON file not found: {resolved}")

    decoder = json.JSONDecoder()
    buffer = ""
    pos = 0
    started = False
    eof = False

    with resolved.open("r", encoding=encoding) as fh:
        while True:
            # Skip whitespace and structural delimiters.
            while True:
                buf_len = len(buffer)
                while pos < buf_len and buffer[pos] in " \t\r\n":
                    pos += 1
                if pos < buf_len:
                    break
                if eof:
                    if started:
                        raise DataFormatError(f"Unexpected EOF inside JSON array: {resolved}")
                    return
                chunk = fh.read(chunk_size)
                if not chunk:
                    eof = True
                else:
                    buffer = chunk
                    pos = 0

            if not started:
                if buffer[pos] != "[":
                    raise DataFormatError(
                        f"Expected top-level JSON array '[' in {resolved}, found {buffer[pos]!r}."
                    )
                started = True
                pos += 1
                continue

            if buffer[pos] == "]":
                return

            if buffer[pos] == ",":
                pos += 1
                continue

            # Try decoding next element; refill buffer if element spans chunk boundary.
            while True:
                try:
                    item, next_pos = decoder.raw_decode(buffer, pos)
                    pos = next_pos
                    yield item
                    # Periodically compact consumed prefix to keep buffer bounded.
                    if pos >= chunk_size:
                        buffer = buffer[pos:]
                        pos = 0
                    break
                except json.JSONDecodeError as exc:
                    if eof:
                        raise DataFormatError(
                            f"Malformed or truncated JSON array in {resolved}: {exc}"
                        ) from exc
                    chunk = fh.read(chunk_size)
                    if not chunk:
                        eof = True
                    else:
                        if pos > 0:
                            buffer = buffer[pos:]
                            pos = 0
                        buffer += chunk
