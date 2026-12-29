# `H-CG-01` P-Value Reconciliation Report

**Filename note:** Clean underscore filename (`H_CG_01_P_VALUE_RECONCILIATION_REPORT.md`) used in place of whitespace in §12.
**Machine-readable source:** [h_cg_01_p_value_reconciliation.json](../../outputs/stage_6_closure/reconciliation/h_cg_01_p_value_reconciliation.json).
**Finding:** **ZERO mathematical error occurred.** The two reported values (`0.00030` vs. `0.00060`) represent **different stages** of the exact calculation (single-metric permutation `p` vs. internal Bonferroni-2 combined co-primary `p`). The Stage 6 defect was **ambiguous prose labeling** in `STAGE_6_CROSS_COMMUNITY_RESULTS.md` and `STAGE_6_COMPLETION_REPORT.md`.

## Reconciliation Table

| Field | Single-Metric Result A (`edges/account`) | Single-Metric Result B (`lcc_weak_share`) | Combined `H-CG-01` Entry Passed to Holm | Monthly Exact Sensitivity (`edges/account`) | Monthly Exact Sensitivity (`lcc_weak_share`) |
| --- | --- | --- | --- | --- | --- |
| **Hypothesis** | `H-CG-01` | `H-CG-01` | **`H-CG-01`** | `H-CG-01` (desc/sens) | `H-CG-01` (desc/sens) |
| **Analysis** | Weekly `W06–W13` vs. `W14–W43` | Weekly `W06–W13` vs. `W14–W43` | Co-primary family cap | Monthly `Feb–Mar` vs. `Apr–Oct` | Monthly `Feb–Mar` vs. `Apr–Oct` |
| **Test** | Two-sided MC permutation | Two-sided MC permutation | Internal Bonferroni `× 2` | Exact `C(9,2) = 36` perm. | Exact `C(9,2) = 36` perm. |
| **Null hypothesis** | `μ(W14–43) - μ(W06–13) = 0` | `μ(W14–43) - μ(W06–13) = 0` | Both metrics null | `μ(Apr–Oct) - μ(Feb–Mar) = 0` | `μ(Apr–Oct) - μ(Feb–Mar) = 0` |
| **Alternative** | Two-sided (`≠ 0`) | Two-sided (`≠ 0`) | Two-sided | Two-sided (`≠ 0`) | Two-sided (`≠ 0`) |
| **Iterations** | `10,000` (`exceed = 2`) | `10,000` (`exceed = 89`) | N/A (`min(1, 2·min(p_A, p_B))`) | `36` exact (`exceed = 1`) | `36` exact (`exceed = 6`) |
| **Seed** | `6102` | `6104` | Deterministic formula | Exact (no RNG) | Exact (no RNG) |
| **Raw p-value** | **`0.00029997`** (`0.00030`) | **`0.00899910`** (`0.00900`) | **`0.00059994`** (`0.00060`) | `0.02777778` | `0.16666667` |
| **Holm input** | Not directly entered | Not directly entered | **`0.00059994`** | Sensitivity only | Sensitivity only |
| **Holm-adjusted p** | — | — | **`0.00179982`** (`0.00180`, rank `2/4`, `× 3`) | — | — |
| **Report location** | `STAGE_6_TEMPORAL_PERSISTENCE_REPORT.md` | `STAGE_6_TEMPORAL_PERSISTENCE_REPORT.md` | `STAGE_6_CROSS_COMMUNITY_RESULTS.md`, `STAGE_6_COMPLETION_REPORT.md` | `STAGE_6_TEMPORAL_PERSISTENCE_REPORT.md` | `STAGE_6_TEMPORAL_PERSISTENCE_REPORT.md` |

## Independent Holm-Bonferroni Reproduction (Original Stage 6 Family)

| Rank | Hypothesis | Raw Input `p` | Step Multiplier | Holm-Adjusted `p` | Matches Stage 6? |
| ---: | --- | ---: | ---: | ---: | --- |
| 1 | `H-CG-03` | `0.00000000` | `× 4` | `0.00000000` | **EXACT** |
| 2 | **`H-CG-01`** | **`0.00059994`** | **`× 3`** | **`0.00179982`** | **EXACT** |
| 3 | `H-CG-02` | `0.00990099` | `× 2` | `0.01980198` | **EXACT** |
| 4 | `H-CG-04` | `0.03225806` | `× 1` | `0.03225806` | **EXACT** |

*(Updated Holm-Bonferroni table incorporating `1,000`-iteration `NM-01`/`NM-03` is reported in `NULL_MODEL_COMPLETION_AND_MIXING_DIAGNOSTICS.md` and `STAGE_6_CLOSURE_COMPLETION_REPORT.md`. Regression test `test_h_cg_01_bonferroni2_and_holm_reconciliation` guards against recurrence.)*
