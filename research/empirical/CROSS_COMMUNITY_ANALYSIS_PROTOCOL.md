# Cross-Community Analysis Protocol (`C + G` — Stage 6 Empirical Execution)

**Locked Preregistration:** [CROSS_COMMUNITY_RELATIONSHIPS_AND_PERSISTENCE_v1.0.md](../preregistration/locked/CROSS_COMMUNITY_RELATIONSHIPS_AND_PERSISTENCE_v1.0.md)
**SHA-256:** `2c04570311064e5822b7aebd66d6390b188137f6c43430114253048c4cbe7a16`
**Primary Window:** `2026-02-01T00:00:00Z` through `2026-10-28T11:59:59Z`
**Pipeline Entry Point:** `jasyn.research.cross_community_pipeline.run_stage6_cross_community`

## 1. Five Separated Network Layers

1. **Layer 1 — Author–Community Membership (Bipartite):** Distinct `(author_id_canonical, submolt_id)` pairs from eligible non-null posts in `jasyn_catalog.sqlite` within the primary window.
2. **Layer 2 — Direct Account–Account Interaction:** Directed edges `(source_id, target_id)` from `interactions_aggregated.sqlite` (`monthly_edges` and complete ISO weeks `2026-W06..W43` in `weekly_edges`). Self-loops are preserved in source counts and excluded from primary dyadic tests.
3. **Layer 3 — Community–Community Interaction Projection:** Directed community pairs mapped via each endpoint account's deterministic `primary_community` (modal posted submolt in primary window; ties broken by earliest post timestamp, then lexicographic `submolt_id`). Eliminates event double-counting across communities.
4. **Layer 4 — Temporal Persistence:** Monthly snapshots (`2026-02..2026-10`), consecutive-month transition matrices (`Feb→Mar` through `Sep→Oct`), and account-level active-month counts with explicit right-censoring at `2026-10-28T11:59:59Z`.
5. **Layer 5 — Shared-Author Overlap:** Undirected projection measuring shared distinct accounts and Jaccard similarity between submolts (`top 100` active communities), strictly separated from Layer 2/3 interaction ties.

## 2. Authoritative Exclusions & Data Protection

- **Prohibited source:** `repeated_directed_edges_ge2.csv` (capped at `200,000` rows vs. authoritative SQLite).
- **Protected resources:** All `18` Stage 1–2 excluded files under `ProtectionPolicy` remain untouched and uninspected.
- **Temporal exclusions:** Raw-only post months `2026-01`, `2026-11`, `2026-12` and post-cutoff-only `monthly_edges` rows (`first_ts > 2026-10-28T11:59:59Z`) are excluded from primary metrics and audited explicitly.
- **Missingness policy:** Active accounts absent from `agents_cleaned.csv` are retained with `profile_present_flag = 0` and evaluated via `H-F-02`.

## 3. Confirmatory Family & Multiple-Testing Control

Holm-Bonferroni FWER `α = 0.05` across `H-CG-01..H-CG-04`:
- `H-CG-01`: Complete ISO weeks moving-block bootstrap (`block_length = 2`, `2,000` resamples) + two-sided permutation (`10,000` iter) on `edges_per_active_account` and `lcc_weak_share` (internal Bonferroni `× 2` cap); exact `C(9,2) = 36` monthly permutation and monthly table reported alongside.
- `H-CG-02`: `NM-03` bipartite degree-preserving rewiring + `NM-04` temporal block permutation + `5`-seed Louvain consensus (`NMI` stability).
- `H-CG-03`: Kaplan-Meier survival curves, two-sided log-rank test, and Breslow Cox PH model (`is_dual_bridge + log1p(total_activity)`) with scaled Schoenfeld residual PH-assumption test and tenure-span sensitivity.
- `H-CG-04`: Consecutive-month dyad retention (`min_weight ∈ {1, 2, 5}`) tested against `NM-01` monthly directed degree-preserving rewiring, `NM-02` monthly edge-weight shuffle, and author-ID permutation negative control.

## 4. Deviations & Reproducibility

Every run verifies the locked preregistration SHA-256 prior to querying data, uses fixed seeds (`6101`–`6106`, `42`–`45`, `6201`–`6205`, `6401`), records mixing diagnostics (`accepted`, `rejected`, `changed_fraction`), and appends a `ProvenanceRecord` to `outputs/stage_6/provenance/stage6_cg_provenance.jsonl`. Any computational iteration reduction below the preregistered target (`1,000`) is disclosed explicitly with Monte Carlo SE.
