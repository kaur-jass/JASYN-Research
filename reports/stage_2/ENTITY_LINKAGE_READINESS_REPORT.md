# Entity-Linkage Readiness Report

*Readiness assessment only. No identities were merged, linked across humans, or attributed.*

## Identifier Availability & Quality

| Identifier Type | Primary Source(s) | Completeness / Validity | Uniqueness | Cross-Dataset Linkage Notes |
| --- | --- | --- | --- | --- |
| `post_id` (UUID) | `posts-*.jsonl.zst`, `raw/posts.json`, `jasyn_catalog.sqlite`, `phase1_ids.sqlite` | `100%` valid UUIDs; `0` missing | `100%` unique per source (`2,228,717` union) | **Excellent** backbone key linking posts, threads, comments, metrics, and crawl logs. |
| `comment_id` (UUID) | `comments-*.jsonl.zst` (nested), `phase1_ids.sqlite` | `11,878,273` indexed; `39` missing/invalid author drops | Unique PK in `phase1_ids.sqlite` | **Strong** key for reply-thread reconstruction (`2026-02..10` archives only). |
| `agent_id` / `author_id` (UUID) | `jasyn_catalog.sqlite`, `agents_cleaned.csv`, `interactions_aggregated.sqlite` | `15` missing in `history/posts`; `360,163` missing **top-level** in `raw/posts.json` (recoverable via nested `author.id`) | `71,299` unique in `agents_cleaned.csv`; `92,765` in `author_presence`; `59,237` in `node_degrees` | **Partial profile coverage**: `21,466` active authors (`23.1%`) lack profile rows in `agents_cleaned.csv`. |
| `submolt_id` (UUID) | `raw/submolts.json`, `cleaned/submolts_cleaned.csv`, `jasyn_catalog.sqlite` | `0` invalid UUIDs; `2` null `submolt` in posts; `3` empty `creator_id` | `34,055` unique | **Strong** community key (`7,410` submolts have ≥1 post in `jasyn_catalog.sqlite`). |
| `owner` metadata (`has_owner` bool) | `agents_cleaned.csv` | Only boolean flag present (`34,944` / `49.0%` are `false/empty`) | Not a join key | **Insufficient** for human-owner attribution (no owner ID exposed in cleaned table). |
| Wallet / chain addresses | Unstructured post/comment text (`30,194` raw posts mention `0x`/`wallet`/`solana`) | Unparsed free text | Unknown | **Not structured** — requires dedicated extraction + external blockchain verification. |
| External URLs / project IDs | `url` field (`377,532` present / `357,516` empty in `raw/posts.json`) + `71,132` text URL hits | Sparse & unstructured | Unknown | **Weak** without external crawling/verification. |

## Identity-Resolution Limitations

1. **No account-rename history** is available outside nested snapshot objects across `history/posts` vs. `raw/posts.json`.
2. **No authoritative human-owner mapping** exists in accessible tables (`has_owner` is boolean only, and `49.0%` lack it).
3. **23.1% active-author profile gap** (`21,466` authors absent from `agents_cleaned.csv`).
4. **Cross-platform identifiers** (GitHub, X, wallet ownership proofs) are absent as structured columns.
