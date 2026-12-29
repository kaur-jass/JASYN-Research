"""Entity-linkage readiness assessment (no identity merging or attribution)."""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass
from typing import Any

_UUID_RE = re.compile(
    r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$", re.IGNORECASE
)


def is_valid_uuid(value: Any) -> bool:
    """Return True if ``value`` matches canonical UUID-4/hex hyphenated format."""
    if not isinstance(value, str):
        return False
    return bool(_UUID_RE.match(value.strip()))


@dataclass(frozen=True)
class IdentifierReadinessProfile:
    """Readiness metrics for one identifier column/field across a dataset."""

    dataset: str
    field_name: str
    total_rows: int
    non_empty_rows: int
    missing_rows: int
    unique_values: int
    duplicate_rows: int
    valid_uuid_rows: int | None
    invalid_uuid_rows: int | None
    uniqueness_ratio: float | None
    completeness_ratio: float | None
    notes: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def assess_identifier_column(
    dataset: str,
    field_name: str,
    values: list[Any],
    *,
    expect_uuid: bool = False,
    notes: str = "",
) -> IdentifierReadinessProfile:
    """Evaluate completeness, uniqueness, and optional UUID format validity."""
    total = len(values)
    seen: set[str] = set()
    non_empty = 0
    missing = 0
    dups = 0
    valid_uuid = 0
    invalid_uuid = 0

    for raw in values:
        if raw is None or (isinstance(raw, str) and not raw.strip()):
            missing += 1
            continue
        text = str(raw).strip()
        non_empty += 1
        if text in seen:
            dups += 1
        else:
            seen.add(text)
        if expect_uuid:
            if is_valid_uuid(text):
                valid_uuid += 1
            else:
                invalid_uuid += 1

    return IdentifierReadinessProfile(
        dataset=dataset,
        field_name=field_name,
        total_rows=total,
        non_empty_rows=non_empty,
        missing_rows=missing,
        unique_values=len(seen),
        duplicate_rows=dups,
        valid_uuid_rows=valid_uuid if expect_uuid else None,
        invalid_uuid_rows=invalid_uuid if expect_uuid else None,
        uniqueness_ratio=round(len(seen) / non_empty, 6) if non_empty else None,
        completeness_ratio=round(non_empty / total, 6) if total else None,
        notes=notes,
    )
