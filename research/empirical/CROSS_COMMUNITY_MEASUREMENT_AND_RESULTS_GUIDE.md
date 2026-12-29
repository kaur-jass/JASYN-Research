# Cross-Community Measurement and Results Guide (`C + G`)

Guide to interpreting machine-readable outputs under `outputs/stage_6/` without exceeding what observational account-level data can establish.

## 1. Output Directory Map

- `outputs/stage_6/diagnostics/data_validation_summary.json` — Reconciliation of `jasyn_catalog.sqlite`, `interactions_aggregated.sqlite`, Stage 5 baseline, boundary-spanning rows, missing IDs, and missing profiles.
- `outputs/stage_6/cross_community/` — Descriptive layer summaries, Layer 3 top-500 community interactions CSV, Layer 5 top-100 shared-author overlap CSV, `H-CG-02` results, and `h_cg_01_02_03_04_outcomes.json`.
- `outputs/stage_6/temporal_persistence/` — Monthly and weekly metrics CSVs, consecutive-month retention CSV, bridge-type summary CSV, and `H-CG-01`/`H-CG-03`/`H-CG-04` JSON results.
- `outputs/stage_6/null_models/stage6_null_model_diagnostics.json` — Mixing diagnostics (`accepted`, `rejected`, `changed_fraction`), null means, CIs, and p-values for `NM-01`–`NM-04` and author-ID shuffle.
- `outputs/stage_6/robustness/stage6_robustness_and_exploratory.json` — `H-F-02` missing-profile bias check, `H-F-01` timestamp-granularity note, and `EQ-CG-01` exploratory submolt correlates.
- `outputs/stage_6/provenance/` — Append-only provenance JSONL and run manifest.

## 2. Five-Level Interpretation Discipline

When reporting any finding from `outputs/stage_6/`, separate:
1. **Direct observation:** Exact SQLite/CSV counts within `2026-02-01..2026-10-28T11:59:59Z`.
2. **Derived measurement:** Ratios, shares, Gini, connected-component shares, active-month counts.
3. **Statistical inference:** Effect sizes, 95% bootstrap/Cox CIs, permutation/null z-scores, Holm-adjusted p-values, PH-test diagnostics.
4. **Interpretation:** Account-level structural patterns consistent with recurring or transient ties.
5. **Unsupported speculation (PROHIBITED):** Claims of distinct human identity, common ownership, deliberate coordination, trust, delegation, commercial settlement, or causal influence.

## 3. Reading Key Caveats

- **Right-censoring at `2026-10-28T11:59:59Z`:** Accounts/edges active in `2026-10` are censored (`exit_observed = 0`), **not** terminated.
- **Boundary-spanning rows:** `monthly_edges` rows with `first_ts <= 2026-10-28T11:59:59Z` and `last_ts > 2026-10-28T11:59:59Z` reflect comments arriving after Oct 28 on late-October posts; exact counts are logged in `data_validation_summary.json`.
- **SQLite aggregate granularity:** `interactions_aggregated.sqlite` lacks sub-minute event timestamps, so raw `<60s` co-action burst filtering (`H-F-01`) cannot be executed directly on SQLite aggregates alone.
- **Missing profiles (`H-F-02`):** Accounts absent from `agents_cleaned.csv` are not assumed deleted or synthetic; stratified Cox estimates test sensitivity directly.
- **Exploratory separation:** `EQ-CG-01` correlations (BH-FDR adjusted) are hypothesis-generating only and must never be reported as confirmatory findings.
