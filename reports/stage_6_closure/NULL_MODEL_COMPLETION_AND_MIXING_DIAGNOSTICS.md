# Null-Model Completion and Mixing Diagnostics (`ISS-601` — **RESOLVED**)

Machine-readable source: [null_models_completed_1000.json](../../outputs/stage_6_closure/null_models/null_models_completed_1000.json).
Compiled kernel: `src/jasyn/research/native/null_model_kernels.c` (`gcc -O3 -shared`, SHA-256 `23618865...9880`) → `null_model_kernels.dll` (SHA-256 `84543c09...cbe4`), validated against pure-Python `NM-01` reference (`test_c11_nm01_equivalence_and_invariants_vs_python_reference`).

## 1. Preregistered Target Completion Summary

| Model | Stage 6 Run | Target | **Closure Run** | Target Met? | Draw Type | Elapsed | Null Mean (`± SD`) | Observed | Ratio / `z` | MC `p` (SE) |
| --- | ---: | ---: | ---: | --- | --- | ---: | --- | ---: | --- | --- |
| **`NM-01`** | `30` | `1,000` | **`1,000`** | **YES (`4 × 250`)** | MCMC rewiring | `107.14s` | `0.07568 ± 0.00012` | `0.13425` | **`1.774×`** | **`0.000999`** (`0.000999`) |
| **`NM-02`** (`w>=2`) | `100` | `500` | **`500`** | **YES** | Indep. perm. | `599.65s` | `0.08454 ± 0.00030` | `0.19595` | **`2.318×`** | **`0.001996`** |
| **`NM-02`** (`w>=5`) | — | `500` | **`500`** | **YES** | Indep. perm. | (shared) | `0.04122 ± 0.00044` | `0.26293` | **`6.379×`** | **`0.001996`** |
| **`NM-03`** | `100` | `1,000` | **`1,000`** | **YES (`4 × 250`)** | MCMC rewiring | `6.38s` | `0.88381 ± 0.00567` | `0.50423` | **`z = -66.90`** | **`0.000999`** (`0.000999`) |
| **`NM-04`** | `1,000` | `1,000` | `1,000` (Stage 6) | **YES** | Indep. perm. | Stage 6 | `-0.04 pp` | `+12.29 pp` | — | `0.00100` |

## 2. MCMC Convergence & Mixing Diagnostics (Applicable to `NM-01` & `NM-03`)

*(Note: `NM-02` and `NM-04` are independent random permutations, NOT Markov chains; chain `R-hat` / autocorrelation diagnostics are therefore inapplicable to them.)*

- **`NM-03` (`4` independent chains × `250`, burn-in `640,610`, thin `64,061`, `66.62M` accepted swaps, acceptance `46.5%`):**
  - `Gelman-Rubin R-hat`: **`1.000499`** | `mean lag-1 autocorr`: **`0.0178`** | `AR(1) ESS`: **`965.0 / 1,000`**
  - Split-half mean stability: `0.88372` vs. `0.88390` (`diff = 0.00017`) | `changed_fraction` mean **`0.8181`** (min `0.8163`).
- **`NM-01` pooled (`4` independent chains × `250` per month):**
  - `Gelman-Rubin R-hat`: **`0.999143`** | `mean lag-1 autocorr`: **`0.2636`** | `AR(1) ESS`: **`582.8 / 1,000`**
  - Split-half mean stability: `0.075673` vs. `0.075688` (`diff = 1.58e-5`).

### Per-Month `NM-01` Diagnostics

| Month | Edges | Acceptance Rate | Mean Changed Frac (Min) | Null Mean | `R-hat` | `ESS` | Lag-1 AC |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `2026-02` | `610,162` | `66.9%` | **`0.9286`** (`0.9275`) | `0.00399` | `1.0038` | `565.9` | `0.277` |
| `2026-03` | `237,233` | `61.3%` | **`0.9110`** (`0.9095`) | `0.05257` | `1.0022` | `523.6` | `0.313` |
| `2026-04` | `139,461` | `53.4%` | `0.8820` (`0.8804`) | `0.07108` | `0.9992` | `530.1` | `0.307` |
| `2026-05` | `79,233` | `47.9%` | `0.8596` (`0.8571`) | `0.15914` | `1.0005` | `537.0` | `0.301` |
| `2026-06` | `110,681` | `42.1%` | `0.8319` (`0.8300`) | `0.19430` | `1.0041` | `589.4` | `0.258` |
| `2026-07` | `136,858` | `41.9%` | `0.8296` (`0.8275`) | `0.15468` | `0.9996` | `511.7` | `0.323` |
| `2026-08` | `113,270` | `44.3%` | `0.8417` (`0.8399`) | `0.15821` | `1.0018` | `530.7` | `0.307` |
| `2026-09` | `134,657` | `47.8%` | `0.8546` (`0.8531`) | `0.14969` | `1.0001` | `601.1` | `0.249` |

All `8` months exhibit `R-hat <= 1.0041`, `ESS >= 511.7`, and `changed_fraction >= 0.8275` (fixing Stage 6's `Feb` `0.688` mixing cap!).

## 3. Updated Holm-Bonferroni Family (Full `1,000`-Iteration Nulls)

| Rank | Hypothesis | Raw Input `p` | Multiplier | Updated Holm `p` | Original Stage 6 Holm `p` |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | `H-CG-03` | `0.000000` | `× 4` | **`0.000000`** | `0.000000` |
| 2 | `H-CG-01` | `0.000600` (Bonf-2) | `× 3` | **`0.001800`** | `0.001800` |
| 3 | `H-CG-02` | `0.000999` (`1/1,001`) | `× 2` | **`0.001998`** | `0.019802` |
| 4 | `H-CG-04` | `0.000999` (`1/1,001`) | `× 1` | **`0.001998`** *(step-down)* | `0.032258` |

*(Wait: note that `NM-01` `ESS = 582.8` and `NM-03` `ESS = 965.0` confirm well-mixed chains; empirical p-values remain bounded by `1/(N+1)` rather than claiming asymptotic exactness.)*
