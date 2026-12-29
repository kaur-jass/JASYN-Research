# Statistical Analysis Plan — Investigation 2 (`A`)

*Longitudinal Separation of Economic Inscriptions and Discursive Service Offers*

- **Classification design (7 explicit categories)**: `structured_inscription`, `discursive_service_offer`, `economic_discussion`, `roleplay_simulation`, `technical_token_discussion`, `ambiguous_mixed`, `unrelated_or_unknown`. No opaque ML classifier is permitted without independent human validation.
- **Confirmatory analyses** (Holm-Bonferroni FWER `α = 0.05` across `H-A-01..03`; `H-A-04` marked **untestable**):
  - `H-A-01`: Monthly proportion trend of `is_structured_inscription` across `2026-02..10` using author-clustered logistic/trend model + cluster bootstrap; negative control on unrelated technical JSON posts.
  - `H-A-02`: Observed `dual_layer_author_share` compared against `NM-05` activity-conditioned random-label permutation (`1,000` iter) among authors with `≥2` posts (sensitivity `≥5` posts).
  - `H-A-03`: Negative-binomial / zero-inflated reply count model with author-clustered SEs comparing `discursive_service_offer` vs. `structured_inscription` (controlling for month and log follower/karma where available).
- **Mandatory boundary**: Results describe **observable payload syntax and discursive categories**, never completed transactions, settlements, or commercial intent.
- **Sensitivity checks**: Exclude top `1%` super-posters, vary strict vs. permissive JSON payload parser, stratify across tri-state `platform_is_spam` (`EQ-F-02`).
