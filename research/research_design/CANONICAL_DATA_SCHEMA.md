# Canonical Data Schema (`v1.0.0`)

Implemented in `src/jasyn/ingestion/canonical_post.py` and `canonical_ingestion.py`.
Version metadata: [SCHEMA_VERSION.json](../../outputs/canonical_data/SCHEMA_VERSION.json).

## Design Principles
- **Immutable source inputs**: Never rewrites `data/raw/posts.json` or `data/history/posts/*.jsonl.zst`.
- **17 raw schema variants supported**: Every audited key-set from Stage 2 (`outputs/data_audit/raw_posts_deep_audit.json`) canonicalizes cleanly via SHA-256 16-hex key-set fingerprinting (`source_schema_variant`).
- **Four-state field preservation**: `field_states[field] ∈ {present, absent, null, invalid}`. Missing `is_spam` is **never** coerced to `False`.
- **Author identity fallback**:
  1. Valid top-level `author_id` UUID → `top_level_author_id` (`high`).
  2. Otherwise valid nested `author.id` UUID → `nested_author_id` (`medium_fallback`).
  3. Otherwise `resolved_author_id = None` → `unresolved` (`none`).
  Never infers ownership from usernames, wallet strings, or profile text.
- **Deduplication**: Deduplicates strictly by `canonical_post_id` (UUID). Distinct posts sharing identical text are **retained**. Full traceability recorded in `SOURCE_TO_CANONICAL_MAPPING.csv` and `REJECTED_RECORDS.csv`.
- **Timestamps**: Original `created_at_raw` preserved alongside UTC-normalized `created_at_utc` and `created_at_state`.
