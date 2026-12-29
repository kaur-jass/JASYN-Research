"""Shared F robustness utilities: burstiness, duplication, spam bounds, and concentration."""

from jasyn.robustness.robustness_metrics import (
    ROBUSTNESS_VERSION,
    CoActionEpisode,
    compute_duplication_summary,
    compute_gini_coefficient,
    compute_goh_barabasi_burstiness,
    compute_top_k_share,
    compute_tristate_spam_bounds,
    detect_co_action_episodes,
    find_near_duplicate_pairs,
    normalize_text,
)

__all__ = [
    "ROBUSTNESS_VERSION",
    "CoActionEpisode",
    "compute_duplication_summary",
    "compute_gini_coefficient",
    "compute_goh_barabasi_burstiness",
    "compute_top_k_share",
    "compute_tristate_spam_bounds",
    "detect_co_action_episodes",
    "find_near_duplicate_pairs",
    "normalize_text",
]
