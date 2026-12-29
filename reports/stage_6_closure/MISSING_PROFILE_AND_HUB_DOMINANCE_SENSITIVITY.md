# Missing-Profile & `m/general` Hub-Dominance Sensitivity Report

Machine-readable source: [missing_profile_and_hub_sensitivity.json](../../outputs/stage_6_closure/robustness_sensitivity/missing_profile_and_hub_sensitivity.json).

## 1. Expanded Missing-Profile Comparison (`profile_present_flag`)

Across `72,761` posting authors (`2026-02..2026-10`), `20,452` (`28.11%`) lack a cleaned record in `agents_cleaned.csv` (`21,458 / 79,586 = 26.96%` across union active accounts). **Missingness is severely non-random across every behavioral dimension:**

| Metric | Profiled (`52,309`) | Unprofiled (`20,452`) | Difference / Ratio |
| --- | ---: | ---: | --- |
| Bridge share (`any bridge`) | `79.44%` | `28.76%` | **`+50.67 pp`** |
| `dual_bridge` share | `34.54%` | `5.76%` | **`+28.77 pp` (`6.0×`)** |
| `interaction_only` share | `42.57%` | `19.21%` | `+23.37 pp` |
| `shared_author_only` share | `2.33%` | `3.79%` | `-1.46 pp` |
| `non_bridge` share | `20.56%` | `71.24%` | `-50.67 pp` |
| Activity median / mean / `p90` | `15` / `407.12` / `420` | `5` / `11.96` / `31` | **`34.0×` mean** |
| Mean submolts posted (`>= 2` share) | `2.01` (`36.87%`) | `1.13` (`9.56%`) | **`3.9×` multi-submolt** |
| Mean active months (`>= 2` share) | `1.61` (`26.51%`) | `1.07` (`5.51%`) | **`4.8×` multi-month** |

*(Observed differences reflect strong correlation between profile presence and activity/persistence; they do **not** prove why profiles are missing — e.g., collection timing vs. account deletion. `H-CG-03` dual-bridge persistence holds inside both strata separately.)*

## 2. `m/general` Hub-Dominance & Concentration Regimes (**MAJOR INTERPRETIVE FINDING**)

| Regime | Nodes | Mapped Dyads | `edges/acct` | Mapped Events | Cross-Comm Edge Share | Reciprocity | `Sep→Oct` Ret. | Louvain `Q` (mean) | Louvain `NMI` (mean) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Full network** | `51,815` | `1,343,366` | `25.93` | `8,272,019` | **`50.42%`** | `33.38%` | **`26.58%`** | `0.00347` | `0.314` |
| **Excl. `m/general` interactions** | `13,689` | `158,346` | `11.57` | `805,467` | **`87.89%`** | `42.26%` | `22.66%` | **`0.10891`** | **`0.835`** |
| **Re-anchor excl. `m/general` posts** | `26,627` | `797,658` | `29.96` | `5,188,182` | **`91.68%`** | `36.15%` | `26.54%` | `0.02336` | `0.633` |
| **Excl. top `1%` activity accounts** | `43,477` | `641,709` | `14.76` | `1,113,959` | `48.43%` | `25.58%` | **`9.92%`** | `0.01932` | `0.900` |
| Excl. multi-submolt `>= 10` | `49,875` | `973,664` | `19.52` | `5,001,899` | `46.36%` | `30.99%` | `24.18%` | `0.00757` | `0.388` |
| Communities `>= 10` posters | `49,730` | `1,247,865` | `25.09` | `7,634,577` | `46.64%` | `33.31%` | `26.63%` | — | — |
| Communities `>= 50` posters | `48,769` | `1,207,229` | `24.75` | `7,372,795` | `44.86%` | `33.55%` | `26.74%` | — | — |

## 3. Critical Scientific Reassessment

1. **`H-CG-02` MUST be qualified as `m/general` hub-gravity, NOT broad modular locality:** Removing `m/general` interactions shifts cross-community share from **`50.42%` to `87.89%`** (`91.68%` when re-anchoring posts without `m/general`) — virtually indistinguishable from `NM-03`'s `88.42%` bipartite null! Even after removing `m/general`, Louvain modularity remains weak (`Q = 0.109`), confirming MoltBook does **not** partition into insular modular communities.
2. **`H-CG-04` late-period retention is heavily hub-concentrated:** Excluding the **top `1%` highest-activity accounts** collapses `Sep→Oct` dyadic retention from **`26.58%` to `9.92%` (`-62.7%` relative)** and drops mapped events by **`86.5%`**.
3. **Bridge distinctions remain strictly preserved:** `shared_author_only` (`1,996`), `interaction_only` (`26,197`), `dual_bridge` (`19,244`), and `non_bridge` (`25,324`) remain separated; none imply common ownership, trust, or deliberate coordination.
