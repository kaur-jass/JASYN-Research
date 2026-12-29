"""Memory-bounded exact duplicate and missing-identifier tracking."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from typing import Any

from jasyn.data_quality.audit_metrics import MetricStatus


def _compact_id_digest(identifier: str) -> bytes:
    """Return an 8-byte BLAKE2b digest for compact duplicate tracking."""
    return hashlib.blake2b(identifier.encode("utf-8", errors="replace"), digest_size=8).digest()


@dataclass
class DuplicateTracker:
    """Tracks physical, unique, duplicate, and missing identifiers with memory safety.

    Uses compact 8-byte BLAKE2b digests when ``use_digest=True`` or exact strings
    otherwise. If ``max_unique`` is exceeded, tracking stops inserting new keys
    and marks ``status = "estimated"`` honestly rather than consuming unbounded RAM.
    """

    max_unique: int | None = 5_000_000
    use_digest: bool = False
    physical_records: int = 0
    missing_id_records: int = 0
    duplicate_records: int = 0
    _seen: set[Any] = field(default_factory=set)
    _capped: bool = False

    def observe(self, raw_id: Any) -> bool:
        """Record an identifier. Returns ``True`` if it is a confirmed duplicate."""
        self.physical_records += 1
        if raw_id is None or (isinstance(raw_id, str) and not raw_id.strip()):
            self.missing_id_records += 1
            return False

        key: Any = _compact_id_digest(str(raw_id)) if self.use_digest else str(raw_id)
        if key in self._seen:
            self.duplicate_records += 1
            return True

        if self.max_unique is not None and len(self._seen) >= self.max_unique:
            self._capped = True
            return False

        self._seen.add(key)
        return False

    @property
    def unique_identifiers(self) -> int:
        return len(self._seen)

    @property
    def metric_status(self) -> MetricStatus:
        if self._capped:
            return "estimated"
        if self.use_digest:
            # 64-bit digest collision probability is negligible at <10M items,
            # though strictly hashed rather than raw-string equality.
            return "estimated"
        return "exact"

    def summary(self) -> dict[str, Any]:
        return {
            "physical_records": self.physical_records,
            "missing_id_records": self.missing_id_records,
            "unique_identifiers_tracked": self.unique_identifiers,
            "duplicate_records_detected": self.duplicate_records,
            "capped": self._capped,
            "use_digest": self.use_digest,
            "metric_status": self.metric_status,
        }


def compute_cross_period_overlap(period_id_sets: dict[str, set[str]]) -> dict[str, Any]:
    """Summarize logical overlap across multiple identifier sets."""
    total_physical = sum(len(ids) for ids in period_id_sets.values())
    union_ids: set[str] = set()
    overlaps: list[dict[str, Any]] = []
    keys = sorted(period_id_sets.keys())

    for idx, left in enumerate(keys):
        left_set = period_id_sets[left]
        union_ids |= left_set
        for right in keys[idx + 1 :]:
            shared = len(left_set & period_id_sets[right])
            if shared > 0:
                overlaps.append({"left": left, "right": right, "shared_ids": shared})

    return {
        "sum_of_period_unique_counts": total_physical,
        "global_unique_count": len(union_ids),
        "cross_period_duplicate_count": total_physical - len(union_ids),
        "overlapping_pairs": overlaps,
    }
