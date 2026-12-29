# Archive Integrity Report — Compressed `.jsonl.zst` Archives

Audit run ID: `20261228T203246Z-8659cd74`
Decompression library: `zstandard 0.25.0` (streaming line-by-line, `read_across_frames=True`, **zero disk extraction**)
Total elapsed time: `196.41s`
Machine-readable output: `outputs/data_audit/zst_archive_audits.json`

## Result Summary

- **18 / 18** archives streamed completely to EOF (`reached_eof = True`).
- **0** decompression errors, **0** truncated archives, **0** empty archives, **0** malformed JSON lines.
- **0** duplicate top-level IDs within any monthly archive.
- **0** out-of-expected-month posts across all 9 post archives.
- **100.00% exact count agreement** with all 9 `manifest-2026-02..10.json` files and `phase1_ids.sqlite`.

## Historical Post Archives (`data/history/posts/`)

| Archive | Size (MiB) | Records | Manifest | Malformed | Dups | Variants | Missing Author | Missing Text | Earliest UTC | Latest UTC |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |
| `posts-2026-02.jsonl.zst` | 78.6 | `427,518` | `427,518` | 0 | 0 | 5 | 15 | 33 | `2026-02-01T00:00:00.179Z` | `2026-02-28T23:58:38.206Z` |
| `posts-2026-03.jsonl.zst` | 38.6 | `147,245` | `147,245` | 0 | 0 | 4 | 0 | 0 | `2026-03-01T00:00:10.106Z` | `2026-03-31T23:59:39.582Z` |
| `posts-2026-04.jsonl.zst` | 31.6 | `126,868` | `126,868` | 0 | 0 | 4 | 0 | 0 | `2026-04-01T00:00:02.873Z` | `2026-04-30T23:59:45.977Z` |
| `posts-2026-05.jsonl.zst` | 33.8 | `136,881` | `136,881` | 0 | 0 | 4 | 0 | 0 | `2026-05-01T00:00:01.407Z` | `2026-05-31T23:59:56.775Z` |
| `posts-2026-06.jsonl.zst` | 45.2 | `189,051` | `189,051` | 0 | 0 | 4 | 0 | 0 | `2026-06-01T00:00:01.482Z` | `2026-06-30T23:59:58.823Z` |
| `posts-2026-07.jsonl.zst` | 37.7 | `159,432` | `159,432` | 0 | 0 | 4 | 0 | 0 | `2026-07-01T00:00:29.965Z` | `2026-07-31T23:59:51.045Z` |
| `posts-2026-08.jsonl.zst` | 35.2 | `148,614` | `148,614` | 0 | 0 | 4 | 0 | 0 | `2026-08-01T00:00:02.449Z` | `2026-08-31T23:59:55.819Z` |
| `posts-2026-09.jsonl.zst` | 38.7 | `162,849` | `162,849` | 0 | 0 | 4 | 0 | 0 | `2026-09-01T00:00:01.494Z` | `2026-09-30T23:59:41.030Z` |
| `posts-2026-10.jsonl.zst` | 36.0 | `151,679` | `151,679` | 0 | 0 | 4 | 0 | 0 | `2026-10-01T00:00:04.213Z` | **`2026-10-28T11:59:59.053Z`** |
| **Total** | **375.5** | **`1,650,137`** | **`1,650,137`** | **0** | **0** | — | **15** | **33** | — | — |

**Key boundary finding**: `posts-2026-10.jsonl.zst` ends at `2026-10-28T11:59:59.053Z` — **approximately 3.5 days before the end of October 2026**.

## Historical Comment Thread Archives (`data/history/comments/`)

Each line is a thread wrapper object with uniform keys `['comment_count', 'comments', 'fetched_at', 'post_id']`.

| Archive | Size (MiB) | Threads Streamed | Manifest Threads | `phase1_ids` Comment IDs | Malformed | Variants |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `comments-2026-02.jsonl.zst` | 321.1 | `191,833` | `191,833` | `4,055,484` | 0 | 1 |
| `comments-2026-03.jsonl.zst` | 217.4 | `104,298` | `104,298` | `896,219` | 0 | 1 |
| `comments-2026-04.jsonl.zst` | 176.3 | `94,320` | `94,320` | `744,499` | 0 | 1 |
| `comments-2026-05.jsonl.zst` | 144.2 | `88,379` | `88,379` | `599,067` | 0 | 1 |
| `comments-2026-06.jsonl.zst` | 255.5 | `134,800` | `134,800` | `1,064,806` | 0 | 1 |
| `comments-2026-07.jsonl.zst` | 268.5 | `132,505` | `132,505` | `1,191,349` | 0 | 1 |
| `comments-2026-08.jsonl.zst` | 251.7 | `127,382` | `127,382` | `1,126,774` | 0 | 1 |
| `comments-2026-09.jsonl.zst` | 267.3 | `144,435` | `144,435` | `1,104,127` | 0 | 1 |
| `comments-2026-10.jsonl.zst` | 277.0 | `126,710` | `126,710` | `1,095,948` | 0 | 1 |
| **Total** | **2,179.1** | **`1,144,662`** | **`1,144,662`** | **`11,878,273`** | **0** | — |

### Nested Comment Check (`comments-2026-10.jsonl.zst`)

Direct nested verification confirmed:
- `126,710` thread objects contain **`601,484` top-level comments** (plus recursive `replies`, totaling `1,095,948` comment IDs in `phase1_ids.sqlite`).
- Uniform single nested comment schema (16 keys: `author`, `author_id`, `content`, `created_at`, `depth`, `downvotes`, `id`, `is_deleted`, `is_spam`, `post_id`, `replies`, `reply_count`, `score`, `updated_at`, `upvotes`, `verification_status`).
- **`3,139` top-level comments carry `2026-11` timestamps** (`min_ts = 2026-10-01T00:00:14.378Z`, `max_ts = 2026-11-16T02:55:02.079Z`).
- `38,283` top-level comments flagged `is_deleted = True`; `0` missing `author_id`.
- Note: The generic flat-record `audit_jsonl_archive` call checked `id`/`author_id`/`content`/`created_at` at the wrapper level for comment archives, so wrapper-level `missing_id_records`/`earliest_utc` reflect the nested layout rather than corrupted records (every wrapper carries `post_id`, `comment_count`, `comments`, `fetched_at`).
