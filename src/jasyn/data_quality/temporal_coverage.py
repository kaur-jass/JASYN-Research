"""Temporal coverage aggregation, timestamp anomaly checks, and missing-month detection."""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

from jasyn.data_quality.audit_metrics import extract_year_month, parse_iso_timestamp


@dataclass
class TemporalAccumulator:
    """Streaming accumulator for timestamp coverage, granularity, and anomaly metrics."""

    collection_cutoff_utc: datetime | None = None
    valid_count: int = 0
    missing_count: int = 0
    invalid_count: int = 0
    future_dated_count: int = 0
    out_of_order_count: int = 0
    earliest_utc: datetime | None = None
    latest_utc: datetime | None = None
    _last_dt: datetime | None = None
    monthly_counts: Counter[str] = field(default_factory=Counter)
    weekly_counts: Counter[str] = field(default_factory=Counter)
    daily_counts: Counter[str] = field(default_factory=Counter)
    invalid_samples: list[str] = field(default_factory=list)

    def observe(self, raw_value: Any) -> str | None:
        """Process one timestamp value and return its ``YYYY-MM`` bucket if valid."""
        if raw_value is None or (isinstance(raw_value, str) and not raw_value.strip()):
            self.missing_count += 1
            return None

        dt = parse_iso_timestamp(raw_value)
        if dt is None:
            self.invalid_count += 1
            if len(self.invalid_samples) < 5:
                self.invalid_samples.append(str(raw_value)[:80])
            return None

        self.valid_count += 1
        if self.earliest_utc is None or dt < self.earliest_utc:
            self.earliest_utc = dt
        if self.latest_utc is None or dt > self.latest_utc:
            self.latest_utc = dt
        if self._last_dt is not None and dt < self._last_dt:
            self.out_of_order_count += 1
        self._last_dt = dt

        if self.collection_cutoff_utc is not None and dt > self.collection_cutoff_utc:
            self.future_dated_count += 1

        month = extract_year_month(dt)
        iso_year, iso_week, _ = dt.isocalendar()
        self.monthly_counts[month] += 1
        self.weekly_counts[f"{iso_year}-W{iso_week:02d}"] += 1
        self.daily_counts[dt.strftime("%Y-%m-%d")] += 1
        return month

    def summary(self) -> dict[str, Any]:
        return {
            "valid_timestamps": self.valid_count,
            "missing_timestamps": self.missing_count,
            "invalid_timestamps": self.invalid_count,
            "future_dated_timestamps": self.future_dated_count,
            "out_of_order_transitions": self.out_of_order_count,
            "earliest_utc": self.earliest_utc.isoformat() if self.earliest_utc else None,
            "latest_utc": self.latest_utc.isoformat() if self.latest_utc else None,
            "unique_months": len(self.monthly_counts),
            "unique_weeks": len(self.weekly_counts),
            "unique_days": len(self.daily_counts),
            "monthly_counts": dict(sorted(self.monthly_counts.items())),
            "invalid_samples": list(self.invalid_samples),
        }


def find_missing_months(observed_months: Iterable[str]) -> list[str]:
    """Return every ``YYYY-MM`` month strictly missing between min and max observed months."""
    cleaned = sorted({m for m in observed_months if len(m) == 7 and m[4] == "-"})
    if len(cleaned) < 2:
        return []
    start_y, start_m = int(cleaned[0][:4]), int(cleaned[0][5:7])
    end_y, end_m = int(cleaned[-1][:4]), int(cleaned[-1][5:7])

    expected: list[str] = []
    year, month = start_y, start_m
    while (year, month) <= (end_y, end_m):
        expected.append(f"{year:04d}-{month:02d}")
        month += 1
        if month == 13:
            month = 1
            year += 1

    observed_set = set(cleaned)
    return [m for m in expected if m not in observed_set]


def classify_month_coverage(
    *,
    has_archive_file: bool,
    archive_inspected: bool,
    archive_count: int | None,
    raw_count: int | None,
) -> str:
    """Distinguish missing archive from zero observed records or uninspected archive."""
    if has_archive_file and not archive_inspected:
        return "archive_present_not_inspected"
    if has_archive_file and archive_inspected:
        if archive_count and archive_count > 0:
            return "archived_and_raw" if (raw_count and raw_count > 0) else "archived_only"
        return "archive_present_zero_records"
    if raw_count and raw_count > 0:
        return "raw_only_missing_archive"
    return "missing_all_sources"


def build_monthly_coverage_matrix(
    *,
    months: Iterable[str],
    series: Mapping[str, Mapping[str, int | None]],
    archive_months_present: set[str] | None = None,
    archive_months_inspected: set[str] | None = None,
) -> list[dict[str, Any]]:
    """Combine named monthly series into a unified coverage matrix with status labels."""
    arch_present = archive_months_present or set()
    arch_inspected = archive_months_inspected or set()
    all_months = sorted(set(months))
    rows: list[dict[str, Any]] = []
    for month in all_months:
        row: dict[str, Any] = {"month": month}
        for name, values in series.items():
            row[name] = values.get(month)
        arch_val = series.get("archive_posts", {}).get(month)
        raw_val = series.get("raw_posts", {}).get(month)
        row["coverage_status"] = classify_month_coverage(
            has_archive_file=month in arch_present,
            archive_inspected=month in arch_inspected,
            archive_count=arch_val,
            raw_count=raw_val,
        )
        rows.append(row)
    return rows


def utc_cutoff_from_iso(value: str) -> datetime:
    """Parse a cutoff timestamp strictly or fall back to raising ``ValueError``."""
    dt = parse_iso_timestamp(value)
    if dt is None:
        raise ValueError(f"Invalid UTC cutoff timestamp: {value!r}")
    return dt.astimezone(timezone.utc)
