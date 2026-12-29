# Stage 6 Preregistration Freeze Report (`C + G`)

**Date (UTC):** `2026-12-28T21:16:00Z` (`2026-12-29` local)
**Status:** **LOCKED** (local versioned research record only — **not** submitted to any external registry)
**Outcome inspection before freeze:** **NO** (zero empirical C + G outcome statistics were queried prior to locking).

## 1. Frozen Artefacts & Checksums

| Artefact | Path | SHA-256 |
| --- | --- | --- |
| **Locked Preregistration `v1.0.0`** | [CROSS_COMMUNITY_RELATIONSHIPS_AND_PERSISTENCE_v1.0.md](../../research/preregistration/locked/CROSS_COMMUNITY_RELATIONSHIPS_AND_PERSISTENCE_v1.0.md) | `2c04570311064e5822b7aebd66d6390b188137f6c43430114253048c4cbe7a16` |
| **Source Draft (unchanged)** | [CROSS_COMMUNITY_RELATIONSHIPS_AND_PERSISTENCE.md](../../research/preregistration/CROSS_COMMUNITY_RELATIONSHIPS_AND_PERSISTENCE.md) | `bdbd6661aadf421cb50f5e0cc8740b352c5562a13d1486bfba90b5c448726043` |
| **Machine-Readable Freeze Manifest** | [CROSS_COMMUNITY_PREREGISTRATION_FREEZE.json](../../outputs/preregistration/CROSS_COMMUNITY_PREREGISTRATION_FREEZE.json) | Generated at freeze |

## 2. Consistency Verification & Pre-Outcome Ambiguity Resolutions

All four confirmatory hypotheses (`H-CG-01` through `H-CG-04`) were checked against [HYPOTHESIS_REGISTER.md](../../research/research_design/HYPOTHESIS_REGISTER.md), [CROSS_COMMUNITY_STATISTICAL_ANALYSIS_PLAN.md](../../research/research_design/CROSS_COMMUNITY_STATISTICAL_ANALYSIS_PLAN.md), [OPERATIONAL_DEFINITIONS.md](../../research/research_design/OPERATIONAL_DEFINITIONS.md), and [POPULATION_AND_SAMPLING_DESIGN.md](../../research/research_design/POPULATION_AND_SAMPLING_DESIGN.md). Four operational ambiguities were resolved **before** viewing any outcome data:

1. **`H-CG-01` inferential granularity:** With `9` calendar months split `2` (`Feb–Mar`) vs. `7` (`Apr–Oct`), exact month-label permutation has a mathematical floor of `2 / C(9,2) = 0.0556 > 0.05`. Complete ISO weeks (`2026-W06..W13` vs. `2026-W14..W43`) are therefore fixed as the primary block-bootstrap/permutation inferential unit (`block_length = 2` weeks, `2,000` bootstrap resamples, `10,000` permutations), while monthly statistics and exact `C(9,2) = 36` results are reported alongside.
2. **`H-CG-02` community assignment:** Each account's `primary_community` is its modal posted `submolt_id` within `2026-02-01T00:00:00Z..2026-10-28T11:59:59Z` (tie-break: earliest `created_at_utc`, then lexicographic `submolt_id`), kept strictly separate from Layer 1/Layer 5 multi-community participation.
3. **`H-CG-03` survival time & censoring:** `bridge_persistence_months` = count of distinct active calendar months (`1..9`), right-censored if active in `2026-10`; tenure span `(last_month - first_month + 1)` added as companion sensitivity; Cox PH tested via scaled Schoenfeld residuals.
4. **`H-CG-04` transitions & null structure:** Pooled consecutive-month retention across `Feb→Mar` through `Sep→Oct` using simple directed non-self monthly snapshots tested against `NM-01` monthly degree-preserving rewiring, `NM-02` weight shuffle, and author-ID permutation negative control.

No preregistration blockers remain. All future modifications must be logged as timestamped post-freeze deviations.
