# Schema Drift Report — Stage 2 Audit

## Summary of Observed Structural Drift

| Dataset Group | Variants Observed | Severity | Compatibility Assessment |
| --- | ---: | --- | --- |
| `data/raw/posts.json` | **`17`** | **High** | Requires schema-aware canonical ingestion (Stage 5); cannot assume top-level `author_id`, `is_spam`, `labels`, or `verification_status` exist on every record. |
| `data/history/posts/posts-2026-02..10.jsonl.zst` | `5` (`2026-02`), `4` (`2026-03..10`) | Low | Minor optional field variance (`url`, null `submolt` in `2026-02`). Dominant 20-key schema consistent across all 9 months. |
| `data/raw/submolts.json` | `3` | Low | `601` records omit `description`; `3` records omit `created_by` (and carry empty `creator_id`). |
| `data/history/comments/comments-2026-02..10.jsonl.zst` | `1` wrapper / `1` nested (`2026-10`) | None | Fully uniform top-level schema across all 9 months. |
| Uncompressed `.jsonl` files (`5` files) | `1` each | None | Consistent single schema per file. |
| Accessible CSVs (`71` files) | `0` row-width mismatches | None | Consistent headers and widths across all rows. |

## Detailed Breakdown of `data/raw/posts.json` Drift (`933,744` records)

1. **Legacy / Minimal Crawl Schema (`360,163` records — `38.57%`)**:
   - Variant `df1ebc5828a4eda8` (`324,885` rows) & `2167acf1afbc425a` (`35,278` rows):
   - **Absent fields**: `author_id`, `hot_score`, `is_deleted`, `is_locked`, `is_pinned`, `is_spam`, `labels`, `score`, `type`, `updated_at`, `verification_status`.
   - **Additional fields**: `comments_source`, `url`, and (on `35,278` rows) `ai_reviewed_at`.
   - **Impact**: Naive consumers reading `record["author_id"]` lose 38.6% of raw posts unless falling back to nested `author["id"]` (as `jasyn_catalog.sqlite` did).
2. **Primary Modern Schema (`521,321` + `16,915` with `url` = `57.64%`)**:
   - Contains full 20-key modern structure including `labels` (`dict`) and `verification_status`.
3. **Transitional / Partial Variants (remaining `3.79%`)**:
   - `labels` present on `538,517` of `933,744` records (`57.7%`).
   - `is_spam` & `verification_status` present on `572,986` (`61.4%`).
   - `comments_source` present on `392,588` (`42.0%`).
   - `content` is `null` or missing on `487` absent + `6,879` null/empty occurrences.
   - `submolt` is `null` on `2` records; `author` is `null` on `4` records.

## Recommendations for Stage 5 Ingestion

- Normalize both modern and legacy `raw/posts.json` schemas into a canonical typed record without modifying source files.
- Extract `author_id` from top-level `author_id` with fallback to nested `author.id`.
- Preserve `schema_variant_id` or `source_origin` so downstream spam/label filters do not treat missing `is_spam` or `labels` as `False`.
