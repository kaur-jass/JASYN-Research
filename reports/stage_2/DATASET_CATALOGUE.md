# Dataset Catalogue — Stage 2 Audit

Machine-readable full catalogue (all 179 files): [DATASET_INVENTORY.csv](DATASET_INVENTORY.csv)

## Summary by Format and Inspection Status

| Format | Accessible Files | Inspected to EOF | Total Records / Rows |
| --- | ---: | ---: | --- |
| `.jsonl.zst` (posts) | `9` | `9` | `1,650,137` post objects |
| `.jsonl.zst` (comments) | `9` | `9` | `1,144,662` thread objects (`11,878,273` nested comment IDs per `phase1_ids.sqlite`) |
| `.json` (raw + processed) | `33` | `33` | `posts.json`: `933,744`; `submolts.json`: `34,055`; `crawl_runs.json`: `260`; 9 manifests; 21 summaries |
| `.csv` | `71` | `71` | Largest: `comment_fetches.csv` (`1,216,037`), `post_metrics_recent.csv` (`665,657`), `repeated_directed_edges_ge2.csv` (`200,000`) |
| `.jsonl` (uncompressed) | `5` | `5` | `sample_interactions.jsonl` (`2,000`), `evidence_table.jsonl` (`722`), `human_validation_dataset*.jsonl` (`240`×2), `pilot_20.jsonl` (`20`) |
| `.sqlite` (outside checkpoints) | `3` | `3` | `jasyn_catalog.sqlite` (`2,321,482` rows), `phase1_ids.sqlite` (`14,673,072` rows), `interactions_aggregated.sqlite` (`5,720,738` rows) |
| `.md` / `.txt` | `31` | `31` | Historical reports, instructions, and logs (line counts recorded) |
| **Restricted / Excluded** | **18** | **0 (prohibited)** | Metadata only; blocked by `ProtectionPolicy` |
| **Total** | **179** | **161 accessible** | **0 uninspected accessible files** |

## Major Anchor Datasets

| Path | Role | Exact Records | Primary Key(s) | Key Caveat |
| --- | --- | ---: | --- | --- |
| `data/history/posts/posts-2026-02..10.jsonl.zst` | Historical archive | `1,650,137` | `id` | Ends `2026-10-28T11:59:59Z`; missing `2026-01`, `11`, `12` |
| `data/history/comments/comments-2026-02..10.jsonl.zst` | Historical archive | `1,144,662` threads | `post_id` (nested `id`) | Nested recursive `replies`; `2026-10` holds `2026-11` comments |
| `data/raw/posts.json` | Raw snapshot | `933,744` | `id` | `17` schema variants; `360,163` missing top-level `author_id` |
| `data/raw/submolts.json` | Raw snapshot | `34,055` | `id` | `3` missing `creator_id`; `601` missing `description` |
| `data/raw/comment_fetches.csv` | Raw crawl log | `1,216,037` | `post_id`, `fetched_at` | `4` non-numeric `http_status`; `112,195` empty `http_status`/`attempts` |
| `data/raw/post_metrics_recent.csv` | Raw metrics | `665,657` | `post_id`, `observed_at` | `0` nulls; `817` negative `score` values |
| `data/processed/cleaned/agents_cleaned.csv` | Derived cleaned | `71,299` | `agent_id` | Upstream `derived/agents.json` absent; misses `21,466` active authors |
| `data/processed/cleaned/submolts_cleaned.csv` | Derived cleaned | `34,055` | `submolt_id` | Exact match to `submolts.json` |
| `data/processed/indexes/jasyn_catalog.sqlite` | Derived index | `2,228,717` posts / `92,765` authors | `post_id` / `author_id` | Unifies raw + history posts (~43.6% of claimed `5.1M` platform posts) |
| `data/processed/indexes/phase1_ids.sqlite` | Derived index | `14,673,072` ID rows | `id` per table | Exact match to manifests (`1,650,137` posts; `1,144,662` threads) |
| `data/processed/interactions/interactions_aggregated.sqlite` | Derived interactions | `11,878,154` events | composite keys | Exact internal reconciliation across all 4 tables |
| `data/processed/networks/repeated_directed_edges_ge2.csv` | Analytical output | `200,000` | `source_id`, `target_id` | **Capped** at `200,000` vs `579,245` repeated non-self edges in SQLite |
| `data/processed/marketplace_candidates/evidence_table.csv` | Historical output | `722` | `evidence_id` | **Post-only** (`comment_id` and `parent_id` null in all `722` rows) |
| `data/processed/phase9_prohibited_marketplace/phase9_contextual_classification_results.csv` | Historical output | `10,182` | candidate record | Heuristic tier-1 candidates (`406` actionable) |
| `data/processed/phase10_validation/phase10_content_linked_network.csv` | Historical output | `59,631` | edge rows | `57,408` rows have empty `associated_candidate_uid` |

## Top-10 Accessible Files by Row Count (CSV)

1. `data/raw/comment_fetches.csv`: `1,216,037` rows (`7` cols)
2. `data/raw/post_metrics_recent.csv`: `665,657` rows (`8` cols)
3. `data/processed/networks/repeated_directed_edges_ge2.csv`: `200,000` rows (`8` cols)
4. `data/processed/cleaned/agents_cleaned.csv`: `71,299` rows (`9` cols)
5. `data/processed/phase10_validation/phase10_content_linked_network.csv`: `59,631` rows (`17` cols)
6. `data/processed/cleaned/submolts_cleaned.csv`: `34,055` rows (`9` cols)
7. `data/processed/networks/core_graph_node_metrics.csv`: `20,576` rows (`7` cols)
8. `data/processed/phase9_prohibited_marketplace/phase9_contextual_classification_results.csv`: `10,182` rows (`32` cols)
9. `data/processed/networks/degree_distribution.csv`: `1,558` rows (`3` cols)
10. `data/processed/marketplace_candidates/evidence_table.csv`: `722` rows (`16` cols)
