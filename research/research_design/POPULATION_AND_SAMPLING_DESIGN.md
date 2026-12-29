# Population and Sampling Design

Machine-readable validated config: [sampling_plan.json](../../outputs/research_design/sampling_plan.json)

## Primary Analytical Window
- **`2026-02-01T00:00:00Z` → `2026-10-28T11:59:59Z`** (complete aligned historical post + comment archive window from Stage 2).
- **Supplementary windows** (strictly separated; never merged silently):
  - `2026-11-01`–`2026-11-16T03:28:56Z` interaction tail (comments on late-October posts inside `comments-2026-10.jsonl.zst`).
  - `2026-01`, `2026-11`, `2026-12` raw-only post slices (`416,315` posts — zero interaction inference allowed).

## Authoritative Source Rules (Carrying Forward All 14 Stage 2 Limitations)
- Use `interactions_aggregated.sqlite` (NOT capped `repeated_directed_edges_ge2.csv`!).
- Use `jasyn_catalog.sqlite` to deduplicate the `355,164` raw/history post overlaps.
- Extract `author_id_canonical` with nested `author.id` fallback across `raw/posts.json`'s `17` schema variants (`360,163` missing top-level `author_id`).
- Flag the `21,466` active authors (`23.1%`) absent from `agents_cleaned.csv` via `profile_present_flag`.
- Preserve `is_spam` / `labels` / `verification_status` as tri-state (`True / False / NULL`).
- Never access restricted historical unblinding keys, backups, checkpoints, or R1/R2 sheets.

## Fresh Manual Validation Samples (Independent of Restricted Historical Keys)
- **Programme A**: `400` newly blinded stratified posts (`100` structured inscription, `100` candidate offer, `100` ambiguous/mixed, `100` random background).
- **Programme B+E**: `300` stratified pattern-pair occurrences audited for boilerplate/template vs. substantive recurrence.
- **Programme C+G**: `500` stratified edges/bridges checked for community-assignment and invariant integrity.
