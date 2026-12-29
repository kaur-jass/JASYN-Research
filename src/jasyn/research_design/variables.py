"""Operational variable dictionary schema and validation."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import asdict, dataclass
from typing import Any

from jasyn.core.exceptions import JasynError

VALID_MEASUREMENT_KINDS: frozenset[str] = frozenset({"observed", "derived", "inferred"})
VALID_CONFIDENCE_LEVELS: frozenset[str] = frozenset({"high", "medium", "low"})


class ResearchDesignValidationError(JasynError):
    """Raised when a variable, hypothesis, sampling, or analysis spec is invalid."""


@dataclass(frozen=True)
class VariableDefinition:
    """Formal operational definition for one research variable."""

    variable_name: str
    investigation: str
    concept: str
    operational_definition: str
    unit_of_analysis: str
    source_dataset: str
    source_fields: str
    inclusion_criteria: str
    exclusion_criteria: str
    missing_value_treatment: str
    valid_value_range: str
    temporal_interpretation: str
    known_measurement_error: str
    potential_confounders: str
    measurement_kind: str  # observed | derived | inferred
    confidence_level: str  # high | medium | low
    limitations: str

    def __post_init__(self) -> None:
        required_non_empty = (
            ("variable_name", self.variable_name),
            ("investigation", self.investigation),
            ("concept", self.concept),
            ("operational_definition", self.operational_definition),
            ("unit_of_analysis", self.unit_of_analysis),
            ("source_dataset", self.source_dataset),
            ("missing_value_treatment", self.missing_value_treatment),
            ("valid_value_range", self.valid_value_range),
        )
        for field_name, val in required_non_empty:
            if not str(val).strip():
                raise ResearchDesignValidationError(
                    f"Variable {self.variable_name!r}: {field_name} must be non-empty."
                )
        if self.measurement_kind not in VALID_MEASUREMENT_KINDS:
            raise ResearchDesignValidationError(
                f"Variable {self.variable_name!r}: invalid measurement_kind "
                f"{self.measurement_kind!r}."
            )
        if self.confidence_level not in VALID_CONFIDENCE_LEVELS:
            raise ResearchDesignValidationError(
                f"Variable {self.variable_name!r}: invalid confidence_level "
                f"{self.confidence_level!r}."
            )

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def validate_variable_dictionary(variables: Sequence[VariableDefinition]) -> dict[str, Any]:
    """Validate uniqueness and coverage across a collection of variable definitions."""
    seen: set[str] = set()
    duplicates: list[str] = []
    by_kind: dict[str, int] = {k: 0 for k in sorted(VALID_MEASUREMENT_KINDS)}

    for var in variables:
        if var.variable_name in seen:
            duplicates.append(var.variable_name)
        seen.add(var.variable_name)
        by_kind[var.measurement_kind] += 1

    if duplicates:
        raise ResearchDesignValidationError(
            f"Duplicate variable_name entries found: {sorted(set(duplicates))}"
        )

    return {
        "total_variables": len(variables),
        "duplicates": [],
        "by_measurement_kind": by_kind,
        "valid": True,
    }


def preserve_missing_boolean(value: Any) -> bool | None:
    """Parse tri-state booleans without silently converting missing/unknown to ``False``."""
    if value is None:
        return None
    if isinstance(value, bool):
        return value
    if isinstance(value, int) and value in (0, 1):
        return bool(value)
    if isinstance(value, str):
        norm = value.strip().lower()
        if norm in ("", "none", "null", "na", "n/a", "unknown"):
            return None
        if norm in ("1", "true", "yes"):
            return True
        if norm in ("0", "false", "no"):
            return False
    return None
