# Stage 2 Audit Methodology

## Principles
- **Read-only source preservation**: No file under `data/` was modified, renamed, moved, or repaired.
- **Protection-policy gating**: Every file read, stream, and SQLite open passed through `jasyn.core.data_protection.ProtectionPolicy.assert_allowed(...)`.
- **Bounded-memory streaming**: No multi-gigabyte file was loaded into RAM.
  - `.jsonl.zst`: line-by-line streaming via `zstandard 0.25.0` (`stream_reader(read_across_frames=True)`), zero disk extraction.
  - `data/raw/posts.json` (`1.57 GB`) & `submolts.json` (`32 MB`): incremental `json.JSONDecoder.raw_decode` via `jasyn.data_quality.audit_metrics.stream_json_array` (`2 MiB` chunk size).
  - `.csv`: streaming `csv.reader` with enlarged `field_size_limit`.
  - `.sqlite`: URI `mode=ro&immutable=1` + `PRAGMA query_only = ON`.
- **Explicit exactness labels**: Every reported count indicates `exact`, `estimated` (e.g., 64-bit BLAKE2b digest duplicate tracking), `sampled`, `unavailable`, or `not_inspected`.

## Execution Runs & Provenance
- Structured audit (`csv`/`json`/`jsonl`/`sqlite`/`md`/`txt`): run ID `20261228T203246Z-9dd9688a`, elapsed `123.25s`, provenance in `outputs/provenance/stage2_structured_provenance.jsonl`, checkpoint in `outputs/data_audit/structured_audit_checkpoint.jsonl`.
- Archive audit (`18` `.jsonl.zst` files): run ID `20261228T203246Z-8659cd74`, elapsed `196.41s`, provenance in `outputs/provenance/stage2_archives_provenance.jsonl`, checkpoint in `outputs/data_audit/archive_audit_checkpoint.jsonl`.
- Nested comment verification (`comments-2026-10.jsonl.zst`): streamed read-only in `15s` confirming top-level `comments`, recursive `replies`, and `3,139` top-level `2026-11` comments.

## Reusable Software Added (`src/jasyn/data_quality/`)
- `audit_metrics.py`, `archive_inventory.py`, `temporal_coverage.py`, `schema_drift.py`, `duplicate_detection.py`, `dataset_completeness.py`, `interaction_coverage.py`, `referential_integrity.py`, `entity_linkage_readiness.py`, `research_sufficiency.py`.
- Minor Stage 1 enhancement: `jasyn.storage.file_readers._open_zstd_text_stream` now passes `read_across_frames=True` (with fallback) and removes two unused `# type: ignore` comments flagged by `mypy --strict`.
