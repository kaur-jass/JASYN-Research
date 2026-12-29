"""Cross-dataset referential integrity and identifier reconciliation helpers."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True)
class ReconciliationResult:
    """Comparison summary between a source ID set and a target/derived ID set."""

    name: str
    source_label: str
    target_label: str
    source_unique_count: int
    target_unique_count: int
    matched_count: int
    source_only_count: int
    target_only_count: int
    coverage_ratio: float | None
    precision_ratio: float | None
    note: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def reconcile_id_sets(
    name: str,
    source_label: str,
    source_ids: Iterable[str],
    target_label: str,
    target_ids: Iterable[str],
    *,
    note: str = "",
) -> ReconciliationResult:
    """Reconcile two sets of identifiers and compute exact overlap statistics."""
    src = {str(x) for x in source_ids if x is not None and str(x).strip()}
    tgt = {str(x) for x in target_ids if x is not None and str(x).strip()}
    matched = len(src & tgt)
    src_only = len(src - tgt)
    tgt_only = len(tgt - src)
    coverage = round(matched / len(src), 6) if src else None
    precision = round(matched / len(tgt), 6) if tgt else None
    return ReconciliationResult(
        name=name,
        source_label=source_label,
        target_label=target_label,
        source_unique_count=len(src),
        target_unique_count=len(tgt),
        matched_count=matched,
        source_only_count=src_only,
        target_only_count=tgt_only,
        coverage_ratio=coverage,
        precision_ratio=precision,
        note=note,
    )


def summarize_numeric_reconciliation(
    name: str,
    source_label: str,
    source_count: int | None,
    target_label: str,
    target_count: int | None,
    *,
    explanation: str = "",
) -> dict[str, Any]:
    """Compare two counts explicitly without assuming differences are errors."""
    if source_count is None or target_count is None:
        return {
            "name": name,
            "source_label": source_label,
            "source_count": source_count,
            "target_label": target_label,
            "target_count": target_count,
            "difference": None,
            "status": "unavailable",
            "explanation": explanation,
        }
    diff = target_count - source_count
    return {
        "name": name,
        "source_label": source_label,
        "source_count": source_count,
        "target_label": target_label,
        "target_count": target_count,
        "difference": diff,
        "status": "exact_match" if diff == 0 else "difference_observed",
        "explanation": explanation,
    }
