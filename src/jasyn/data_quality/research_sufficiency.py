"""Structured research sufficiency classifications for JASYN Research 2.0."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Literal

SufficiencyLevel = Literal[
    "SUFFICIENT",
    "PARTIALLY SUFFICIENT",
    "INSUFFICIENT",
    "NOT ASSESSABLE",
]

VALID_SUFFICIENCY_LEVELS: frozenset[str] = frozenset(
    {"SUFFICIENT", "PARTIALLY SUFFICIENT", "INSUFFICIENT", "NOT ASSESSABLE"}
)


@dataclass(frozen=True)
class InvestigationSufficiency:
    """Evidence-backed sufficiency record for one JASYN research area."""

    area_code: str
    area_name: str
    category: Literal["primary", "supporting"]
    classification: SufficiencyLevel
    research_objective: str
    required_evidence: tuple[str, ...]
    available_datasets: tuple[str, ...]
    relevant_fields: tuple[str, ...]
    temporal_coverage: str
    entity_linkage_readiness: str
    data_quality_limitations: tuple[str, ...]
    missing_evidence: tuple[str, ...]
    enabled_methods: tuple[str, ...]
    supported_claims: tuple[str, ...]
    unsupported_claims: tuple[str, ...]
    required_external_evidence: tuple[str, ...]
    evidentiary_rationale: str

    def __post_init__(self) -> None:
        if self.classification not in VALID_SUFFICIENCY_LEVELS:
            raise ValueError(f"Invalid sufficiency level: {self.classification!r}")

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def summarize_sufficiency_counts(
    assessments: list[InvestigationSufficiency],
) -> dict[str, int]:
    """Count assessments per sufficiency classification."""
    counts = {level: 0 for level in sorted(VALID_SUFFICIENCY_LEVELS)}
    for item in assessments:
        counts[item.classification] += 1
    return counts
