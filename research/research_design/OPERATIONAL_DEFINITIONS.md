# Operational Definitions & Central Variable Dictionary

Machine-readable authoritative register: [variable_dictionary.csv](../../outputs/research_design/variable_dictionary.csv) (`28` validated variables: `6` observed, `19` derived, `3` inferred; `0` duplicates).

## Mandatory Separation of Units of Analysis
Analyses never mix incompatible units without an explicit hierarchical/clustered model:
- `post`, `comment`, `author`, `author_community_pair`, `author_author_pair`, `community_community_pair`, `author_time_interval`, `community_time_interval`, `pattern_window`, `author_pattern_event`, `temporal_event`, `category_month`.

## Key Operational Groups
1. **Cross-Community & Persistence (`C+G`, 10 vars)**: `author_id_canonical` (top-level UUID with nested `author.id` fallback), `submolt_id`, `author_community_membership`, `directed_interaction_weight` (non-self), `self_loop_weight` (tracked separately), `community_interaction_weight`, `shared_author_overlap`, `edge_persistence_months`, `bridge_type` (`shared_author_only | interaction_only | dual_bridge | non_bridge`), `profile_present_flag`.
2. **Economic Inscriptions & Offers (`A`, 7 vars)**: `is_structured_inscription`, `economic_content_category` (7-class taxonomy incl. `ambiguous_mixed` and `unrelated_or_unknown`), `author_layer_affiliation`, `offer_interaction_count`, `author_category_concentration`, `wallet_mention_flag`, `settlement_verified_flag` (`100% NULL` locally — untestable).
3. **Behavioural Recurrence (`B+E`, 6 vars)**: `pattern_signature`, `exposure_opportunity_flag` (co-presence only, NOT silent reading), `cross_author_recurrence_count`, `same_author_recurrence_count`, `recurrence_lag_seconds`, `demonstrated_adoption_flag` (`100% NULL` locally — untestable).
4. **Shared Robustness Layer (`F`, 5 vars)**: `platform_is_spam` (tri-state `True / False / NULL` — never coerced to `False`), `platform_verification_status`, `inter_event_time_burstiness` (Goh-Barabási `B`), `exact_text_duplication_ratio`, `co_action_episode_flag` (60s sliding window).

All missing-versus-false distinctions are enforced in code via `jasyn.research_design.variables.preserve_missing_boolean`.
