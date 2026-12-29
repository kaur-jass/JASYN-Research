# Raw, Cleaned, and Derived Data Reconciliation Report

## Source-to-Derived Reconciliation Table

| Relationship | Source Count | Derived Count | Difference | Explanation / Status |
| --- | ---: | ---: | ---: | --- |
| `manifest-2026-02..10.json` posts vs. `posts-*.jsonl.zst` | `1,650,137` | `1,650,137` | `0` | **EXACT MATCH** across all 9 months. |
| `posts-*.jsonl.zst` vs. `phase1_ids.sqlite.post_ids` | `1,650,137` | `1,650,137` | `0` | **EXACT MATCH** across all 9 months. |
| `posts-*.jsonl.zst` vs. `jasyn_catalog.sqlite.posts (in_history=1)` | `1,650,137` | `1,650,137` | `0` | **EXACT MATCH**. |
| `manifest-2026-02..10.json` threads vs. `comments-*.jsonl.zst` | `1,144,662` | `1,144,662` | `0` | **EXACT MATCH** across all 9 months. |
| `comments-*.jsonl.zst` vs. `phase1_ids.sqlite.thread_post_ids` | `1,144,662` | `1,144,662` | `0` | **EXACT MATCH** across all 9 months. |
| `raw/posts.json` vs. `jasyn_catalog.sqlite.posts (in_raw=1)` | `933,744` | `933,744` | `0` | **EXACT MATCH** (catalog extracts nested `author.id`, reducing missing `author_id` from `360,163` to `15`). |
| `raw/metadata.json` (`crawl_history.stats.posts`) vs. `raw/posts.json` | `935,231` | `933,744` | `-1,487` | **Unexplained small discrepancy** (likely crawl-time count vs. final serialized/deduplicated dump). |
| `raw/platform_stats.json` (`total_posts`) vs. `jasyn_catalog.sqlite` | `5,108,744` | `2,228,717` | `-2,880,027` | **Expected partial corpus** (`43.6%` of claimed platform lifetime posts captured locally). |
| `raw/submolts.json` vs. `cleaned/submolts_cleaned.csv` | `34,055` | `34,055` | `0` | **EXACT MATCH** (matches `platform_stats.json` `submolt_count=34,055`). |
| `derived/agents.json` vs. `cleaned/agents_cleaned.csv` | *(missing)* | `71,299` | N/A | **Source file absent** from `C:\Desktop\Jasyn2\data\` (cited by `cleaning_decisions.json`). |
| `jasyn_catalog.sqlite.author_presence` vs. `agents_cleaned.csv` | `92,765` | `71,299` | `-21,466` | **Explained gap**: `21,466` active authors lack profile rows; `1,707` profile rows lack activity in corpus. |
| `phase1_ids.sqlite.comment_ids` vs. `interactions_aggregated.sqlite` | `11,878,273` | `11,878,154` | `-119` | **EXACT EXPLAINED DIFFERENCE**: `39` invalid/missing comment author + `79` missing post author + `1` missing parent author (`39+79+1 = 119`) per `interaction_anomalies_summary.json`. |
| `interactions_aggregated.sqlite` repeated non-self edges (`>=2`) vs. `networks/repeated_directed_edges_ge2.csv` | `579,245` | `200,000` | `-379,245` | **Documented/observed cap**: CSV retains top `200,000` rows only; use SQLite for complete set. |
| `marketplace_indicator_summary.json` flagged rows vs. `evidence_table.csv` | `115,398` candidates | `722` | `-114,676` | **Sampled/capped post-only subset**: all `722` rows have null `comment_id` and `parent_id`. |

## Lineage Integrity Conclusions

- **High lineage integrity** across the core historical archive → `phase1_ids.sqlite` → `jasyn_catalog.sqlite` → `interactions_aggregated.sqlite` chain (every difference is either `0` or exactly explained to the single record).
- **Incomplete upstream provenance** for `agents_cleaned.csv` (`derived/agents.json` missing locally) and minor unexplained `-1,487` count difference between `raw/metadata.json` and `raw/posts.json`.
- **No restricted files** (`checkpoints/`, `backups/`, unblinding keys, reviewer R1/R2 sheets) were accessed during reconciliation.
