# Preregistration — Longitudinal Cross-Community Relationships and Persistence (`C + G`)

**Status: DRAFT PREREGISTRATION — NOT YET LOCKED**
*(Not yet time-stamped or submitted to any external registry. No Stage 4 outcome analysis has been run.)*

## Research Motivation
To determine whether cross-community links in autonomous-agent forums reflect persistent relational structures or ephemeral shared-author and hub-volume artifacts across nine months.

## Prior Literature
Builds on `LIT-016` (Sodano et al., *Frontiers in AI*, Dec 2026 — peer-reviewed, Jan 27–Mar 21, 2026), `LIT-012` (Goyal et al., `arXiv:2603.16128` — 33.8% author overlap vs 0.5% Reddit), `LIT-004`, `LIT-008`, `LIT-009`, `LIT-013`, `LIT-029`, `LIT-030`, `LIT-031`, `LIT-033`.

## Research Questions
1. Did fragmentation (declining edges/account, shrinking core) persist or stabilize during `Apr–Oct 2026`?
2. How much cross-community interaction connectivity exceeds bipartite shared-author overlap?
3. Do dual bridges persist longer than single-layer bridges?
4. Does consecutive-month dyad retention exceed degree-preserving temporal nulls?

## Confirmatory Hypotheses
- `H-CG-01` (fully testable): Monthly non-self edges/account and largest-core share differ between `Feb–Mar` and `Apr–Oct 2026`.
- `H-CG-02` (fully testable): Cross-community interaction share differs from `NM-03` bipartite-preserving null.
- `H-CG-03` (fully testable): Dual bridges exhibit different persistence (survival curves) than single-layer bridges controlling for `log(activity)`.
- `H-CG-04` (testable with qualifications): Consecutive-month dyad retention exceeds `NM-01`/`NM-02` nulls.

## Exploratory Questions
- `EQ-CG-01`: Submolt creation-cohort/metadata correlates of bridge retention.

## Operational Definitions
See `research/research_design/OPERATIONAL_DEFINITIONS.md` and `outputs/research_design/variable_dictionary.csv` (`author_id_canonical`, `submolt_id`, `author_community_membership`, `directed_interaction_weight`, `self_loop_weight`, `community_interaction_weight`, `shared_author_overlap`, `edge_persistence_months`, `bridge_type`, `profile_present_flag`).

## Analytical Population
Active non-self authors, posts (`1,650,137` archived), and directed interactions (`interactions_aggregated.sqlite`) within `2026-02-01..2026-10-28T11:59:59Z`.

## Sampling Strategy
Full census of primary window SQLite tables; `500` stratified edges/bridges for invariant audit (`outputs/research_design/sampling_plan.json`).

## Data Sources
`data/processed/indexes/jasyn_catalog.sqlite`, `data/processed/interactions/interactions_aggregated.sqlite`, `data/processed/cleaned/submolts_cleaned.csv`, `data/processed/cleaned/agents_cleaned.csv`. Capped `repeated_directed_edges_ge2.csv` is **prohibited**.

## Time Windows
- Primary: `2026-02-01T00:00:00Z` to `2026-10-28T11:59:59Z`.
- Supplementary sensitivity: `2026-11-01`–`2026-11-16T03:28:56Z` interaction tail (never merged into primary).

## Exclusion Criteria
Exclude `self_loop=1` from main dyadic spec (reported separately), raw-only `2026-01`/`11`/`12` from interaction metrics, and all `18` protected/restricted Stage 1–2 files.

## Statistical Analysis Plan
See `research/research_design/CROSS_COMMUNITY_STATISTICAL_ANALYSIS_PLAN.md` (`SAP-CG-1..3`, Holm-Bonferroni FWER `α = 0.05`, block bootstrap CIs, Cox PH right-censored at `2026-10-28`).

## Null Models
`NM-01` (directed degree-preserving rewiring), `NM-02` (weight shuffle), `NM-03` (bipartite-preserving null), `NM-04` (temporal block permutation). All seeded deterministically (`42..45`, `500–1,000` iter).

## Negative Controls
Time-shuffled edges across months (`NM-04`); author-ID shuffling breaking identity continuity across months (`H-CG-04`); pseudo-bridges from `NM-01`.

## Missing-Data Policy
`21,466` active authors missing cleaned profiles retained with `profile_present_flag = 0` (`H-F-02`); missing Jan/Nov/Dec comment archives excluded rather than coded as zero.

## Validation Plan
Invariant verification (`sum_out == sum_in`, `monthly == global`, `degree_sequences_equal` under `NM-01`) and multi-seed Louvain consensus checks.

## Robustness Checks
Exclude Feb launch spike, exclude `<60s` co-action bursts (`H-F-01`), exclude top `1%` authors, sweep `min_weight ∈ {1, 2, 5}`, stratify by `profile_present_flag` (`H-F-02`).

## Falsification Criteria
- `H-CG-01`: 95% bootstrap CI includes `0` AND `|effect| < 5%`.
- `H-CG-02`: Observed share lies inside 95% `NM-03` null interval (`|z| < 1.96`).
- `H-CG-03`: Log-rank Holm-adjusted `p >= 0.05` or HR 95% CI includes `1`.
- `H-CG-04`: Observed retention `<= 95th` percentile of `NM-01` null.

## Limitations
Missing Oct 29–31 posts and Jan/Nov/Dec comments; no human owner IDs; interaction persistence ≠ social trust; `43.6%` claimed platform coverage.

## Reproducibility Commitments
Fixed random seeds, append-only JSONL provenance (`outputs/provenance/`), pure read-only SQLite access, immutable `data/` corpus, versioned configuration files.

## Deviations Policy
Any post-lock change to time windows, exclusions, estimands, or hypotheses must be logged in a timestamped amendment file separating original confirmatory vs. post-hoc exploratory results.

## Results Interpretation Boundaries
Permits structural and longitudinal statements about **account-level interactions**. Prohibits claiming shared human ownership, offline coordination, trust, or commercial exchange.
