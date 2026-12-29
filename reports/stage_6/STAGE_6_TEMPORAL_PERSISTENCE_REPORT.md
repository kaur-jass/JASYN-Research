# Stage 6 Temporal Persistence & Survival Report (`H-CG-01`, `H-CG-03`, `H-CG-04`)

Sources: [h_cg_01_results.json](../../outputs/stage_6/temporal_persistence/h_cg_01_results.json), [h_cg_03_results.json](../../outputs/stage_6/temporal_persistence/h_cg_03_results.json), [h_cg_04_results.json](../../outputs/stage_6/temporal_persistence/h_cg_04_results.json), [monthly_network_metrics.csv](../../outputs/stage_6/temporal_persistence/monthly_network_metrics.csv), [consecutive_month_dyad_retention.csv](../../outputs/stage_6/temporal_persistence/consecutive_month_dyad_retention.csv).

## 1. `H-CG-01` — Weekly & Monthly Consolidation

- **Primary weekly `edges_per_active_account` (`W06–W13` vs. `W14–W43`):** `9.43` → `14.55` (`+5.12`, **`+54.3%`**, 95% block-bootstrap CI `[+3.64, +8.02]`, permutation `p = 0.00030`). Excl. Feb launch weeks (`W06–W09`): `10.04` → `14.55` (`+4.51`, `+44.9%`, 95% CI `[+2.93, +6.21]`).
- **Primary weekly `lcc_weak_share`:** `98.82%` → `99.28%` (`+0.47 pp`, **`+0.47%` relative**, 95% CI `[+0.17 pp, +1.04 pp]`, `p = 0.00900`). Saturated near ceiling; **not** substantively large.
- **Monthly means & exact `C(9,2) = 36` check:** `edges_per_active_account` `15.96` (`Feb–Mar`) → `22.57` (`Apr–Oct`, exact `p = 0.0278`; excl. Oct: `22.29`). `lcc_weak_share` `99.66%` → `99.49%` (exact `p = 0.1667`).
- **Strong core (companion descriptive):** `lcc_strong_share` rose from `43.0%` (`Feb`) → `56.1%` (`Mar`) → `55.7%–61.2%` (`Apr–Oct`).

## 2. `H-CG-03` — Bridge Survival & Right-Censoring (`Oct 28, 2026`)

| Bridge Type | Accounts | Exited (before Oct) | Right-Censored (active in Oct) | Mean Active Months | Profile Present |
| --- | ---: | ---: | ---: | ---: | ---: |
| `dual_bridge` | `19,244` | `15,708` | `3,536` (`18.4%`) | `2.18` | `93.87%` |
| `interaction_only` | `26,197` | `23,945` | `2,252` (`8.6%`) | `1.37` | `85.01%` |
| `shared_author_only` | `1,996` | `1,986` | `10` (`0.5%`) | `1.15` | `61.12%` |
| `non_bridge` | `25,324` | `25,204` | `120` (`0.5%`) | `1.03` | `42.47%` |

*(Unmapped comment-only accounts excluded from posted-submolt typology: `6,825`.)*
- **Log-rank tests:** `dual_bridge` vs. pooled single-layer `χ² = 3,739.34` (`p < 1e-300`); vs. `interaction_only` `χ² = 3,321.81` (`p < 1e-300`); vs. `shared_author_only` `χ² = 1,248.75` (`p = 1.55e-273`). Note median survival is `1.0` month for all groups because of steep single-month turnover, while KM survival diverges sharply from month `2` onward (`dual_bridge`: `49.7%` survive past mo `1`, `11.2%` survive to mo `8–9`, vs. `interaction_only` `23.4%` → `2.8%` and `shared_author_only` `13.2%` → `0.0%`).
- **Cox PH (active months, `n = 47,437`, `41,639` exits, `5,798` censored):**
  - `is_dual_bridge`: **`HR = 0.9195`** (95% CI `[0.8995, 0.9400]`, `z = -7.46`, `p = 8.63e-14`), Schoenfeld PH **`p = 0.349` (PASS)**.
  - `log1p_total_activity`: `HR = 0.7660` (`[0.7605, 0.7715]`, `z = -72.66`), Schoenfeld PH **`p = 0.0019` (FAIL — non-proportional activity effect across time)**.
- **Tenure-span sensitivity (`last_month - first_month + 1`):** Both covariates **PASS** PH (`is_dual_bridge` `p = 0.390`, `log1p_total_activity` `p = 0.788`), yielding **`is_dual_bridge HR = 0.8835`** (95% CI `[0.8642, 0.9032]`, `z = -10.99`, `p = 4.38e-28`).

## 3. `H-CG-04` — Consecutive-Month Dyadic Retention

| Transition | Dyads (`w>=1`) | Retained (`w>=1`) | Rate (`w>=1`) | Rate (`w>=2`) | Rate (`w>=5`) |
| --- | ---: | ---: | ---: | ---: | ---: |
| `2026-02 → 2026-03` | `610,162` | `9,182` | `1.50%` | `1.66%` | `1.46%` |
| `2026-03 → 2026-04` | `237,233` | `23,371` | `9.85%` | `12.23%` | `14.84%` |
| `2026-04 → 2026-05` | `139,461` | `18,598` | `13.34%` | `17.51%` | `21.94%` |
| `2026-05 → 2026-06` | `79,233` | `22,045` | `27.82%` | `32.78%` | `36.78%` |
| `2026-06 → 2026-07` | `110,681` | `35,156` | `31.76%` | `35.74%` | `40.01%` |
| `2026-07 → 2026-08` | `136,858` | `35,411` | `25.87%` | `29.61%` | `34.89%` |
| `2026-08 → 2026-09` | `113,270` | `30,491` | `26.92%` | `31.03%` | `36.28%` |
| `2026-09 → 2026-10` | `134,657` | `35,392` | `26.28%` | `30.52%` | `37.58%` |
| **Pooled (`8` trans.)** | **`1,561,555`** | **`209,646`** | **`13.43%`** | **`19.59%`** | **`26.29%`** |

- **`NM-01` null mean:** **`7.86%`** (`p95 = 7.87%`, **`1.71×` excess**, one-sided MC `p = 0.0323`).
- **`NM-02` weight shuffle (`w>=2`):** **`8.46%`** (`p95 = 8.50%`, **`2.32×` excess**).
- **Author-ID shuffle negative control:** **`0.132%`** (**`102.0×` excess**).
- **Caveat:** Pooled rate is heavily depressed by `Feb→Mar` launch churn (`1.50%`); from `May→Oct`, dyadic retention stabilized at `25.9%–31.8%` (`34.9%–40.0%` for `w>=5`). Retention does **not** prove social trust or absence of automated cron loops.
