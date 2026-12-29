# Data Quality Report — Stage 2 Audit

Assessed across all seven quality dimensions using exact streaming and read-only SQLite measurements (no arbitrary composite score invented).

## Dimension-by-Dimension Assessment

### 1. Completeness
- **Post corpus coverage**: `jasyn_catalog.sqlite` holds `2,228,717` unique posts vs. `5,108,744` claimed in `platform_stats.json` (**`43.6%` observable coverage**).
- **Archive temporal gaps**: Missing historical post and comment archives for `2026-01`, `2026-11`, and `2026-12` (`416,315` raw-only posts); `posts-2026-10.jsonl.zst` ends `2026-10-28T11:59:59Z`.
- **Agent profile completeness (`agents_cleaned.csv`, `71,299` rows)**:
  - `21,466` active authors in `jasyn_catalog.sqlite.author_presence` (**`23.1%` of `92,765` total authors**) have **no row in `agents_cleaned.csv`**.
  - `34,944` (`49.0%`) have `has_owner = false/empty`.
  - `25,034` (`35.1%`) have empty `follower_count`; `26,535` (`37.2%`) empty `following_count`; `548` (`0.8%`) empty `karma`.
- **Raw posts (`posts.json`, `933,744` rows)**: `360,163` (`38.6%`) missing top-level `author_id`; `6,879` empty/null `content`; `32` missing both title & content; `2` null `submolt`.
- **Raw crawl logs (`comment_fetches.csv`, `1,216,037` rows)**: `112,195` empty `http_status`/`attempts`; `135,317` empty `n_comments`; `18,836` empty `claimed_count`.
- **Historical marketplace evidence (`evidence_table.csv`, `722` rows)**: `comment_id` and `parent_id` empty in all `722` rows (post-only snapshot).

### 2. Uniqueness
- `0` duplicate primary IDs inside `raw/posts.json`, `raw/submolts.json`, `agents_cleaned.csv`, `submolts_cleaned.csv`, all `18` `.jsonl.zst` archives, and all `5` uncompressed `.jsonl` files.
- Cross-source overlap: `355,164` posts appear in **both** `history/posts` and `raw/posts.json` (properly deduplicated in `jasyn_catalog.sqlite`). See [DUPLICATE_RECORD_REPORT.md](DUPLICATE_RECORD_REPORT.md).

### 3. Validity
- `0` malformed JSON lines across all `18` `.jsonl.zst` archives and `5` `.jsonl` files.
- `0` invalid UUIDs in `raw/posts.json`, `raw/submolts.json`, `agents_cleaned.csv`, `submolts_cleaned.csv`.
- `0` invalid timestamps in `raw/posts.json`, `raw/submolts.json`, and all `9` historical post archives.
- `0` CSV row-width inconsistencies across all `71` accessible CSVs.
- **Minor numeric validity anomalies**:
  - `comment_fetches.csv`: **`4` non-numeric values in `http_status`**.
  - `agents_cleaned.csv`: `109` negative `karma` values (potentially valid net downvotes — do not drop blindly).
  - `post_metrics_recent.csv`: `817` negative `score` values (valid net downvotes).

### 4. Consistency
- `interactions_aggregated.sqlite`: **exact 0-difference reconciliation** across `global_edges`, `monthly_edges`, `weekly_edges`, and `node_degrees`.
- **Discrepancy — `metadata.json` vs. `raw/posts.json`**: `935,231` vs. `933,744` (**`1,487` fewer actual rows**).
- **Discrepancy — `repeated_directed_edges_ge2.csv` vs. SQLite**: `200,000` CSV rows vs. `579,245` repeated non-self edges (`total_weight >= 2`) in `global_edges` (CSV is capped at 200k).
- **Schema inconsistency**: `17` schema variants in `raw/posts.json` (see [SCHEMA_DRIFT_REPORT.md](SCHEMA_DRIFT_REPORT.md)).
- **Sort-order inconsistency**: `raw/posts.json` (`845,932` out-of-order transitions) and `raw/submolts.json` (`16,366`).

### 5. Integrity
- `1,650,137` archive posts == manifests == `phase1_ids.sqlite.post_ids` == `jasyn_catalog.sqlite.posts (in_history=1)`.
- `1,144,662` archive threads == manifests == `phase1_ids.sqlite.thread_post_ids`.
- `11,878,273` comment IDs - `119` documented missing-author drops (`39 + 79 + 1`) == `11,878,154` interaction events.
- `phase10_content_linked_network.csv`: `57,408 / 59,631` rows (`96.3%`) lack `associated_candidate_uid` (background/context edges).

### 6. Timeliness
- Collection cutoff: `2026-12-22T08:42:41Z`; `0` future-dated records.
- Historical archive cutoff: `2026-10-28T11:59:59Z` (3.5 days short of month-end).
- `2026-11` comment events cut off at `2026-11-16T03:28:56Z`.

### 7. Provenance
- Historical checksums and cleaning decisions exist, **but** `cleaning_decisions.json` references missing upstream `derived/agents.json`.
- Stage 2 generated append-only provenance registries outside `data/`: `outputs/provenance/stage2_structured_provenance.jsonl` and `outputs/provenance/stage2_archives_provenance.jsonl`.
