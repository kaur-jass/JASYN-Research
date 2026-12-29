# Preregistration Review Candidate — Longitudinal Separation of Economic Inscriptions and Discursive Service Offers (`A`)

**STATUS: REVIEW DRAFT — NOT YET LOCKED (AWAITING PROJECT OWNER APPROVAL)**
*(Do NOT move to `locked/` or begin confirmatory testing until explicitly approved. Source Stage 4 draft preserved byte-for-byte at `research/preregistration/ECONOMIC_INSCRIPTIONS_AND_DISCURSIVE_OFFERS.md`, SHA-256 `b4c9ae3ceab4368d793ed0b4b7b4c2ed3720d46c9c672d9d96dcf94a7f8df3e8`.)*

---

## 1. Research Motivation & Prior Literature

Separate structured token-inscription payloads (e.g., MBC-20 JSON) from natural-language service offers over nine months without conflating syntax, advertised offers, or wallet-link claims with completed commerce.

Builds on `LIT-014` (Ayan 2026, `arXiv:2604.21295` — `62.8%` transactional MBC-20 posts, `~3.7%` agent overlap), `LIT-009`, `LIT-013`, `LIT-017`, `LIT-018`, `LIT-019`, `LIT-020`.

## 2. Mandatory Evidentiary Boundaries (Non-Negotiable)

All confirmatory and exploratory interpretations MUST distinguish:

1. **Token inscription ≠ completed transaction:** A valid `mint`, `deploy`, or `transfer` JSON post is observable message syntax only, **not** proof of on-chain execution or off-platform settlement.
2. **Advertised offer ≠ accepted offer / delivered service:** Natural-language service offers and replies do not prove buyer acceptance, contract formation, or delivery.
3. **Wallet association / `op:"link"` claim ≠ verified ownership:** Posting a wallet string or `op:"link"` JSON payload does **not** verify cryptographic control or human ownership.
4. **Transfer syntax ≠ proven commercial exchange:** Neither token transfer syntax nor wallet mentions establish payment for goods or services.
5. **Account identity ≠ human identity; interaction ≠ coordination.**

## 3. Official Protocol Verification Status (`ISS-502`)

- **Direct check attempted (`2026-12-29T15:39:47Z`):** `https://mbc20.xyz/skill.md` and root `https://mbc20.xyz/` both returned **`HTTP/1.1 530` (`Server: cloudflare`, body: `error code: 1033`)** — Cloudflare Tunnel origin unreachable.
- **Consequence:** Official protocol status of `op:"link"` (`7,722` payloads: `op,p,wallet`: `4,308`, `addr,op,p`: `3,411`, `addr,op,p,wallet`: `3`; `99.59%` in `2026-02`), field aliasing (`addr` vs. `wallet`), and cryptographic verification requirements remain **UNVERIFIED**.
- **Parser rule (frozen `v1.0.0`, no speculative changes):** `src/jasyn/parsing/mbc20_parser.py` **`v1.0.0`** remains unchanged (`VERIFIED_MBC20_OPS = {"mint", "deploy", "transfer"}`). All `op:"link"` payloads stay conservatively flagged `unverified_op:link` inside `ambiguous_mixed` (excluded from verified `structured_inscription` counts in the primary specification) and are examined separately in sensitivity checks.

## 4. Observation Windows & Authoritative Sources

- **Primary window:** `2026-02-01T00:00:00Z` through `2026-10-28T11:59:59Z`.
- **Supplementary windows (descriptive only; never merged into primary):** raw-only post months `2026-01`, `2026-11`, `2026-12`.
- **Authoritative read-only sources:**
  - `data/history/posts/posts-2026-02..10.jsonl.zst` (`1,650,137` unique archived posts)
  - `data/history/comments/comments-2026-02..10.jsonl.zst` (`1,144,662` threads; exact event-level `created_at` timestamps available for strict cutoff filtering)
  - `data/processed/indexes/jasyn_catalog.sqlite`
  - `data/processed/interactions/interactions_aggregated.sqlite`
  - `data/processed/cleaned/agents_cleaned.csv` and `submolts_cleaned.csv`
- **Prohibited sources:** All `18` protected/restricted resources under `ProtectionPolicy` (historical R1/R2 sheets, unblinding keys, checkpoints, backups, sidecars).

## 5. Seven-Class Taxonomy & Stratified Validation Dataset

- **Classes:** `structured_inscription`, `discursive_service_offer`, `economic_discussion`, `roleplay_simulation`, `technical_token_discussion`, `ambiguous_mixed`, `unrelated_or_unknown`.
- **Consolidated validation dataset (complete, preserved):** `outputs/stage_6_closure/programme_a_annotation/PROGRAMME_A_FINAL_ANNOTATION_DATASET.csv` (`400` unique posts, SHA-256 `17acea52d23f0a55dae3508931447da39101db82b18a6ac425b055f185308b5d`).
- **Stratified sampling design (CRITICAL):** The `400`-post sample is **disproportionately stratified** (`100` posts each from four parser-assigned frame strata across `1,650,137` archived posts: `structured_inscription` [`N = 157,930`], `candidate_service_offer` [`N = 7,224`], `ambiguous_mixed` [`N = 35,070`; `61` Stage 5 + `39` Stage 6], and `random_background` [`N = 1,449,913`]; exact inclusion probabilities recorded in `outputs/stage_6/programme_a_preparation/VALIDATION_SAMPLE_EXPANDED_MANIFEST.json`).
  - **Do NOT present unweighted sample prevalence** (e.g., `140 / 400 = 35.0%` or `66 / 400 = 16.5%`) as platform-wide prevalence.
  - **Distinguish class-specific vs. population-level performance:** Report **unweighted sample metrics** (raw confusion-matrix counts, per-class/stratum-specific recall and precision within the `400`-post sample) separately from **design-weighted population-level estimates** computed via inverse-probability weighting (`w_h = N_h / n_h`, Horvitz–Thompson estimator with stratified variance).
- **Original independent dual-reviewer agreement (unchanged):** `365 / 400` agreed (**`91.25%`**), `35` disagreed, **Cohen's κ = `0.887504`**.
- **Adjudication disclosure:** The `35` disagreements (`26` `ambiguous_mixed`, `9` `structured_inscription`) were resolved via **owner-approved AI-assisted adjudication**, **NOT** independent third-human adjudication.
- **Evaluation rule:** Report parser `v1.0.0` performance on **both** the full `400`-post consolidated set and the `365`-post independently agreed subset. Do **not** tune parser rules on this same validation sample.
- **Rare-class caveat:** `roleplay_simulation` has `n = 1` in the `400`-post sample; its class-specific precision/recall cannot be estimated reliably.

## 6. Confirmatory Hypotheses (Holm-Bonferroni FWER `α = 0.05` across `H-A-01..H-A-03`)

- **`H-A-01` (fully testable) — Temporal Stability of Structured Inscriptions:**
  - *Monthly numerator `N_m`:* Count of unique deduplicated posts (`post_id`) created in calendar month `m ∈ {2026-02..2026-10}` (`2026-10` capped at `2026-10-28T11:59:59Z`) classified by parser `v1.0.0` as `structured_inscription` (primary rule excludes `unverified_op:link` payloads flagged under `ambiguous_mixed`).
  - *Monthly denominator `D_m`:* Count of all unique deduplicated, **non-empty, parseable** posts created in month `m` across all `7` valid classes (including `ambiguous_mixed` and `unrelated_or_unknown`).
  - *Missing / unclassifiable posts `M_m`:* Empty, corrupt, unreadable-content, or invalid-timestamp records are **excluded** from `D_m` and tabulated separately each month alongside worst-case bounds (`N_m / (D_m + M_m)` vs. `(N_m + M_m) / (D_m + M_m)`).
  - *Monthly proportion:* `p_m = N_m / D_m` (rate per eligible post, ensuring partial `2026-10` is not distorted by raw post counts).
  - *Monthly trend calculation:* Fit post-level logistic regression `logit(P(structured_inscription_i)) = β_0 + β_t · t_m` (`t_m ∈ {0, 1, …, 8}` months since `2026-02`) and report the **average marginal effect (`pp / month`)** alongside `total_range_pp = max(p_m) - min(p_m)`. Obtain `95%` percentile CIs via **author-clustered bootstrap** (`2,000` resamples of unique `author_id_canonical`, unresolved-author posts kept as singleton clusters, fixed seed). Companion sensitivities: unweighted `9`-month OLS slope on `p_m`, `8`-month `2026-02..2026-09` slope excluding partial `2026-10`, and `2026-03..2026-10` excluding Feb launch.
  - *Negative control:* Non-MBC-20 unrelated technical JSON posts.
  - *Falsification:* `95%` bootstrap CI for trend slope includes `0` **AND** `total_range_pp < 5.0 pp`.

- **`H-A-02` (fully testable) — Author Layer Separation (`structured_inscription` vs. `discursive_service_offer`):**
  - *Eligible population:* Canonical non-null `author_id_canonical` accounts with `>= 2` non-empty, parseable posts in `2026-02-01..2026-10-28T11:59:59Z` (sensitivity: `>= 5` posts).
  - *Exact layer membership definitions:*
    - **Inscription layer (`I_a = 1`):** `>= 1` post classified by parser `v1.0.0` as `structured_inscription` (excludes `unverified_op:link` payloads flagged under `ambiguous_mixed` in the primary rule).
    - **Discursive-service-offer layer (`D_a = 1`):** `>= 1` post classified as `discursive_service_offer` (primary narrow definition). *Companion sensitivity:* broad discourse layer `D_a^broad = 1` if `>= 1` post is `discursive_service_offer` **or** `economic_discussion`.
    - **Dual-layer qualification (`dual_layer = 1`):** **`I_a = 1` AND `D_a = 1`** (requiring **at least two separate posts** — one in each class — within the primary window). A single `ambiguous_mixed` post **never** qualifies an account as dual-layer.
    - **Exhaustive `author_layer_affiliation`:** `inscription_only` (`I=1, D=0`), `discourse_only` (`I=0, D=1`), `dual_layer` (`I=1, D=1`), `neither` (`I=0, D=0`).
  - *Primary estimand & denominator:* Conditional cross-layer overlap `dual_layer_author_share = |{a : I_a=1 ∧ D_a=1}| / |{a : I_a=1 ∨ D_a=1}|` among eligible `>= 2`-post authors entering at least one layer (directly comparable to `LIT-014`). Unconditional share among all `>= 2`-post eligible authors reported alongside as secondary context.
  - *Null model:* **`NM-05`** activity-conditioned layer-label permutation (`1,000` iterations, seed `46`), permuting post-level layer labels strictly within author activity-count bins (`2`, `3–4`, `5–9`, `10–24`, `25–99`, `100+` posts) so per-bin layer totals and author activity distributions remain exact.
  - *Falsification:* Observed overlap `>= 5th` percentile of `NM-05` null.

- **`H-A-03` (testable with qualifications) — Reply Counts (`discursive_service_offer` vs. `structured_inscription`):**
  - *Unit & outcome:* Post-level count `Y_i` of **non-self** comment and recursive reply events (`comment_author_id != post_author_id`, valid UTC `created_at <= 2026-10-28T11:59:59Z`) attached to post `i`, comparing `discursive_service_offer` (`X_i = 1`) vs. `structured_inscription` (`X_i = 0`).
  - *Incomplete-thread exclusions:*
    1. Exclude posts created within the final **`72` hours** before cutoff (`2026-10-25T12:00:00Z`–`2026-10-28T11:59:59Z`) from the primary model to avoid severe right-truncation.
    2. Exclude posts whose comment fetch is flagged missing/failed in archive metadata (confirmed zero-comment fetched threads are **retained** as `Y_i = 0`).
    3. Exclude individual comments/replies lacking a resolvable `comment_author_id` or valid UTC timestamp (counted separately).
  - *Exposure / offset treatment:* Primary model includes **`log(followup_hours_i)` offset** (`followup_hours_i = (2026-10-28T11:59:59Z - created_at_i) / 3600`, strictly `>= 72.0h`). *Fixed-horizon sensitivities:* exact **`72`-hour** and **`7`-day** post-creation reply counts (equal exposure across cohorts without relying on offset linearity).
  - *Overdispersion, zero-inflation & model-selection ladder (pre-specified):*
    1. Fit baseline **Poisson GLM** (`log(E[Y_i]) = β_0 + β_1·X_i + month_FE + profile_present_flag + log(followup_hours_i)`) and evaluate **Pearson dispersion `φ = Σ((Y_i - μ̂_i)² / μ̂_i) / df_resid`** (plus Cameron–Trivedi test).
    2. If **`φ > 1.5`**, fit **Negative Binomial (NB2) GLM** (`Var = μ + α·μ²`) with author-clustered sandwich SEs.
    3. Compare observed zero fraction `P(Y_i = 0)` against NB2-predicted zero fraction `mean((1 + α·μ̂_i)^(-1/α))`. If observed excess zeros **`>= 5 pp`** **and** `ΔBIC >= 10` favors ZINB, fit **Zero-Inflated Negative Binomial (ZINB)** (reporting both count-part rate ratio and logit zero-inflation odds ratio).
    4. *Convergence fallback:* If NB2/ZINB fails to converge, report quasi-Poisson / Poisson with author-clustered sandwich SEs and document non-convergence explicitly.
    5. Primary covariates retain unprofiled authors (`profile_present_flag`); karma/follower adjustment is run strictly in a profiled-only sensitivity.
  - *Negative control:* Unrelated general discussion baseline posts.
  - *Falsification:* Count-part rate-ratio `95%` CI includes `1.0`.

- **`H-A-04` (`untestable` locally):** Verified off-platform payment settlement rate `> 0`. Explicitly retained as **untestable** (`settlement_verified_flag = 100% NULL`).

## 7. Exploratory Questions

- **`EQ-A-01`:** Monthly Gini and top-`1%` author concentration per economic category.
- **`EQ-F-02`:** Manski worst-case bounds for tri-state `platform_is_spam` (`True / False / NULL`).

## 8. Inclusion, Exclusion & Missing-Data Policy

- Exclude empty/corrupt records from classification denominators (report exact counts separately).
- Resolve `author_id_canonical` via top-level `author_id` with nested `author.id` fallback; retain unresolved accounts explicitly in an unmapped bucket rather than dropping silently.
- Preserve tri-state `platform_is_spam` (`True / False / NULL`; never coerce `NULL` to `False`).
- Flag unprofiled active accounts via `profile_present_flag` (`H-F-02` sensitivity).

## 9. Required Sensitivity Analyses

1. **Exclude `op:"link"` vs. separate `op:"link"` wallet-claim sub-category** (explicitly contingent on `ISS-502`).
2. Exclude `2026-02` launch surge (and `op:"link"` spike, `99.59%` in Feb).
3. Exclude top `1%` super-posters and exclude `m/general` (informed by Stage 6 Closure hub-dominance finding).
4. Restrict `H-A-02` to `>= 5`-post authors, exclude `ambiguous_mixed` posts, and compare narrow (`discursive_service_offer`) vs. broad (`discursive_service_offer ∪ economic_discussion`) discourse layer.
5. Profiled vs. unprofiled account stratification (`H-F-02`), including karma/follower adjustment inside profiled-only `H-A-03`.
6. Short-window `<60s` co-action burst exclusion sensitivity (`H-F-01`, using raw comment/post timestamps).
7. Strict vs. permissive JSON payload extraction (`malformed_json_candidate` sensitivity) and fixed-horizon `72h` / `7d` reply accrual sensitivity for `H-A-03`.
8. Unweighted vs. `8`-month (`2026-02..2026-09`) trend sensitivity and missingness worst-case bounds (`M_m`) for `H-A-01`.

## 10. Deviations & Reproducibility Policy

- Fixed random seeds, deterministic parser `v1.0.0`, read-only source access, append-only provenance outside `data/`.
- Any post-lock modification to taxonomy, parser rules, windows, or estimators requires a timestamped amendment separating confirmatory from exploratory results.
