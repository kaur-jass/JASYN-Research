# Robustness Module Specification (`F`, `v1.0.0`)

Implemented in `src/jasyn/robustness/robustness_metrics.py`.

- **Goh-Barabási burstiness** (`compute_goh_barabasi_burstiness`): `B = (σ - μ) / (σ + μ)` requiring `≥3` UTC timestamps (returns `None` otherwise; regular pacing → `B = -1.0`).
- **Temporal co-action episodes** (`detect_co_action_episodes`): Inclusive sliding window (`delta <= 60.0s` default) requiring `≥3` distinct actors sharing `group_key`. Missing timestamps skipped cleanly. Descriptive burst indicator only — never labeled malicious coordination.
- **Duplication & templates** (`compute_duplication_summary`, `find_near_duplicate_pairs`): Separates exact content hashes, normalized duplicates, repeated templates (`≥3`), and token-Jaccard near-duplicate candidate pairs without merging records.
- **Tri-state spam & Manski bounds** (`compute_tristate_spam_bounds`): Preserves `True / False / None` (unknown); computes `manski_lower_bound = true/n` and `manski_upper_bound = (true+unknown)/n`.
- **Concentration** (`compute_gini_coefficient`, `compute_top_k_share`): Exact non-negative population Gini and top-`k` share.
