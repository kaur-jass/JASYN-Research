"""Hypothesis register schema and falsifiability completeness validation."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import asdict, dataclass
from datetime import datetime
from typing import Any

from jasyn.research_design.variables import ResearchDesignValidationError

VALID_HYPOTHESIS_TIERS: frozenset[str] = frozenset({"confirmatory", "secondary", "exploratory"})
VALID_TESTABILITY_STATUSES: frozenset[str] = frozenset(
    {"fully_testable", "testable_with_qualifications", "exploratory_only", "untestable"}
)


def validate_temporal_window(start_iso: str, end_iso: str) -> None:
    """Verify ``start_iso < end_iso`` using ISO-8601 date/datetime strings."""
    try:
        start = datetime.fromisoformat(start_iso.replace("Z", "+00:00"))
        end = datetime.fromisoformat(end_iso.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ResearchDesignValidationError(
            f"Invalid ISO-8601 temporal window: ({start_iso!r}, {end_iso!r})"
        ) from exc
    if start >= end:
        raise ResearchDesignValidationError(
            f"Temporal window start ({start_iso}) must precede end ({end_iso})."
        )


@dataclass(frozen=True)
class HypothesisRecord:
    """Structured hypothesis/question entry for preregistration."""

    hypothesis_id: str
    investigation: str
    tier: str  # confirmatory | secondary | exploratory
    testability_status: str
    research_question: str
    theoretical_rationale: str
    closest_prior_work: str
    expected_relationship: str
    null_hypothesis: str
    alternative_hypothesis: str
    primary_outcome: str
    explanatory_variable: str
    unit_of_analysis: str
    target_population: str
    temporal_window_start: str
    temporal_window_end: str
    confounders: str
    estimand: str
    statistical_method: str
    required_assumptions: str
    negative_control: str
    robustness_checks: str
    missing_data_strategy: str
    falsification_condition: str
    interpretation_boundaries: str

    def __post_init__(self) -> None:
        if not self.hypothesis_id.strip():
            raise ResearchDesignValidationError("hypothesis_id must be non-empty.")
        if self.tier not in VALID_HYPOTHESIS_TIERS:
            raise ResearchDesignValidationError(
                f"{self.hypothesis_id}: invalid tier {self.tier!r}."
            )
        if self.testability_status not in VALID_TESTABILITY_STATUSES:
            raise ResearchDesignValidationError(
                f"{self.hypothesis_id}: invalid testability_status {self.testability_status!r}."
            )
        validate_temporal_window(self.temporal_window_start, self.temporal_window_end)

        if self.tier == "confirmatory":
            mandatory = (
                ("null_hypothesis", self.null_hypothesis),
                ("alternative_hypothesis", self.alternative_hypothesis),
                ("estimand", self.estimand),
                ("statistical_method", self.statistical_method),
                ("negative_control", self.negative_control),
                ("falsification_condition", self.falsification_condition),
            )
            for fname, val in mandatory:
                if not val.strip():
                    raise ResearchDesignValidationError(
                        f"Confirmatory hypothesis {self.hypothesis_id} missing {fname}."
                    )

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def validate_hypothesis_register(records: Sequence[HypothesisRecord]) -> dict[str, Any]:
    """Validate unique IDs and summarize counts by tier and testability status."""
    seen: set[str] = set()
    duplicates: list[str] = []
    by_tier: dict[str, int] = {t: 0 for t in sorted(VALID_HYPOTHESIS_TIERS)}
    by_testability: dict[str, int] = {s: 0 for s in sorted(VALID_TESTABILITY_STATUSES)}

    for rec in records:
        if rec.hypothesis_id in seen:
            duplicates.append(rec.hypothesis_id)
        seen.add(rec.hypothesis_id)
        by_tier[rec.tier] += 1
        by_testability[rec.testability_status] += 1

    if duplicates:
        raise ResearchDesignValidationError(
            f"Duplicate hypothesis_id entries: {sorted(set(duplicates))}"
        )

    return {
        "total_hypotheses": len(records),
        "by_tier": by_tier,
        "by_testability": by_testability,
        "valid": True,
    }
