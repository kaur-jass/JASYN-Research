# Cox Proportional Hazards Reassessment (`ISS-602`)

Machine-readable source: [cox_ph_reassessment.json](../../outputs/stage_6_closure/survival_diagnostics/cox_ph_reassessment.json).

## 1. Unit-of-Analysis Clarification

All models below estimate **account-level activity persistence across calendar months (`1..9`, right-censored at `2026-10`)** — **NOT** individual dyadic edge survival. All statements describe **non-causal structural associations**, not causal effects of bridge role.

## 2. Primary Model vs. Supplementary Diagnostics (`n = 47,437`, `41,639` Exits, `5,798` Censored)

| Model Specification | `n` | `is_dual_bridge` HR (`95%` CI) | `p`-value | `dual` PH Test `p` | `log1p_act` PH Test `p` |
| --- | ---: | --- | ---: | ---: | ---: |
| **Original preregistered** (active months) | `47,437` | **`0.9195`** (`[0.8995, 0.9400]`) | `8.63e-14` | `0.349` (PASS) | **`0.0019` (FAIL)** |
| Tenure-span (`last - first + 1`) | `47,437` | **`0.8835`** (`[0.8642, 0.9032]`) | `4.38e-28` | `0.390` (PASS) | `0.788` (PASS) |
| Activity-quartile stratified (`4` strata) | `47,437` | **`0.8645`** (`[0.8456, 0.8838]`) | `4.28e-38` | N/A (stratified) | Removed by stratum |
| Activity-quartile × profile (`8` strata) | `47,437` | **`0.8651`** (`[0.8462, 0.8845]`) | `1.33e-37` | N/A (stratified) | Removed by stratum |
| Landmark early (`t <= 2`, censored at `2`) | `47,437` | **`0.9098`** (`[0.8888, 0.9312]`) | `1.91e-15` | `n_t = 2` (N/A) | `n_t = 2` (N/A) |
| Landmark late (`t >= 3`, re-zeroed) | `6,806` | **`0.9078`** (`[0.8475, 0.9724]`) | `0.00579` | `0.798` (PASS) | **`0.0162` (FAIL)** |
| **Excl. top `1%` activity (`> 5,978.5` ev.)** | `46,962` | **`0.9112`** (`[0.8913, 0.9316]`) | `1.57e-16` | **`0.531` (PASS)** | **`0.488` (PASS)** |
| Excl. extreme multi-submolt (`>= 10`) | `46,635` | **`0.9212`** (`[0.9011, 0.9417]`) | `2.76e-13` | `0.177` (PASS) | **`0.0010` (FAIL)** |

*(Activity quartiles: `Q25 = 8.0`, `Q50 = 20.0`, `Q75 = 81.0`, `P99 = 5,978.5` total events.)*

## 3. Assessment

1. **Cause of original PH violation identified:** The non-proportional hazard for `log1p_total_activity` (`p = 0.0019`) is driven primarily by the **top `1%` hyper-active tail** (`> 5,978.5` events) and discrete **active-month gaps** — excluding the top `1%` resolves the PH failure **on the exact active-month time scale** (`log1p_act` PH `p = 0.488`).
2. **Directional and magnitude stability:** Across all `8` specifications, `is_dual_bridge` maintains a remarkably narrow, consistent lower exit hazard (**`HR = 0.8645` to `0.9212`**, every `95%` CI wholly below `1.0`).
3. **Final disposition (`ISS-602`):** **QUALIFIED / RESOLVED BY SUPPLEMENTARY DIAGNOSTICS.** Original preregistered active-month Cox model retains its flagged `log1p_total_activity` PH violation; report it alongside the activity-quartile stratified and tenure-span models in any manuscript.
4. **Remaining uncertainty:** Discrete monthly time resolution, unmeasured account ownership / automation (`cron` heartbeats), and non-random October censoring cannot be removed by Cox specification changes.
