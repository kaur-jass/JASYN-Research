# Duplicate Record Report — Stage 2 Audit

## Within-Dataset Duplicate Checks

| Dataset | Physical Records | Unique IDs Tracked | Duplicates Detected | Missing IDs | Metric Status |
| --- | ---: | ---: | ---: | ---: | --- |
| `data/history/posts/posts-2026-02..10.jsonl.zst` (9 files) | `1,650,137` | `1,650,137` | `0` | `0` | `estimated` (64-bit BLAKE2b digest; uncapped) |
| `data/history/comments/comments-2026-02..10.jsonl.zst` (9 files) | `1,144,662` threads | `1,144,662` (`phase1_ids.sqlite`) | `0` | `0` | Exact via SQLite PK |
| `data/raw/posts.json` | `933,744` | `933,744` | `0` | `0` | `estimated` (64-bit BLAKE2b digest; uncapped) |
| `data/raw/submolts.json` | `34,055` | `34,055` | `0` | `0` | `exact` (raw string set) |
| `data/processed/cleaned/agents_cleaned.csv` | `71,299` | `71,299` | `0` | `0` | `exact` (raw string set) |
| `data/processed/cleaned/submolts_cleaned.csv` | `34,055` | `34,055` | `0` | `0` | `exact` (raw string set) |
| `data/processed/interactions/sample_interactions.jsonl` | `2,000` | `2,000` | `0` | `0` | `exact` |
| `data/processed/marketplace_candidates/evidence_table.jsonl` | `722` | `722` | `0` | `0` | `exact` |
| `data/processed/annotation/human_validation_dataset_context_enriched.jsonl` | `240` | `240` | `0` | `0` | `exact` |
| `data/processed/validation/human_validation_dataset.jsonl` | `240` | `240` | `0` | `0` | `exact` |
| `data/processed/annotation/human_annotation_pilot_20.jsonl` | `20` | `20` | `0` | `0` | `exact` |

## Cross-Dataset Logical Overlap

### Historical Posts vs. Raw Posts (`jasyn_catalog.sqlite.posts`)
- Physical union across sources: `1,650,137 + 933,744 = 2,583,881` post observations.
- Logical unique posts (`post_id`): **`2,228,717`**.
- **Cross-source overlap (`in_history = 1 AND in_raw = 1`): `355,164` duplicate observations** (properly unified in `jasyn_catalog.sqlite`).
- History-only posts: `1,294,973`.
- Raw-only posts: `578,580`.

### Cross-Month Archive Overlap
- Historical post archives (`2026-02`..`2026-10`): **`0` out-of-expected-month records** and exact sum equality (`1,650,137 == 1,650,137` unique `post_id` in `phase1_ids.sqlite.post_ids`), proving **zero cross-month post duplication** across `.jsonl.zst` files.
- Historical comment thread archives: exact sum equality (`1,144,662 == 1,144,662` unique `post_id` in `phase1_ids.sqlite.thread_post_ids`), proving **zero cross-month thread duplication**.
- Note: Downstream analyses combining `data/history/posts/` and `data/raw/posts.json` **must deduplicate by `id`**, otherwise `355,164` posts will be double-counted.
