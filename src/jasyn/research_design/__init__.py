"""Reusable research-design, hypothesis, sampling, and preregistration validation."""

from jasyn.research_design.hypotheses import (
    HypothesisRecord,
    validate_hypothesis_register,
    validate_temporal_window,
)
from jasyn.research_design.invariants import (
    degree_preserving_rewire_directed,
    degree_sequences_equal,
    verify_directed_edge_invariants,
)
from jasyn.research_design.plans import (
    DRAFT_LOCK_BANNER,
    REQUIRED_PREREG_SECTIONS,
    NullModelSpec,
    validate_analysis_plan,
    validate_null_models,
    validate_preregistration_markdown,
    validate_sampling_plan,
)
from jasyn.research_design.variables import (
    ResearchDesignValidationError,
    VariableDefinition,
    preserve_missing_boolean,
    validate_variable_dictionary,
)

__all__ = [
    "DRAFT_LOCK_BANNER",
    "REQUIRED_PREREG_SECTIONS",
    "HypothesisRecord",
    "NullModelSpec",
    "ResearchDesignValidationError",
    "VariableDefinition",
    "degree_preserving_rewire_directed",
    "degree_sequences_equal",
    "preserve_missing_boolean",
    "validate_analysis_plan",
    "validate_hypothesis_register",
    "validate_null_models",
    "validate_preregistration_markdown",
    "validate_sampling_plan",
    "validate_temporal_window",
    "validate_variable_dictionary",
    "verify_directed_edge_invariants",
]
