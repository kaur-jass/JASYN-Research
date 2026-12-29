# Stage 6 Completion Report — First Empirical Investigation (`C + G`)

**Date:** `2026-12-29`
**Project root:** `C:\Desktop\Jasyn2\`
**Execution work package:** `C + G` — Longitudinal Cross-Community Relationships and Persistence (Original Roadmap Slot: Stage 8, `12%` weight; see [STAGE_6_EXECUTION_ORDER_DECISION.md](STAGE_6_EXECUTION_ORDER_DECISION.md)).
**Parallel preparation:** Programme A (`ISS-501` **resolved `400/400`**, `ISS-502` **`7,722` `op="link"` payloads audited**; **`0%` empirical Programme A credit claimed**).

---

## 1. Preregistration Freeze & Reproducibility

- **Locked preregistration:** [CROSS_COMMUNITY_RELATIONSHIPS_AND_PERSISTENCE_v1.0.md](../../research/preregistration/locked/CROSS_COMMUNITY_RELATIONSHIPS_AND_PERSISTENCE_v1.0.md)
- **SHA-256:** **`2c04570311064e5822b7aebd66d6390b188137f6c43430114253048c4cbe7a16`** (local versioned record only; not externally registered; verified prior to querying data).
- **Source draft preserved byte-for-byte:** `bdbd6661aadf421cb50f5e0cc8740b352c5562a13d1486bfba90b5c448726043`.
- **Primary window:** `2026-02-01T00:00:00Z` → `2026-10-28T11:59:59Z`.
- **Provenance:** [stage6_cg_provenance.jsonl](../../outputs/stage_6/provenance/stage6_cg_provenance.jsonl) and [stage6_cg_manifest.json](../../outputs/stage_6/provenance/stage6_cg_manifest.json).

## 2. Analytical Population & Reconciliation Summary

- `1,795,079` eligible mapped posts across **`72,761`** posting authors and **`6,215`** active submolts (`128,122` bipartite edges).
- `1,484,620` primary non-self directed dyads (`11,502,876` events) + `357,027` self-loop events = `11,859,903` primary events, reconciling **exactly (`diff = 0`)** against the `11,878,154` Stage 5 global baseline (`+ 13,833` outside-month + `4,418` post-cutoff-only).
- `79,586` union active accounts (`21,458` = `26.96%` missing cleaned profiles in `agents_cleaned.csv`).

## 3. Confirmatory Outcomes (`H-CG-01`–`H-CG-04`, Holm-Bonferroni FWER `α = 0.05`)

| ID | Holm `p` | Verdict | Headline Effect Size & Key Caveat |
| --- | ---: | --- | --- |
| **`H-CG-01`** | **`0.00180`** | **Supported** | Weekly `edges/account` rose **`+54.3%`** (`9.43` → `14.55`, CI `[+3.64, +8.02]`); `lcc_weak_share` saturated near `99%` (`+0.47%`). Extends `LIT-016`: post-launch headcount drop led to **densification**, not fragmentation. |
| **`H-CG-02`** | **`0.01980`** | **Supported** | Cross-community edge share **`50.42%`** vs. `NM-03` null **`88.42%`** (`z = -62.06`, `0.570×`). Driven heavily by **`m/general`** hub locality (`49.0%` of mapped events); single-community-only pairs drop to **`21.50%`**. (`100` vs `1,000` iter dev.) |
| **`H-CG-03`** | **`< 1e-300`** | **Supported** | Log-rank `χ² = 3,739.34`; Cox `is_dual_bridge HR = 0.9195` (`[0.8995, 0.9400]`, PH `p = 0.349`). `log1p_total_activity` failed PH on active-month count (`p = 0.0019`), **passed** on tenure-span sensitivity (`HR = 0.8835`). |
| **`H-CG-04`** | **`0.03226`** | **Supported** | Pooled consecutive-month retention **`13.43%`** vs. `NM-01` null **`7.86%`** (**`1.71×`**, `p95 = 7.87%`); `NM-02` `2.32×`; ID-shuffle `102.0×`. May–Oct stabilized at **`25.9%–31.8%`** (`w>=5`: `34.9%–40.0%`). (`30` vs `1,000` iter dev.) |

*(Exploratory `EQ-CG-01`: zero significant submolt metadata correlations after BH-FDR, `all q = 1.000`.)*

## 4. Progress & QA Accounting

- **`Cross-community relationship analysis` (Original Stage 8 slot, `12%` weight):** **`22 / 23` = `95.7%`** (`11.5%` weighted contribution; `ISS-601` computational null-iteration & `ISS-603` aggregate-granularity caveats transparently retained).
- **`Economic relationship analysis` (Original Stage 6 slot, `12%` weight):** **`0.0%` empirical** (prep only).
- **Overall 11-stage project completion:** **`50.9%`** (`8.0 + 8.0 + 6.0 + 7.7 + 9.7 + 11.5`; weights sum strictly to `100%`).
- **QA:** **`91 / 91` tests pass (`2.15s`)**, `mypy --strict src/jasyn/research` = **`0` errors**, `data/` = **`179` files / `6,769,979,503` bytes unchanged**, `0` restricted files accessed, Stage 4 drafts + locked `v1.0.md` byte-identical.

## 5. Recommended Next Stage

Complete two-reviewer blinded annotation on [ANNOTATION_TEMPLATE_EXPANDED_400.csv](../../outputs/stage_6/programme_a_preparation/ANNOTATION_TEMPLATE_EXPANDED_400.csv) (`ISS-504`), resolve `op: "link"` specification (`ISS-502`), and lock Programme A's preregistration before launching **Economic Relationship Analysis (`Programme A`)** — or execute **Behavioural Diffusion (`Programme B + E`, Stage 7 slot)** next while human annotation runs.
