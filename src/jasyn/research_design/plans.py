"""Sampling, null-model, analysis-plan, and preregistration validation."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from jasyn.research_design.hypotheses import validate_temporal_window
from jasyn.research_design.variables import ResearchDesignValidationError

DRAFT_LOCK_BANNER = "DRAFT PREREGISTRATION — NOT YET LOCKED"
REQUIRED_PREREG_SECTIONS: tuple[str, ...] = (
    "Research Motivation",
    "Prior Literature",
    "Research Questions",
    "Confirmatory Hypotheses",
    "Exploratory Questions",
    "Operational Definitions",
    "Analytical Population",
    "Sampling Strategy",
    "Data Sources",
    "Time Windows",
    "Exclusion Criteria",
    "Statistical Analysis Plan",
    "Null Models",
    "Negative Controls",
    "Missing-Data Policy",
    "Validation Plan",
    "Robustness Checks",
    "Falsification Criteria",
    "Limitations",
    "Reproducibility Commitments",
    "Deviations Policy",
    "Results Interpretation Boundaries",
)


@dataclass(frozen=True)
class NullModelSpec:
    """Explicit specification of a null model matched to a research hypothesis."""

    null_id: str
    name: str
    investigations: tuple[str, ...]
    preserves: str
    destroys: str
    alternative_explanation_addressed: str
    assumptions: str
    limitations: str
    iterations: int
    random_seed: int

    def __post_init__(self) -> None:
        if not self.null_id.strip() or not self.name.strip():
            raise ResearchDesignValidationError("NullModelSpec requires null_id and name.")
        if self.iterations <= 0:
            raise ResearchDesignValidationError(
                f"{self.null_id}: iterations must be positive, got {self.iterations}."
            )
        if not self.preserves.strip() or not self.destroys.strip():
            raise ResearchDesignValidationError(
                f"{self.null_id}: must specify both 'preserves' and 'destroys'."
            )

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def validate_null_models(specs: Sequence[NullModelSpec]) -> dict[str, Any]:
    seen: set[str] = set()
    for spec in specs:
        if spec.null_id in seen:
            raise ResearchDesignValidationError(f"Duplicate null_id: {spec.null_id}")
        seen.add(spec.null_id)
    return {"total_null_models": len(specs), "valid": True}


def validate_sampling_plan(plan: Mapping[str, Any]) -> dict[str, Any]:
    """Validate required fields and temporal boundaries in a JSON sampling plan."""
    required_top = ("primary_window", "investigations")
    for key in required_top:
        if key not in plan:
            raise ResearchDesignValidationError(f"Sampling plan missing key: {key!r}")
    pw = plan["primary_window"]
    validate_temporal_window(str(pw["start_utc"]), str(pw["end_utc"]))

    inv_map = plan["investigations"]
    if not isinstance(inv_map, Mapping) or not inv_map:
        raise ResearchDesignValidationError("Sampling plan 'investigations' must be non-empty.")

    required_inv_keys = (
        "target_population",
        "observable_population",
        "analytical_population",
        "inclusion_rules",
        "exclusion_rules",
        "deduplication_strategy",
        "missingness_handling",
    )
    for code, entry in inv_map.items():
        for k in required_inv_keys:
            if k not in entry or not entry[k]:
                raise ResearchDesignValidationError(
                    f"Sampling plan investigation {code!r} missing required field {k!r}."
                )
    return {"investigations_validated": len(inv_map), "valid": True}


def validate_analysis_plan(
    plan: Mapping[str, Any],
    *,
    valid_hypothesis_ids: set[str],
    valid_null_ids: set[str],
) -> dict[str, Any]:
    """Ensure every analysis links to valid hypotheses and null models."""
    analyses = plan.get("analyses", [])
    if not analyses:
        raise ResearchDesignValidationError("Analysis plan must declare at least one analysis.")

    unknown_hyps: list[str] = []
    unknown_nulls: list[str] = []
    for entry in analyses:
        for hid in entry.get("hypothesis_ids", []):
            if hid not in valid_hypothesis_ids:
                unknown_hyps.append(str(hid))
        for nid in entry.get("null_model_ids", []):
            if nid not in valid_null_ids:
                unknown_nulls.append(str(nid))

    if unknown_hyps or unknown_nulls:
        raise ResearchDesignValidationError(
            f"Analysis plan references unknown IDs: "
            f"hypotheses={sorted(set(unknown_hyps))}, nulls={sorted(set(unknown_nulls))}."
        )
    return {"analyses_validated": len(analyses), "valid": True}


def validate_preregistration_markdown(path: Path | str) -> dict[str, Any]:
    """Verify draft status banner and all mandatory preregistration sections."""
    target = Path(path)
    if not target.exists():
        raise FileNotFoundError(f"Preregistration draft not found: {target}")
    text = target.read_text(encoding="utf-8")
    has_banner = DRAFT_LOCK_BANNER in text
    missing_sections = [sec for sec in REQUIRED_PREREG_SECTIONS if sec.lower() not in text.lower()]
    return {
        "path": target.as_posix(),
        "has_draft_banner": has_banner,
        "missing_sections": missing_sections,
        "passed": has_banner and not missing_sections,
    }
