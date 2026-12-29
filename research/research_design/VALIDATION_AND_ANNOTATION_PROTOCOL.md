# Validation and Annotation Protocol

Machine-readable config: [validation_protocol.json](../../outputs/research_design/validation_protocol.json)

## 1. Classification Validation (Programme A — Fresh Blinded Sample)
- **Sample**: `400` newly drawn stratified posts (`100` structured inscription, `100` candidate service offer, `100` ambiguous/mixed, `100` random background) — completely independent of restricted historical R1/R2 keys.
- **Categories (7)**: `structured_inscription`, `discursive_service_offer`, `economic_discussion`, `roleplay_simulation`, `technical_token_discussion`, `ambiguous_mixed`, `unrelated_or_unknown`.
- **Review protocol**: Two independent blinded reviewers; explicit uncertainty option; adjudication by third reviewer or documented tie-break rule; report **Cohen's κ**, **Krippendorff's α**, percent agreement, per-class **precision/recall/F1**, and full confusion matrix.

## 2. Network Invariant Validation (`C + G` & `F`)
- `sum(out_weight) == sum(in_weight)` for non-self graph.
- `self_loop=1` strictly separated from non-self dyads.
- `sum(monthly_edges.weight) == global_edges.total_events`.
- Exact degree-sequence equality verified on `NM-01` rewirings (`jasyn.research_design.invariants.degree_sequences_equal`).
- Isolated nodes, missing authors (`author_id_canonical IS NULL`), and multi-submolt primary-assignment ambiguities explicitly audited.

## 3. Content Recurrence Sensitivity (`B + E`)
- Exact-duplicate removal, paraphrase/similarity threshold sweep, template/boilerplate filter, author-concentration stratification, and `NM-07` time-reversed negative control.
