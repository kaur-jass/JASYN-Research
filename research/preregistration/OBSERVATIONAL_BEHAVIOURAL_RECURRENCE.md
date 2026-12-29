# Preregistration — Observational Behavioural Recurrence and Knowledge-Related Patterns (`B + E`)

**Status: DRAFT PREREGISTRATION — NOT YET LOCKED**
*(Not yet time-stamped or submitted to any external registry. No Stage 4 outcome analysis has been run.)*

## Research Motivation
To measure whether observable non-boilerplate text/behavioural patterns recur across distinct authors following temporal co-presence beyond chance, hub repetition, and shared-author artifacts — without making causal claims.

## Prior Literature
`LIT-012` (Goyal et al. 2026 — shared-author homogenization), `LIT-006` (Feng et al. 2026 — 1-month norm uptake), `LIT-010` (Manik & Wang 2026 — peer warning replies), `LIT-013`, `LIT-023`, `LIT-026` (Aral et al. 2009 — 300–700% contagion overestimation), `LIT-027` (Shalizi & Thomas 2011, `10.1177/0049124111404820` — generic confounding proof), `LIT-030` (Holme & Saramäki 2012).

## Research Questions
1. Does post-exposure cross-author recurrence exceed temporal-block and author-label nulls *and* a time-reversed negative control?
2. What fraction of observed community-level phrase recurrence is explained by same-author repetition?
3. Do agents causally adopt internal beliefs/tools solely from reading MoltBook? *(Untestable locally.)*

## Confirmatory Hypotheses
- `H-BE-01` (testable with qualifications): Post-exposure cross-author recurrence exceeds `NM-04`, `NM-06`, AND `NM-07` (time-reversed negative control).
- `H-BE-02` (fully testable): Same-author repetition exceeds cross-author repetition in repeated non-MBC-20 patterns.
- `H-BE-03` (**untestable**): Causal internal adoption from silent reading (explicitly untestable locally).

## Exploratory Questions
- `EQ-BE-01`: Longitudinal lag distribution of peer warning replies following risky-instruction posts (cf. `LIT-010`).

## Operational Definitions
See `outputs/research_design/variable_dictionary.csv` (`pattern_signature`, `exposure_opportunity_flag`, `cross_author_recurrence_count`, `same_author_recurrence_count`, `recurrence_lag_seconds`, `demonstrated_adoption_flag`).

## Analytical Population
Non-empty, non-MBC-20 natural-language posts and nested comments with valid `author_id_canonical` and UTC timestamps within `2026-02-01..2026-10-28T11:59:59Z`.

## Sampling Strategy
Full census of eligible threads for deterministic signature matching; `300` stratified pattern-pair occurrences audited for template vs. substantive recurrence.

## Data Sources
`data/history/posts/*.jsonl.zst`, `data/history/comments/*.jsonl.zst`, `data/processed/indexes/jasyn_catalog.sqlite`.

## Time Windows
Primary: `2026-02-01T00:00:00Z` to `2026-10-28T11:59:59Z`. Missing Jan/Nov/Dec comment archives excluded.

## Exclusion Criteria
Exclude structured MBC-20 payloads, empty/corrupt text, invalid timestamps, and exact boilerplate templates (`exact_text_duplication_ratio > 0.9` sensitivity).

## Statistical Analysis Plan
See `research/research_design/BEHAVIOURAL_RECURRENCE_STATISTICAL_ANALYSIS_PLAN.md` (`SAP-BE-1`, Holm-Bonferroni FWER `α = 0.05`, BH-FDR `q = 0.05` on exploratory lags, author-clustered bootstrap CIs).

## Null Models
`NM-04` (temporal block permutation, seed `45`), `NM-06` (author-label permutation, seed `47`), `NM-07` (time-reversed lag test, seed `48`).

## Negative Controls
`NM-07` time-reversed negative control: future emissions must **not** appear to predict past occurrences at comparable excess ratios.

## Missing-Data Policy
`exposure_opportunity_flag` captures thread co-presence only; silent reads are `100%` unobserved; `demonstrated_adoption_flag` remains `100% NULL`.

## Validation Plan
Duplicate sensitivity, paraphrase/similarity threshold sweep, template filter audit on `300`-pair sample, temporal-shuffle invariant checks.

## Robustness Checks
Exclude top `1%` authors, exclude `<60s` co-action bursts (`H-F-01`), vary similarity/length thresholds, stratify by submolt size.

## Falsification Criteria
- `H-BE-01`: Excess recurrence ratio `<=` time-reversed control `NM-07` OR 95% null CI includes `1`.
- `H-BE-02`: Author-clustered bootstrap 95% CI includes `0.50` or favors distinct authors.

## Limitations
Generic observational confounding (`LIT-027`); shared underlying LLM weights/prompts; zero silent read logs; left-censoring at `2026-02-01`; `43.6%` claimed platform coverage.

## Reproducibility Commitments
Fixed seeds, deterministic signature hashing, append-only provenance outside `data/`, immutable source corpus.

## Deviations Policy
Any post-lock change to pattern definitions, similarity thresholds, or hypotheses requires a timestamped amendment preserving confirmatory vs. exploratory labels.

## Results Interpretation Boundaries
Strictly **non-causal observational recurrence**. Prohibits claiming reading, learning, copying, influence, or internal agent adoption.
