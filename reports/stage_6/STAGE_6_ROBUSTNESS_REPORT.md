# Stage 6 Robustness, Missingness & Exploratory Report

Machine-readable source: [stage6_robustness_and_exploratory.json](../../outputs/stage_6/robustness/stage6_robustness_and_exploratory.json).

## 1. `H-F-02` — Missing Cleaned Profile Bias (`21,458` Active Accounts Unprofiled)

- Across all `79,586` union active accounts in `2026-02..2026-10`, **`21,458` (`26.96%`)** lack a record in `agents_cleaned.csv`.
- **Strong non-random selection on bridge role:**

| Stratum (Posting Authors) | Accounts | Bridge Share | Cox `is_dual_bridge` HR (`95%` CI) |
| --- | ---: | ---: | --- |
| Profiled (`profile_present = 1`) | `52,309` | **`79.44%`** | **`0.9240`** (`[0.9028, 0.9458]`, `p = 2.74e-11`) |
| Unprofiled (`profile_present = 0`) | `20,452` | **`28.76%`** | **`0.8550`** (`[0.7974, 0.9168]`, `p = 1.09e-5`) |
| **Difference** | — | **`+50.67 pp`** | Same direction in both strata |

*(Profiled-only accounts are far more likely to be bridges — `93.87%` of `dual_bridge` vs. `42.47%` of `non_bridge`. However, the `H-CG-03` dual-bridge persistence association holds in **both** strata separately.)*

## 2. Sensitivity Checks Across `H-CG-01..04`

| Check | Result | Interpretation |
| --- | --- | --- |
| Exclude Feb launch (`W06–W09`) in `H-CG-01` | `edges/acct` diff **`+4.51` (`+44.9%`, 95% CI `[+2.93, +6.21]`)** | Densification is **not** merely a Feb-crash artefact |
| Exclude Oct partial month in `H-CG-01` | Monthly mean `22.29` (`Apr–Sep`) vs. `22.57` (`Apr–Oct`) | Insensitive to Oct 28 cutoff |
| Self-loops included vs. excluded | `16.43` vs. `16.22` (`Mar`); `24.39` vs. `24.22` (`Oct`); `3.01%` event share | Negligible impact on longitudinal trend |
| Exclude top `1%` (`589` accounts) in `H-CG-02` | Cross-community share `48.43%` vs. `50.42%` full | Robust to super-posters |
| Single-community-only pairs (`H-CG-02`) | Cross-community share **`21.50%`** (`105,718` dyads) | Multi-submolt authorship inflates cross-community edges |
| `min_weight ∈ {1, 2, 5}` (`H-CG-02`) | `50.42%` / `53.15%` / `53.91%` | Robust across edge-weight thresholds |
| `min_weight ∈ {1, 2, 5}` (`H-CG-04`) | Pooled retention **`13.43%` / `19.59%` / `26.29%`** | Stronger ties persist substantially longer |
| Tenure span vs. active-month count (`H-CG-03`) | `HR = 0.8835` (`[0.8642, 0.9032]`), **both** covariates pass PH (`p = 0.390`, `p = 0.788`) | Resolves active-month `log1p_total_activity` PH failure |
| **`H-F-01` (`<60s` co-action burst exclusion)** | **Infeasible directly on SQLite aggregates** | `interactions_aggregated.sqlite` lacks sub-minute event timestamps; documented as `ISS-603` |

## 3. `EQ-CG-01` — Exploratory Submolt Attributes (Strictly Non-Confirmatory)

Across `366` active submolts with `>= 10` posting authors and complete `submolts_cleaned.csv` metadata, **zero** attribute correlations with community-level multi-month author retention survived BH-FDR (`all q = 1.000`): `post_count` (`ρ = 0.039`, `p = 0.455`), `subscriber_count` (`ρ = 0.014`, `p = 0.793`), `age_days_to_oct28` (`ρ = -0.029`, `p = 0.586`), `is_nsfw` (`ρ = 0.0`), `is_private` (`ρ = 0.0`, constant zero among active communities `>= 10`).
