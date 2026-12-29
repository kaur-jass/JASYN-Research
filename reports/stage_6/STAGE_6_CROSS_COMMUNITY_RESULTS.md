# Stage 6 Cross-Community Results (`H-CG-01`, `H-CG-02`, and Five-Layer Structure)

**Locked Preregistration:** `v1.0.0` (`2c04570311064e5822b7aebd66d6390b188137f6c43430114253048c4cbe7a16`).
**Interpretation boundary:** Account-level structural patterns only — **no** claim of distinct human ownership, common ownership, coordination, trust, or causal influence.

## 1. Confirmatory Family Summary (Holm-Bonferroni FWER `α = 0.05`)

| Hypothesis | Raw `p` | Holm-Adjusted `p` | Verdict | Key Effect Size & 95% CI / Null Interval |
| --- | ---: | ---: | --- | --- |
| **`H-CG-01`** | `0.00060` | **`0.00180`** | **Supported** | Edges/account `+5.12` (`+54.3%`, 95% CI `[+3.64, +8.02]`); LCC_weak `+0.47 pp` (`+0.47%`) |
| **`H-CG-02`** | `0.00990` | **`0.01980`** | **Supported** | Cross-comm share **`50.42%`** vs. `NM-03` null **`88.42%`** (`[87.18%, 89.50%]`, `z = -62.06`, `0.570×`) |
| **`H-CG-03`** | `< 1e-300` | **`< 1e-300`** | **Supported*** | Dual vs. single log-rank `χ² = 3,739.34`; Cox `HR = 0.9195` (`[0.8995, 0.9400]`) |
| **`H-CG-04`** | `0.03226` | **`0.03226`** | **Supported** | Retention **`13.43%`** vs. `NM-01` null **`7.86%`** (`p95 = 7.87%`, **`1.71×`**) |

*\*`H-CG-03` Cox covariate `log1p_total_activity` violated PH on active-month count (`p = 0.0019`), while `is_dual_bridge` passed (`p = 0.349`). Both passed PH under tenure-span sensitivity (`HR = 0.8835`).*

## 2. Five Separated Network Representations (Direct Observations & Derived Metrics)

- **Layer 1 (Author–Community Bipartite):** `72,761` posting authors, `6,215` active submolts, `128,122` unique edges; `21,240` (`29.19%`) post in `>= 2` submolts; `submolts/author` Gini = `0.366`, top `1%` share = `11.02%`; `authors/submolt` Gini = **`0.938`**; max submolts by one account = `654`.
- **Layer 2 (Direct Account–Account Interactions):** `1,484,620` non-self directed dyads, `11,502,876` non-self events, `357,027` self-loop events (`3.01%`), `577,384` repeated dyads `>= 2`, `208,669` `>= 5`, edge reciprocity = **`33.70%`** (`500,246` reciprocal dyads), account-event Gini = **`0.944`**, top `1%` share = **`64.63%`**.
- **Layer 3 (Primary-Assigned Community Projection):** `1,343,366` mapped non-self dyads (`141,254` unmapped); **`677,367` cross-community (`50.42%`)**; event-weighted **`49.68%`** (`4,109,637 / 8,272,019`); `min_weight >= 2`: `53.15%`, `>= 5`: `53.91%`. **Dominant hub:** `m/general` → `m/general` alone accounts for **`4,052,749` events (`49.0%` of mapped events)** and **`646,830` dyads (`48.2%`)**.
- **Layer 4 (Temporal Persistence):** Monthly `active_non_self_nodes` dropped `38,866` (`Feb`) → `4,475` (`Jun`) → `6,701` (`Oct`), while `edges_per_active_account` **rose** `15.70` (`Feb`) / `16.22` (`Mar`) → `27.42` (`Jul`) / `24.22` (`Oct`), and `lcc_strong_share` rose `43.0%` (`Feb`) → `56.1%` (`Mar`) → `55.8%–61.2%` (`Apr–Oct`).
- **Layer 5 (Shared-Author Overlap, Top 100 Submolts):** `4,805 / 4,950` pairs share `>= 1` account (`median Jaccard = 0.0142`), topped by `general–introductions` (`4,066` shared, Jaccard `0.0778`) and `general–agents` (`3,782` shared, Jaccard `0.0769`, `685,616` undirected interaction events).

## 3. Shared-Author vs. Interaction-Linked Interpretation (`H-CG-02`)

1. **Lower than bipartite null (strong locality):** Observed cross-community edge share (`50.42%`) is **dramatically below** the `NM-03` bipartite-preserving null (`88.42%`, `z = -62.06`, `0.570×`). Accounts interact predominantly within the same primary community — heavily driven by `m/general` hub concentration.
2. **Multi-submolt authorship inflates apparent cross-community edges:** Restricting strictly to **single-community-only pairs** (`105,718` dyads, `7.87%` of mapped) cuts cross-community share from **`50.42%` to `21.50%`**. Excluding top `1%` accounts (`589` nodes) leaves cross-community share near-stable (`48.43%`).
3. **Louvain consensus (`top 100` submolts, `5` seeds):** Low modularity (`Q_mean = 0.00347`, range `[0.00111, 0.00682]`) and **low partition stability** (`NMI mean = 0.314`, min `0.113`, max `1.000`), consistent with a **hub-and-spoke star centered on `m/general`** rather than separable modular cliques.

## 4. Comparison with Stage 3 Prior Work

- **Vs. `LIT-016` (Sodano et al., *Frontiers in AI*, ending Mar 21, 2026):** `LIT-016` captured the launch-spike crash (`W06` `28,950` nodes → `W07` `4.24` edges/account). Extending 7 months shows **headcount contraction stabilized into higher-density, higher-SCC-share consolidation** (`10–18.5` edges/account/wk, `54%–66%` SCC core), not continued fragmentation.
- **Vs. `LIT-012` (Goyal et al., `arXiv:2603.16128`):** Confirms substantial multi-submolt account overlap (`29.2%` of posting accounts; `4,805 / 4,950` top-100 pairs overlap) and shows why separating shared-author overlap from direct interaction cuts cross-community share dramatically (`50.42%` overall vs. `21.50%` single-community-only).
