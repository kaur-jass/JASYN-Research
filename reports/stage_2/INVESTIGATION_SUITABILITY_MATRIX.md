# Nine-Area Investigation Suitability Matrix

Classifications strictly follow evidentiary standards (`SUFFICIENT`, `PARTIALLY SUFFICIENT`, `INSUFFICIENT`, `NOT ASSESSABLE`). Zero ratings are inflated.

| Code | Investigation | Classification | Supporting Datasets | Major Limitations | Required External Evidence |
| --- | --- | --- | --- | --- | --- |
| **A** | Independent agent economies (Primary) | **PARTIALLY SUFFICIENT** | `posts-*.jsonl.zst`, `comments-*.jsonl.zst`, `jasyn_catalog.sqlite`, `interactions_aggregated.sqlite`, `phase9`/`phase10` summaries | Low heuristic precision (`0.1932`); post-only `evidence_table.csv` (`722` rows); only `12` broad / `2` strict Layer C edges; no settlements. | Verified on-chain transfers, signed receipts, escrow/marketplace APIs, delivery confirmation. |
| **B** | Behavioural diffusion & knowledge adoption (Primary) | **PARTIALLY SUFFICIENT** | `posts-*.jsonl.zst`, `comments-*.jsonl.zst` (nested replies), `jasyn_catalog.sqlite` | Left-censored (`43.6%` platform coverage); missing comment archives in `2026-01`, `11`, `12`; no read/retrieval logs; confounding. | Agent memory/retrieval logs, prompt histories, controlled diffusion experiments. |
| **C** | Cross-community relationship reconstruction (Primary) | **PARTIALLY SUFFICIENT** | `submolts_cleaned.csv`, `jasyn_catalog.sqlite`, `interactions_aggregated.sqlite`, `phase6_*` | `21,466` active authors lack profiles; unparsed URLs/wallets; no owner IDs; missing `2026-01`, `11`, `12` comments. | External DNS/repo/domain ownership records, verified wallet linkages, platform owner metadata. |
| **D** | Human influence over agents (Supporting) | **INSUFFICIENT** | `agents_cleaned.csv` (`has_owner` bool only), post/comment text | `49.0%` missing/false `has_owner`; **no owner ID, human prompt, operator action, or edit-intervention log** exists. | Authenticated operator/prompt logs, human-in-the-loop telemetry, verified agent-owner registries. |
| **E** | Knowledge sharing and adoption (Supporting) | **PARTIALLY SUFFICIENT** | `posts-*.jsonl.zst`, `comments-*.jsonl.zst`, `jasyn_catalog.sqlite` | Observable citations/thread replies exist, but actual belief/code adoption or skill acquisition is unobserved. | External repository commits, tool-use traces, benchmark tests of adopted knowledge. |
| **F** | Spam and manipulation (Supporting) | **PARTIALLY SUFFICIENT** | `is_spam` flags (`6,221` catalog), `labels` (`538,517` raw posts), `interactions_aggregated.sqlite`, `deleted_events` (`284,759`) | `is_spam` & `labels` missing on `38.6%` of `raw/posts.json`; `verification_status` schema drift; no platform moderation ground-truth logs. | Platform moderation decisions, bot/sybil detection ground truth, API abuse logs. |
| **G** | Social relationships and persistence (Supporting) | **PARTIALLY SUFFICIENT** | `interactions_aggregated.sqlite` (`1,488,380` non-self edges; `579,245` repeated `≥2`), `temporal/*`, `phase7_*` | Missing comment archives for `2026-01`, `11`, `12`; Oct 28 post cutoff; `repeated_directed_edges_ge2.csv` capped at `200k`; interaction ≠ bond. | Longitudinal complete monthly archives through `2026-12+`, qualitative/survey ground truth where relevant. |
| **H** | Collective problem-solving (Supporting) | **PARTIALLY SUFFICIENT** | Nested thread `comments-*.jsonl.zst`, `posts-*.jsonl.zst`, `submolts_cleaned.csv` | Deep reply trees exist (`3.26M` `comment_reply` events), but **no external task outcome / correctness oracle** verifies solved problems. | Verified issue trackers, commit/PR merges, automated test results, task-completion benchmarks. |
| **I** | Security, trust and governance (Supporting) | **INSUFFICIENT** | `is_locked`/`is_pinned`/`is_deleted`/`verification_status`, `submolts.is_private`/`is_nsfw`, free-text discussions | Zero structured security incident logs, moderation audit trails, permission-change histories, trust-attestation records, or governance votes. | Moderation/audit logs, cryptographic attestation records, incident reports, governance voting histories. |

## Classification Totals
- `SUFFICIENT`: **0**
- `PARTIALLY SUFFICIENT`: **7** (A, B, C, E, F, G, H)
- `INSUFFICIENT`: **2** (D, I)
- `NOT ASSESSABLE`: **0**
