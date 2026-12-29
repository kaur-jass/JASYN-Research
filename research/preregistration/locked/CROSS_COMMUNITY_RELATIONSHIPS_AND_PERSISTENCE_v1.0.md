# Preregistration v1.0 (LOCKED) — Longitudinal Cross-Community Relationships and Persistence (`C + G`)

**Status: LOCKED LOCAL VERSIONED PREREGISTRATION (`v1.0.0`)**
**Freeze Date (UTC):** `2026-12-28T21:16:00Z` (`2026-12-29` local)
**Registry Note:** Local versioned research record only — **NOT** submitted to any external registry (e.g., OSF/AsPredicted).
**Source Draft (preserved byte-for-byte):** `research/preregistration/CROSS_COMMUNITY_RELATIONSHIPS_AND_PERSISTENCE.md`
**Source Draft SHA-256:** `bdbd6661aadf421cb50f5e0cc8740b352c5562a13d1486bfba90b5c448726043`
**Freeze Confirmation:** Written **prior to** querying or inspecting any Stage 6 empirical outcome statistics.

---

## 1. Research Motivation & Prior Literature

Determine whether account-level cross-community links in MoltBook reflect persistent relational structures or ephemeral shared-author and hub-volume artifacts across the nine-month complete aligned historical archive window.

Builds on `LIT-016` (Sodano et al., *Frontiers in AI*, Dec 2026 — peer-reviewed, Jan 27–Mar 21, 2026), `LIT-012` (Goyal et al., `arXiv:2603.16128` — 33.8% author overlap vs. 0.5% Reddit), `LIT-004`, `LIT-008`, `LIT-009`, `LIT-013`, `LIT-029`, `LIT-030`, `LIT-031`, and `LIT-033`.

## 2. Scientific Boundaries (Non-Negotiable)

- **Account identity ≠ human identity.** Dataset identifiers denote platform accounts only; they do not prove distinct humans, independent operation, or common ownership.
- **Interaction ≠ coordination.** Observed replies/interactions do not prove intent, trust, delegation, agreement, or organised behaviour.
- **Persistence ≠ influence.** Repeated interactions do not establish causal influence.
- **Missing data ≠ zero activity.** Absent comment archives (`2026-01`, `2026-11`, `2026-12`), Oct 29–31 cutoff, and missing cleaned profiles (`21,466` active authors) are never coded as zero interactions or absence of accounts.

## 3. Observation Windows & Authoritative Data Sources

- **Primary window:** `2026-02-01T00:00:00Z` through `2026-10-28T11:59:59Z` (calendar months `2026-02` through `2026-10`; complete ISO weeks `2026-W06` through `2026-W43` for weekly inferential tests).
- **Supplementary sensitivity windows (strictly separated; never merged into primary):**
  - `2026-11` interaction tail (`2026-11-01`–`2026-11-16T03:28:56Z`) where comments attach to late-October posts.
  - Raw-only post months `2026-01`, `2026-11`, `2026-12` (post counts only; zero interaction inference).
- **Authoritative read-only sources:**
  - `data/processed/indexes/jasyn_catalog.sqlite`
  - `data/processed/interactions/interactions_aggregated.sqlite`
  - `data/processed/cleaned/submolts_cleaned.csv`
  - `data/processed/cleaned/agents_cleaned.csv`
- **Prohibited sources:** Capped `repeated_directed_edges_ge2.csv` and all `18` protected/restricted resources under `ProtectionPolicy`.

## 4. Five Separated Network Representations

- **Layer 1 (Author–Community Membership):** Bipartite graph of distinct `(author_id_canonical, submolt_id)` pairs where the account created `>= 1` eligible post in the submolt during the primary window.
- **Layer 2 (Direct Account–Account Interaction):** Directed interaction edges `(source_id, target_id)` from `interactions_aggregated.sqlite` (`monthly_edges` / `weekly_edges` filtered strictly to the primary window). Self-loops preserved in raw representation and excluded from primary dyadic estimands (reported separately).
- **Layer 3 (Community–Community Interaction):** Directed community-pair projection assigning each mapped endpoint account its deterministic `primary_community` (modal posted `submolt_id` in the primary window; ties broken by earliest post timestamp, then lexicographic `submolt_id`). Zero double-counting of events across communities.
- **Layer 4 (Temporal Persistence):** Monthly (`2026-02..2026-10`) and weekly directed interaction snapshots preserving first/last observed timestamp, event counts, and explicit right-censoring at `2026-10-28T11:59:59Z`.
- **Layer 5 (Shared-Author Overlap):** Separate undirected projection measuring distinct shared accounts posting in both `submolt_i` and `submolt_j` (Jaccard and shared count), strictly separated from Layer 2/3 interaction ties.

## 5. Confirmatory Hypotheses (Pre-Frozen Operationalisations)

Multiple-testing family: **Holm-Bonferroni FWER `α = 0.05` across `H-CG-01..H-CG-04` (two-sided except directional `H-CG-04` as registered).**

### `H-CG-01` — Fragmentation vs. Stabilisation (`fully_testable`)
- **Registered wording:** Monthly non-self edges per active account and largest-core share in `Apr–Oct 2026` differ from `Feb–Mar 2026`.
- **Pre-outcome ambiguity resolution:** Exact month-label permutation across `9` months (`2` vs. `7`) yields minimum two-sided `p = 2 / C(9,2) = 0.0556`, which cannot reach `α = 0.05` mathematically. Therefore, **primary inferential testing uses complete ISO weeks** from `weekly_edges` (`2026-W06..2026-W13` vs. `2026-W14..2026-W43`) with moving-block bootstrap (`block_length = 2` weeks, `2,000` resamples, seed `6101`) and two-sided permutation test (`10,000` iterations, seed `6102`). Monthly metrics (`2026-02..2026-10`) and exact `C(9,2) = 36` monthly permutation checks are reported alongside as descriptive & sensitivity evidence.
- **Metrics:**
  1. `edges_per_active_account = |E_non_self| / |V_active|` (simple directed non-self edges divided by distinct active accounts).
  2. `lcc_share = |LCC_weak| / |V_active|` (largest **weakly** connected component share; largest SCC reported descriptively).
- **Falsification:** 95% bootstrap CI includes `0` AND `|relative_effect| < 5%` for the metric under test.

### `H-CG-02` — Cross-Community Interaction vs. Shared-Author Null (`fully_testable`)
- **Registered wording:** Cross-community interaction edge share differs from expected under `NM-03` bipartite-preserving null (two-sided).
- **Outcome:** `cross_community_edge_share = |{(u, v) in E_mapped : primary_community(u) != primary_community(v)}| / |E_mapped|` (simple directed non-self edges in primary window where both endpoints have a mapped `primary_community`). Also report event-weighted share and `min_weight ∈ {1, 2, 5}`.
- **Null model:** `NM-03` bipartite degree-preserving rewiring on Layer 1 (`(author_id, submolt_id)` pairs), preserving exact per-account community count and per-community author count. Under each randomized bipartite graph, assign each account a random `primary_community` from its randomized community set (fixed interaction topology `E_mapped`). Run `100`–`1,000` independent seeds depending on measured swap throughput (frozen target: `1,000` iterations when runtime permits; minimum `100` iterations with explicit Monte Carlo SE logged and any shortfall disclosed as a computational deviation). Also run `NM-04` temporal block permutation and multi-seed Louvain consensus (`5` seeds on top active community-projection / interaction core).
- **Falsification:** Observed share lies inside the 95% `NM-03` null interval (`|z| < 1.96`).

### `H-CG-03` — Dual-Bridge vs. Single-Layer Bridge Persistence (`fully_testable`)
- **Registered wording:** Dual-bridge authors exhibit different active persistence (survival curves) than single-layer bridges controlling for `log(activity)`.
- **Population:** Accounts with `>= 1` eligible post in the primary window that qualify as `dual_bridge` (`>= 2` posted submolts AND `>= 1` cross-community non-self interaction edge), `shared_author_only` (`>= 2` posted submolts AND `0` cross-community edges), or `interaction_only` (`1` posted submolt AND `>= 1` cross-community edge). Comment-only cross-community accounts without posts are tracked separately for sensitivity.
- **Outcome & Censoring:** `bridge_persistence_months` = count of distinct calendar months active (`1..9` in `2026-02..2026-10`; posting or non-self interaction activity). `exit_observed = 1` if last active month `< 2026-10`; `0` (right-censored) if active in `2026-10`. Companion sensitivity uses tenure span `(last_month - first_month + 1)`.
- **Statistical procedure:** Kaplan-Meier survival curves, two-sided log-rank test (`dual_bridge` vs. pooled single-layer bridges, plus pairwise vs. `shared_author_only` and `interaction_only`), and Cox proportional hazards model (`dual_bridge` indicator + `log1p(total_activity)`, Breslow ties), with scaled Schoenfeld residual PH test. If PH is violated (`p < 0.05`), report failure explicitly and estimate time-stratified / AFT-style companion sensitivity.
- **Negative control:** `NM-01` degree-preserving rewiring defining pseudo-bridges.
- **Falsification:** Log-rank Holm-adjusted `p >= 0.05` OR Cox HR 95% CI includes `1.0`.

### `H-CG-04` — Consecutive-Month Dyadic Retention (`testable_with_qualifications`)
- **Registered wording:** Observed fraction of non-self directed dyads active in consecutive months exceeds `NM-01`/`NM-02` null expectation (one-sided excess test).
- **Outcome:** Pooled consecutive-month retention `R = sum_{m=2026-02..2026-09} |E_m ∩ E_{m+1}| / sum_{m=2026-02..2026-09} |E_m|` across simple directed non-self monthly snapshots (also per-month transition table and `min_weight ∈ {1, 2, 5}`).
- **Null models:** `NM-01` directed degree-preserving rewiring applied independently to each monthly graph `E_m` (preserving exact per-account monthly in-degree and out-degree; reporting swap acceptance, rejections, and `changed_fraction` per month); `NM-02` edge-weight shuffle per month evaluating `min_weight >= 2` and `min_weight >= 5` retention.
- **Negative control:** Author-ID permutation breaking identity continuity across consecutive months.
- **Falsification:** Observed retention `<= 95th` percentile of `NM-01` null.

## 6. Exploratory & Secondary Analyses (Strictly Separated)

- **`EQ-CG-01` (Exploratory):** Submolt attributes (`submolts_cleaned.csv`: creation cohort, subscriber/post counts, NSFW/private flags) correlated with bridge retention rate (FDR-adjusted descriptive regression/correlations).
- **`H-F-01` (Secondary Robustness):** Sensitivity to excluding `<60s` co-action bursts where timestamp granularity permits (and high-activity/self-loop sensitivity on SQLite aggregates where sub-minute raw timestamps are absent — documented explicitly!).
- **`H-F-02` (Secondary Robustness):** Missing-profile bias (`profile_present_flag = 1` vs. `0` for `21,466` active authors absent from `agents_cleaned.csv`).

## 7. Deviations & Integrity Policy

- Any post-freeze change to windows, mappings, iteration counts, exclusions, or estimators must be documented in `reports/stage_6/` as a timestamped deviation separating original confirmatory results from exploratory or computationally constrained adjustments.
- Zero access to the `18` restricted files; zero mutation of `data/` or Stage 4 draft preregistrations.
