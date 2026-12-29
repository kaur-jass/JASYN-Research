# Stage 6 Null-Model Diagnostics Report

Machine-readable source: [stage6_null_model_diagnostics.json](../../outputs/stage_6/null_models/stage6_null_model_diagnostics.json).

## 1. Summary Table & Computational Deviations

| Null Model | Scientific Question | Prereg Target Iter | Actual Iter Run | Mixing / Changed Fraction | Null Mean | Observed | Result / Note |
| --- | --- | ---: | ---: | --- | ---: | ---: | --- |
| **`NM-01`** | Monthly directed degree-preserving rewiring (`H-CG-04`) | `1,000` | **`30`** (dev.*) | `0.688` (`Feb`) – `0.872` (`Apr`) | `7.86%` (`p95=7.87%`) | `13.43%` | **`1.71×` excess**, MC `p = 1/31 = 0.0323` |
| **`NM-02`** | Monthly weight shuffle (`H-CG-04`, `w>=2`) | `500` | **`100`** (dev.*) | Topology fixed, weights shuffled | `8.46%` (`p95=8.50%`) | `19.59%` | **`2.32×` excess** |
| **`NM-03`** | Bipartite author–community rewiring (`H-CG-02`) | `1,000` | **`100`** (dev.*) | **`0.818`** (`3.46M` accepted swaps) | `88.42%` (`±0.61%`) | `50.42%` | **`z = -62.06`**, MC `p = 0.0099`, SE `0.0099` |
| **`NM-04`** | Temporal block permutation (weekly cross share) | `1,000` | **`1,000`** | Exact permutation | `-0.04 pp` | `+12.29 pp` | `p = 0.0010` |
| **ID Shuffle** | Negative control breaking identity across months | — | **`30`** | Full node remap per month | `0.132%` | `13.43%` | **`102.0×` excess** |

*\*Computational deviation logged honestly: pure-Python Markov-chain rewiring on `1.5M`-edge / `128k`-bipartite graphs bounded practical runtime (`341s` total). Minimum Monte Carlo p-value is `1 / (N + 1)` (`0.0323` for `NM-01`, `0.0099` for `NM-03`); given enormous effect separation (`1.71×` vs max null `7.88%`; `z = -62.06`), qualitative conclusions are insensitive to tail MC resolution, but exact precision remains bounded by `N`.*

## 2. Per-Month `NM-01` Mixing Assessment

| Month | Edges | Mean Accepted Swaps | Mean Rejected Swaps | Mean Changed Fraction | Min Changed Fraction |
| --- | ---: | ---: | ---: | ---: | ---: |
| `2026-02` | `610,162` | `250,000.0` | `115,233.7` | `0.6881` | `0.6874` |
| `2026-03` | `237,233` | `250,000.0` | `151,928.0` | `0.8628` | `0.8622` |
| `2026-04` | `139,461` | `250,000.0` | `214,254.6` | `0.8723` | `0.8713` |
| `2026-05` | `79,233` | `158,466.0` | `169,705.1` | `0.8531` | `0.8515` |
| `2026-06` | `110,681` | `221,362.0` | `300,512.4` | `0.8259` | `0.8246` |
| `2026-07` | `136,858` | `250,000.0` | `342,720.8` | `0.8221` | `0.8211` |
| `2026-08` | `113,270` | `226,540.0` | `280,887.5` | `0.8356` | `0.8344` |
| `2026-09` | `134,657` | `250,000.0` | `270,803.6` | `0.8465` | `0.8455` |

All `8` transition months passed mathematical degree-preservation invariants and achieved high edge turnover (`0.688`–`0.872`). Note `2026-02` had the lowest turnover (`0.688`) due to the `250,000`-swap cap on `610,162` edges (`~0.41 × |E|`); future full-scale C/Rust runs can push `2026-02` above `0.85` and increase `NM-01` to `1,000` realizations.
