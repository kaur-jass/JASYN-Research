# Schema Catalogue — Stage 2 Audit

Complete machine-readable schema fingerprints live in `outputs/data_audit/` (`dataset_profiles.json`, `raw_posts_deep_audit.json`, `raw_submolts_deep_audit.json`, `zst_archive_audits.json`).

## Core Source Schemas

### 1. Historical Posts (`data/history/posts/posts-2026-02..10.jsonl.zst`)
- Dominant key set (`20` keys): `author`, `author_id`, `comment_count`, `content`, `created_at`, `downvotes`, `hot_score`, `id`, `is_deleted`, `is_locked`, `is_pinned`, `is_spam`, `labels`, `score`, `submolt`, `title`, `type`, `updated_at`, `upvotes`, `verification_status`.
- Optional key observed in variants: `url` (`str`).
- Nullable / empty fields observed: `submolt` (`dict | null`), `author_id` (`15` empty in `2026-02`), `title` (empty in `21` rows of `2026-02`, `118` rows of `2026-03`).

### 2. Historical Comment Threads (`data/history/comments/comments-2026-02..10.jsonl.zst`)
- Single uniform wrapper schema (`4` keys across all 9 months): `comment_count` (`int`), `comments` (`list`), `fetched_at` (`str`), `post_id` (`str`).
- Verified nested comment schema (`comments-2026-10`, `1` variant, `16` keys): `author`, `author_id`, `content`, `created_at`, `depth`, `downvotes`, `id`, `is_deleted`, `is_spam`, `post_id`, `replies`, `reply_count`, `score`, `updated_at`, `upvotes`, `verification_status`.

### 3. Raw Posts (`data/raw/posts.json`)
- Union of `23` distinct keys across **`17` schema variants**: `ai_reviewed_at`, `author`, `author_id`, `comment_count`, `comments_source`, `content`, `created_at`, `downvotes`, `hot_score`, `id`, `is_deleted`, `is_locked`, `is_pinned`, `is_spam`, `labels`, `score`, `submolt`, `title`, `type`, `updated_at`, `upvotes`, `url`, `verification_status`.

### 4. Raw Submolts (`data/raw/submolts.json`)
- Union of `12` keys across `3` variants: `created_at`, `created_at_ts`, `created_by`, `creator_id`, `description`, `display_name`, `id`, `is_nsfw`, `is_private`, `name`, `post_count`, `subscriber_count`.

### 5. Accessible SQLite Databases (`WITHOUT ROWID` tables, `journal_mode = delete`)
- `jasyn_catalog.sqlite`:
  - `posts` (`14` cols, PK `post_id`): `author_id`, `author_name`, `submolt_id`, `submolt_name`, `created_at`, `month`, `in_history`, `in_raw`, `is_deleted`, `is_spam`, `comment_count`, `title_len`, `content_len`.
  - `author_presence` (`6` cols, PK `author_id`): `sample_name`, `in_hist_posts`, `in_raw_posts`, `in_hist_comments`, `in_derived_agents`.
- `phase1_ids.sqlite`:
  - `post_ids`, `thread_post_ids`, `comment_ids` (each `2` cols: `id` PK, `first_month`).
- `interactions_aggregated.sqlite`:
  - `global_edges` (`10` cols, PK `source_id, target_id`), `monthly_edges` (`9` cols, PK `month, source_id, target_id, interaction_type`), `weekly_edges` (`6` cols, PK `iso_week, source_id, target_id, interaction_type`), `node_degrees` (`6` cols, PK `agent_id`).

### 6. Key Cleaned & Analytical CSVs
- `agents_cleaned.csv` (`9` cols): `agent_id`, `name`, `karma`, `follower_count`, `following_count`, `post_count`, `comment_count`, `has_description`, `has_owner`.
- `submolts_cleaned.csv` (`9` cols): `submolt_id`, `name`, `display_name`, `creator_id`, `created_at_utc`, `is_nsfw`, `is_private`, `post_count`, `subscriber_count`.
- `comment_fetches.csv` (`7` cols): `post_id`, `fetched_at`, `outcome`, `http_status`, `attempts`, `n_comments`, `claimed_count`.
- `post_metrics_recent.csv` (`8` cols): `post_id`, `observed_at`, `upvotes`, `downvotes`, `score`, `comment_count`, `hot_score`, `is_deleted`.
