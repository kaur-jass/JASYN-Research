"""Schema fingerprinting and cross-file/cross-month schema drift analysis."""

from __future__ import annotations

import hashlib
import json
from collections import Counter
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any


def observe_value_type(value: Any) -> str:
    """Classify a JSON/Python value into a canonical schema type name."""
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "bool"
    if isinstance(value, int):
        return "int"
    if isinstance(value, float):
        return "float"
    if isinstance(value, str):
        return "str"
    if isinstance(value, list):
        return "list"
    if isinstance(value, dict):
        return "dict"
    return type(value).__name__


@dataclass(frozen=True)
class SchemaVariant:
    """Unique structural key-set observed within a dataset."""

    fingerprint: str
    keys: tuple[str, ...]
    count: int


@dataclass
class SchemaAccumulator:
    """Streaming accumulator tracking key sets and observed types with bounded memory."""

    max_variants: int = 50
    _key_set_counts: Counter[tuple[str, ...]] = field(default_factory=Counter)
    _overflow_variants: int = 0
    _field_types: dict[str, set[str]] = field(default_factory=dict)
    _field_null_counts: Counter[str] = field(default_factory=Counter)
    _field_present_counts: Counter[str] = field(default_factory=Counter)
    records_observed: int = 0

    def observe(self, record: Mapping[str, Any]) -> None:
        self.records_observed += 1
        keys = tuple(sorted(str(k) for k in record))
        if keys in self._key_set_counts or len(self._key_set_counts) < self.max_variants:
            self._key_set_counts[keys] += 1
        else:
            self._overflow_variants += 1

        for key, value in record.items():
            key_str = str(key)
            self._field_present_counts[key_str] += 1
            vtype = observe_value_type(value)
            if value is None or (isinstance(value, str) and value == ""):
                self._field_null_counts[key_str] += 1
            types_set = self._field_types.setdefault(key_str, set())
            types_set.add(vtype)

    def dominant_keys(self) -> tuple[str, ...]:
        if not self._key_set_counts:
            return ()
        return self._key_set_counts.most_common(1)[0][0]

    def summary(self) -> dict[str, Any]:
        variants: list[dict[str, Any]] = []
        for keys, count in self._key_set_counts.most_common():
            fp = hashlib.sha256(json.dumps(keys).encode("utf-8")).hexdigest()[:16]
            variants.append({"fingerprint": fp, "keys": list(keys), "count": count})
        return {
            "records_observed": self.records_observed,
            "unique_key_sets_tracked": len(self._key_set_counts),
            "overflow_variant_records": self._overflow_variants,
            "dominant_keys": list(self.dominant_keys()),
            "variants": variants,
            "field_types": {k: sorted(v) for k, v in sorted(self._field_types.items())},
            "field_null_or_empty_counts": dict(sorted(self._field_null_counts.items())),
            "field_present_counts": dict(sorted(self._field_present_counts.items())),
        }


@dataclass(frozen=True)
class SchemaDriftEntry:
    """Comparison of a target schema against a baseline schema."""

    dataset_id: str
    baseline_id: str
    added_fields: tuple[str, ...]
    removed_fields: tuple[str, ...]
    type_changes: dict[str, dict[str, list[str]]]
    has_drift: bool


def compare_schemas(
    baseline_id: str,
    baseline_field_types: Mapping[str, Iterable[str]],
    target_id: str,
    target_field_types: Mapping[str, Iterable[str]],
) -> SchemaDriftEntry:
    """Compare two observed field-type maps and return structured drift details."""
    base_keys = set(baseline_field_types.keys())
    targ_keys = set(target_field_types.keys())
    added = tuple(sorted(targ_keys - base_keys))
    removed = tuple(sorted(base_keys - targ_keys))

    type_changes: dict[str, dict[str, list[str]]] = {}
    for key in sorted(base_keys & targ_keys):
        b_types = set(baseline_field_types[key])
        t_types = set(target_field_types[key])
        if b_types != t_types:
            type_changes[key] = {
                "baseline_only": sorted(b_types - t_types),
                "target_only": sorted(t_types - b_types),
            }

    return SchemaDriftEntry(
        dataset_id=target_id,
        baseline_id=baseline_id,
        added_fields=added,
        removed_fields=removed,
        type_changes=type_changes,
        has_drift=bool(added or removed or type_changes),
    )


def detect_drift_series(
    named_schemas: Sequence[tuple[str, Mapping[str, Iterable[str]]]],
) -> list[SchemaDriftEntry]:
    """Compare every dataset in a sequence against the first dataset as baseline."""
    if len(named_schemas) < 2:
        return []
    baseline_id, baseline_types = named_schemas[0]
    return [
        compare_schemas(baseline_id, baseline_types, ds_id, ds_types)
        for ds_id, ds_types in named_schemas[1:]
    ]
