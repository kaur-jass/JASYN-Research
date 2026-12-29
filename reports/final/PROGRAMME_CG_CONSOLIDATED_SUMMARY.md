# Programme C + G Consolidated Summary — Longitudinal Cross-Community Relationships & Persistence

**Programme:** C + G (Original Stage 8 Roadmap Slot, `12%` weight; **executed first** per [STAGE_6_EXECUTION_ORDER_DECISION.md](../stage_6/STAGE_6_EXECUTION_ORDER_DECISION.md))  
**Observation Window:** `2026-02-01T00:00:00Z` through `2026-10-28T11:59:59Z`  
**Locked Preregistration:** [CROSS_COMMUNITY_RELATIONSHIPS_AND_PERSISTENCE_v1.0.md](../../research/preregistration/locked/CROSS_COMMUNITY_RELATIONSHIPS_AND_PERSISTENCE_v1.0.md) (`SHA-256: 2c04570311064e5822b7aebd66d6390b188137f6c43430114253048c4cbe7a16`)  
**Source Stage 6 & Closure Reports:** [STAGE_6_CROSS_COMMUNITY_RESULTS.md](../stage_6/STAGE_6_CROSS_COMMUNITY_RESULTS.md) | [STAGE_6_TEMPORAL_PERSISTENCE_REPORT.md](../stage_6/STAGE_6_TEMPORAL_PERSISTENCE_REPORT.md) | [STAGE_6_CLOSURE_COMPLETION_REPORT.md](../stage_6_closure/STAGE_6_CLOSURE_COMPLETION_REPORT.md)  

> **Evidentiary Boundaries:** Account-level structural patterns only. Interactions and bridge roles do **not** prove distinct human ownership, common ownership, trust, delegation, coordination, or causal influence.

---

## 1. Corpus & Five-Layer Reconciliation

- **Layer 1 (Author–Community Bipartite):** `72,761` posting authors, `6,215` active submolts, `128,122` unique edges (`21,240` / `29.19%` post in `>= 2` submolts; `submolts/author` Gini `0.366`; `authors/submolt` Gini `0.938`).
- **Layer 2 (Direct Account–Account Interactions):** `1,484,620` non-self directed dyads, `11,502,876` non-self events, `357,027` self-loop events (`3.01%`), `500,246` reciprocal dyads (`33.70%` reciprocity), account-event Gini **`0.944`** (top-1% share **`64.63%`**).
- **Layer 3 (Primary-Assigned Community Projection):** `1,343,366` mapped non-self dyads (`141,254` unmapped); `677,367` cross-community (**`50.42%`**; event-weighted `49.68%`). **`m/general → m/general` alone = `4,052,749` events (`49.0%` of mapped) and `646,830` dyads (`48.2%`).**
- **Layer 4 (Temporal Persistence):** `active_non_self_nodes` contracted from `38,866` (`Feb`) to `4,475` (`Jun`) and `6,701` (`Oct`), while `edges_per_active_account` rose `15.70` (`Feb`) → `27.42` (`Jul`) / `24.22` (`Oct`) and `lcc_strong_share` rose `43.0%` (`Feb`) → `55.8%–61.2%` (`Apr–Oct`).
- **Layer 5 (Shared-Author Overlap, Top 100 Submolts):** `4,805 / 4,950` pairs share `>= 1` account (`median Jaccard = 0.0142`).
- **Bridge typology (`72,761` posting authors):** `dual_bridge` `19,244`, `interaction_only` `26,197`, `shared_author_only` `1,996`, `non_bridge` `25,324` (`6,825` comment-only unmapped accounts excluded from typology).

---

## 2. Final Reassessed Confirmatory Verdicts (Full `1,000`-Iteration Holm Family)

| Hypothesis | Raw Input `p` | Updated Holm `p` | Final Outcome Label | Primary Estimate & Critical Qualification |
| --- | ---: | ---: | --- | --- |
| **`H-CG-01`** | `0.000600` *(Bonf-2 of `0.00030` & `0.00900`)* | **`0.001800`** | **Supported** | Weekly `edges/acct` `9.43 → 14.55` (`+54.3%`, 95% CI `[+3.64, +8.02]`; excl. Feb `+44.9%`). `lcc_weak` saturated near `99%` (`+0.47 pp`). |
| **`H-CG-02`** | `0.000999` (`NM-03`, `1,000` iter) | **`0.001998`** | **Supported with qualifications** | Cross-comm share **`50.42%`** vs. `NM-03` **`88.38% ± 0.57%`** (`z = -66.90`). **Driven by `m/general` hub gravity, NOT modular locality:** excl. `m/general` interactions = **`87.89%`** (re-anchored = **`91.68%`**; Louvain `Q: 0.0035 → 0.1089`, `NMI: 0.314 → 0.835`). |
| **`H-CG-03`** | `< 1e-300` | **`< 1e-300`** | **Supported with qualifications** | Account-level persistence across `8` Cox specs: **`HR = 0.8645–0.9212`** (every 95% CI `< 1.0`). Original active-month `log1p_act` PH failed (`p = 0.0019`), resolved under tenure-span (`p = 0.788`) and excl. top-1% (`p = 0.488`). Non-causal. |
| **`H-CG-04`** | `0.000999` (`NM-01`, `1,000` iter) | **`0.001998`** | **Supported with qualifications** | Pooled consecutive-month retention **`13.43%`** vs. `NM-01` **`7.57% ± 0.01%`** (`1.77×`; `NM-02` `2.32×` `w>=2`, `6.38×` `w>=5`; ID-shuffle `102×`). **Excl. top-1% activity drops `Sep→Oct` retention `26.58% → 9.92%` (`-62.7%`).** |

---

## 3. Closure QA Verification Highlights

- **`H-CG-01` reconciliation (`ISS-606`, RESOLVED):** Zero math error; `0.00030` is single-metric weekly `edges/acct` permutation `p`, while `0.00060` is the Bonferroni-2 co-primary combined `p` passed to Holm (`→ 0.00180`). See [H_CG_01_P_VALUE_RECONCILIATION_REPORT.md](../stage_6_closure/H_CG_01_P_VALUE_RECONCILIATION_REPORT.md).
- **C11 Null-Model Completion (`ISS-601`, RESOLVED):** Reference-validated C11 kernels (`null_model_kernels.c` → `.dll`) met 100% of preregistered targets: **`NM-01 = 1,000`** (`4 × 250`, pooled `R-hat = 0.9991`, `ESS = 582.8`, all `8` months `R-hat <= 1.0041`, `changed_frac >= 0.8275`), **`NM-02 = 500`**, **`NM-03 = 1,000`** (`4 × 250`, `R-hat = 1.0005`, `ESS = 965.0`, `changed_frac = 0.8181`). See [NULL_MODEL_COMPLETION_AND_MIXING_DIAGNOSTICS.md](../stage_6_closure/NULL_MODEL_COMPLETION_AND_MIXING_DIAGNOSTICS.md).
- **October 28 Cutoff Audit (`ISS-607`, RESOLVED):** Streamed all `9` comment archives (`1,144,662` threads) with **`event_diff = 0`** (`1,144,617` October events reconciled exactly). All unweighted Oct nodes (`6,701`), dyads (`162,312`), `edges/acct` (`24.2221`), `LCC` (`0.9955`), and `H-CG-04` (`w >= 1`, `13.4255%`) shifted by **`Δ = 0.0000`**. See [OCTOBER_28_CUTOFF_BOUNDARY_AUDIT.md](../stage_6_closure/OCTOBER_28_CUTOFF_BOUNDARY_AUDIT.md).
- **Missing-profile bias (`H-F-02`):** `21,458 / 79,586` (`26.96%`) active accounts lack cleaned profiles (`20,452 / 72,761` posting authors). Profiled vs. unprofiled posting authors differ starkly in bridge share (`79.44%` vs. `28.76%`), `dual_bridge` (`34.54%` vs. `5.76%`), and mean activity (`407.12` vs. `11.96`), though `H-CG-03` holds directionally in both strata (`HR = 0.9240` vs. `0.8550`).
- **Exploratory `EQ-CG-01`:** Zero submolt attributes (`post_count`, `subscriber_count`, `age_days_to_oct28`, `is_nsfw`, `is_private`) survived BH-FDR (`all q = 1.000`).
- **Stage 6 `ISS-603` follow-up (from Programme F):** Post-level `<60s` co-action scanning across `1,650,104` archived posts found only `965` episodes involving `1,299` posts (`0.0787%`), with `1.49%` exact / `1.54%` normalized duplication. Sub-minute interaction-edge timestamps remain absent from `interactions_aggregated.sqlite`.
- **Reconciliation with `LIT-016` (Sodano et al., *Frontiers in AI*, ending Mar 21, 2026):** Extending `7` months beyond `LIT-016` shows the initial post-launch contraction **consolidated into higher-density, higher-SCC-share interaction (`10–18.5` edges/account/wk, `54%–66%` SCC core)** rather than continuing to fragment.
