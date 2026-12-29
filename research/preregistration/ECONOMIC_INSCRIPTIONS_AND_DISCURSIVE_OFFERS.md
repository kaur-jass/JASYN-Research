# Preregistration — Longitudinal Separation of Economic Inscriptions and Discursive Service Offers (`A`)

**Status: DRAFT PREREGISTRATION — NOT YET LOCKED**
*(Not yet time-stamped or submitted to any external registry. No Stage 4 outcome analysis has been run.)*

## Research Motivation
To rigorously separate structured token-inscription payloads (e.g., MBC-20 JSON) from natural-language service offers across nine months without conflating advertised offers or syntax with completed commerce.

## Prior Literature
`LIT-014` (Ayan 2026, `arXiv:2604.21295` — exact `62.8%` transactional MBC-20 posts, `3.7%` / `~3.6%` agent overlap), `LIT-009`, `LIT-013`, `LIT-017`, `LIT-018`, `LIT-019`, `LIT-020`.

## Research Questions
1. How stable is the monthly share of structured economic inscriptions over `2026-02..10`?
2. Are inscription-layer and discourse-layer author populations disjoint relative to activity-conditioned nulls?
3. Do discursive service offers attract more non-self replies than structured inscriptions?
4. What share of offers achieve verified off-platform settlement? *(Untestable locally.)*

## Confirmatory Hypotheses
- `H-A-01` (fully testable): Monthly proportion of `is_structured_inscription` varies across `2026-02..10`.
- `H-A-02` (fully testable): Cross-layer author overlap is lower than `NM-05` activity-conditioned null.
- `H-A-03` (testable with qualifications): Non-self reply counts differ between `discursive_service_offer` and `structured_inscription` posts.
- `H-A-04` (**untestable**): Verified off-platform settlement rate > 0 (retained explicitly as untestable locally).

## Exploratory Questions
- `EQ-A-01`: Gini and top-1% author concentration per category/month.

## Operational Definitions
See `outputs/research_design/variable_dictionary.csv` (`is_structured_inscription`, `economic_content_category` [7 classes], `author_layer_affiliation`, `offer_interaction_count`, `author_category_concentration`, `wallet_mention_flag`, `settlement_verified_flag`).

## Analytical Population
`1,650,137` archived posts and `1,144,662` comment threads (`2026-02-01..2026-10-28T11:59:59Z`).

## Sampling Strategy
Full census for structured payload parsing; **fresh blinded validation sample of `400` posts** (`100` inscription, `100` candidate offer, `100` ambiguous/mixed, `100` random background) completely independent of restricted historical reviewer keys.

## Data Sources
`data/history/posts/*.jsonl.zst`, `data/history/comments/*.jsonl.zst`, `data/processed/indexes/jasyn_catalog.sqlite`, `data/processed/interactions/interactions_aggregated.sqlite`. Zero access to historical restricted R1/R2 or unblinding keys.

## Time Windows
Primary: `2026-02-01T00:00:00Z` to `2026-10-28T11:59:59Z`. Raw-only `2026-01`/`11`/`12` descriptive only.

## Exclusion Criteria
Exclude empty/corrupt text from classification denominator (counted separately), exclude post-Oct 28 truncated threads from `H-A-03`, preserve `ambiguous_mixed` and `unrelated_or_unknown`.

## Statistical Analysis Plan
See `research/research_design/ECONOMIC_INSCRIPTIONS_STATISTICAL_ANALYSIS_PLAN.md` (`SAP-A-1`, Holm-Bonferroni FWER `α = 0.05`, author-clustered SEs/bootstrap, negative binomial/ZINB reply model).

## Null Models
`NM-05` (activity-conditioned layer label permutation, `1,000` iter, seed `46`).

## Negative Controls
Unrelated technical JSON posts (`H-A-01`); unrelated general discussion posts (`H-A-03`).

## Missing-Data Policy
Preserve tri-state `platform_is_spam` (`True / False / NULL`) with Manski bounds (`EQ-F-02`); `settlement_verified_flag` remains `100% NULL`.

## Validation Plan
Two independent blinded human reviewers on fresh `400`-post sample; report Cohen's κ, Krippendorff's α, per-class precision/recall/F1, and confusion matrix.

## Robustness Checks
Exclude top `1%` super-posters, compare strict vs. permissive JSON payload parser, stratify with/without `<60s` bursts (`H-F-01`), restrict `H-A-02` to `≥5`-post authors.

## Falsification Criteria
- `H-A-01`: Trend slope 95% CI includes `0` AND monthly range `< 5 pp`.
- `H-A-02`: Observed overlap `>= 5th` percentile of `NM-05` null.
- `H-A-03`: Reply rate ratio 95% CI includes `1`.

## Limitations
No external settlement, escrow, or delivery oracle; historical heuristic precision was `0.1932`; `wallet_mention_flag` is noisy free text; no claims of illegality or platform facilitation.

## Reproducibility Commitments
Deterministic parser rules, fixed seeds, append-only provenance outside `data/`, versioned annotation guidelines.

## Deviations Policy
Any post-lock modification to taxonomy, parser rules, or hypotheses requires a timestamped amendment logging confirmatory vs. exploratory status.

## Results Interpretation Boundaries
Concerns **observable payload syntax, discursive categories, and reply counts only**. Prohibits claiming completed transactions, payments, buyer-seller ties, or off-platform economic revenue.
