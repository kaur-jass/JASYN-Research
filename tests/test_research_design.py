"""Synthetic unit tests for Stage 4 ``jasyn.research_design`` modules."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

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


def _var(name: str = "edge_weight", kind: str = "observed") -> VariableDefinition:
    return VariableDefinition(
        variable_name=name,
        investigation="C+G",
        concept="Interaction count",
        operational_definition="Count of directed comment events.",
        unit_of_analysis="author_author_pair",
        source_dataset="interactions_aggregated.sqlite",
        source_fields="total_weight",
        inclusion_criteria="2026-02-01..2026-10-28",
        exclusion_criteria="self_loop=1 excluded in main spec",
        missing_value_treatment="excluded",
        valid_value_range=">=1",
        temporal_interpretation="cumulative",
        known_measurement_error="missing late-Oct posts",
        potential_confounders="burstiness",
        measurement_kind=kind,
        confidence_level="high",
        limitations="interaction != bond",
    )


def _hyp(hid: str = "H-CG-01", tier: str = "confirmatory", status: str = "fully_testable") -> HypothesisRecord:
    return HypothesisRecord(
        hypothesis_id=hid,
        investigation="C+G",
        tier=tier,
        testability_status=status,
        research_question="Does bridge persistence exceed null?",
        theoretical_rationale="Structural bridging persistence.",
        closest_prior_work="LIT-016, LIT-012",
        expected_relationship="Non-zero difference vs null.",
        null_hypothesis="No difference vs degree-preserving null.",
        alternative_hypothesis="Observed exceeds null.",
        primary_outcome="bridge_retention_rate",
        explanatory_variable="bridge_type",
        unit_of_analysis="author",
        target_population="Active authors 2026-02..10",
        temporal_window_start="2026-02-01T00:00:00Z",
        temporal_window_end="2026-10-28T11:59:59Z",
        confounders="activity_volume",
        estimand="delta_retention",
        statistical_method="permutation_test",
        required_assumptions="exchangeability under null",
        negative_control="time_shuffled_edges",
        robustness_checks="exclude_bursts",
        missing_data_strategy="complete_case_plus_sensitivity",
        falsification_condition="95% CI includes 0",
        interpretation_boundaries="Non-causal structural finding.",
    )


class TestResearchDesign(unittest.TestCase):
    def test_variable_dictionary_and_missing_boolean(self) -> None:
        v1 = _var("v1")
        v2 = _var("v2", kind="derived")
        res = validate_variable_dictionary([v1, v2])
        self.assertTrue(res["valid"])
        self.assertEqual(res["total_variables"], 2)
        with self.assertRaises(ResearchDesignValidationError):
            validate_variable_dictionary([v1, _var("v1")])
        with self.assertRaises(ResearchDesignValidationError):
            _var("bad", kind="invalid_kind")  # type: ignore[arg-type]

        self.assertIsNone(preserve_missing_boolean(None))
        self.assertIsNone(preserve_missing_boolean(""))
        self.assertIsNone(preserve_missing_boolean("unknown"))
        self.assertTrue(preserve_missing_boolean("true"))
        self.assertFalse(preserve_missing_boolean("0"))

    def test_hypothesis_validation_and_temporal_window(self) -> None:
        h1 = _hyp("H-1")
        h2 = _hyp("EQ-1", tier="exploratory", status="exploratory_only")
        res = validate_hypothesis_register([h1, h2])
        self.assertEqual(res["total_hypotheses"], 2)
        with self.assertRaises(ResearchDesignValidationError):
            validate_hypothesis_register([h1, _hyp("H-1")])
        with self.assertRaises(ResearchDesignValidationError):
            validate_temporal_window("2026-10-01T00:00:00Z", "2026-02-01T00:00:00Z")
        with self.assertRaises(ResearchDesignValidationError):
            HypothesisRecord(**{**h1.to_dict(), "falsification_condition": ""})

    def test_null_models_sampling_and_analysis_plan_validation(self) -> None:
        nm = NullModelSpec(
            null_id="NM-01",
            name="Degree preserving",
            investigations=("C+G",),
            preserves="in/out degree",
            destroys="specific dyads",
            alternative_explanation_addressed="hub volume",
            assumptions="simple directed graph",
            limitations="ignores timestamps",
            iterations=100,
            random_seed=42,
        )
        self.assertTrue(validate_null_models([nm])["valid"])
        with self.assertRaises(ResearchDesignValidationError):
            validate_null_models([nm, nm])

        plan = {
            "primary_window": {"start_utc": "2026-02-01T00:00:00Z", "end_utc": "2026-10-28T11:59:59Z"},
            "investigations": {
                "C+G": {
                    "target_population": "all",
                    "observable_population": "obs",
                    "analytical_population": "ana",
                    "inclusion_rules": ["r1"],
                    "exclusion_rules": ["e1"],
                    "deduplication_strategy": "by_id",
                    "missingness_handling": "tri_state",
                }
            },
        }
        self.assertTrue(validate_sampling_plan(plan)["valid"])
        with self.assertRaises(ResearchDesignValidationError):
            validate_analysis_plan(
                {"analyses": [{"hypothesis_ids": ["H-MISSING"], "null_model_ids": ["NM-01"]}]},
                valid_hypothesis_ids={"H-1"},
                valid_null_ids={"NM-01"},
            )

    def test_preregistration_markdown_validator(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            doc = Path(tmp) / "prereg.md"
            body = f"# Title\n\n**{DRAFT_LOCK_BANNER}**\n\n" + "\n".join(
                f"## {sec}\nContent.\n" for sec in REQUIRED_PREREG_SECTIONS
            )
            doc.write_text(body, encoding="utf-8")
            self.assertTrue(validate_preregistration_markdown(doc)["passed"])

            incomplete = Path(tmp) / "incomplete.md"
            incomplete.write_text("# Missing banner and sections\n", encoding="utf-8")
            res = validate_preregistration_markdown(incomplete)
            self.assertFalse(res["passed"])
            self.assertFalse(res["has_draft_banner"])

    def test_synthetic_network_invariants_and_rewiring(self) -> None:
        edges = [("a", "b"), ("b", "c"), ("c", "d"), ("d", "a"), ("a", "c"), ("b", "d"), ("a", "a")]
        inv = verify_directed_edge_invariants(edges)
        self.assertEqual(inv["self_loops"], 1)
        self.assertTrue(inv["degree_conservation_ok"])

        non_self = [e for e in edges if e[0] != e[1]]
        rewired_1 = degree_preserving_rewire_directed(non_self, swaps=50, seed=42)
        rewired_2 = degree_preserving_rewire_directed(non_self, swaps=50, seed=42)
        self.assertEqual(rewired_1, rewired_2)  # deterministic reproducibility
        self.assertTrue(degree_sequences_equal(non_self, rewired_1))
        self.assertTrue(all(u != v for u, v in rewired_1))


if __name__ == "__main__":
    unittest.main()
