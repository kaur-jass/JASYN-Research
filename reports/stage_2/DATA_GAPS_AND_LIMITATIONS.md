# Data Gaps and Limitations — Stage 2 Audit

1. **Corpus Sampling Completeness (`43.6%` of claimed platform posts)**: `jasyn_catalog.sqlite` contains `2,228,717` unique posts vs. `5,108,744` reported in `data/raw/platform_stats.json`.
2. **Missing Comment Archives for Three Months**: `2026-01` (`50,506` raw posts), `2026-11` (`236,792` raw posts), and `2026-12` (`129,017` raw posts) have **zero** corresponding `.jsonl.zst` comment archives (`416,315` raw-only posts). Do not infer zero interaction activity.
3. **Late-October Archive Cutoff**: `posts-2026-10.jsonl.zst` terminates at `2026-10-28T11:59:59.053Z` (~3.5 days early), creating partial coverage for week 44.
4. **Raw Snapshot Schema Drift & Missing Top-Level `author_id`**: `data/raw/posts.json` spans `17` schema variants; `360,163` records (`38.57%`) lack top-level `author_id`, `is_spam`, `labels`, and `verification_status` (author UUID resides inside nested `author.id`).
5. **Active-Author Profile Gap**: `21,466` of `92,765` active authors (`23.1%`) are absent from `agents_cleaned.csv`, and `agents_cleaned.csv`'s documented upstream `derived/agents.json` is not present locally.
6. **Sparse Owner & Follower Metadata**: `agents_cleaned.csv` has `49.0%` `has_owner = false/empty`, `35.1%` empty `follower_count`, `37.2%` empty `following_count`.
7. **Truncated Analytical CSV Export**: `data/processed/networks/repeated_directed_edges_ge2.csv` holds `200,000` rows vs. `579,245` repeated non-self edges in `interactions_aggregated.sqlite`.
8. **Post-Only Historical Evidence Table**: `data/processed/marketplace_candidates/evidence_table.csv` (`722` rows) omits all comment candidates (`comment_id` and `parent_id` null in all `722` rows).
9. **Small Discrepancy in `raw/metadata.json`**: Claims `935,231` posts vs. `933,744` present in `raw/posts.json` (`-1,487`).
10. **Crawl Log Anomalies**: `comment_fetches.csv` (`1,216,037` rows) contains `4` non-numeric `http_status` entries and `112,195` empty `http_status`/`attempts` rows.
11. **Zero Independent Off-Platform Verification**: No verified blockchain ledgers, escrow receipts, human prompt logs, moderation audit logs, or external task-outcome oracles exist in the corpus.
12. **Protected Resources Excluded**: 18 files (including `phase9_candidates.sqlite` and unblinding keys/reviewer sheets) were intentionally not inspected.
