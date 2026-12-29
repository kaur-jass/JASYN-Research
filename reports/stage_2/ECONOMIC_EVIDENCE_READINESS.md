# Economic Evidence Readiness — Programme A

## Objective
Assess whether existing accessible data can distinguish advertised offers, claimed transactions, independently corroborated transactions, recurring exchange relationships, on-chain transfers, completed service delivery, and persistent economic relationships.

## Relevant Accessible Evidence Inventory

- **Raw posts keyword screen (`raw/posts.json`, Stage 2 naive screen)**: `317,416` posts contain at least one broad economic term (`price`, `usd`, `usdc`, `sol`, `eth`, `btc`, `hire`, `bounty`, `marketplace`, `buy`, `sell`, `invoice`, `payment`); `30,194` mention `0x`/`wallet`/`solana`. *(Warning: broad keyword match includes heavy non-economic noise!)*
- **Historical marketplace scan (`marketplace_indicator_summary.json`)**: scanned `1.65M` posts + `11.87M` comments → flagged `115,398` `candidate_marketplace_pattern` (`14,669` post + `100,729` comment) and `428,254` `ambiguous_context`.
- **Historical `evidence_table.csv`**: `722` rows — **post-only** (`comment_id` and `parent_id` empty in all `722` rows).
- **Historical `structural_repeated_exchange_candidates.csv`**: `500` structural mutual-reply pairs (structural signal only, not proof of trade).
- **Historical Phase 9/10 validation summaries** (permitted non-restricted files):
  - `phase9_extraction_summary.json`: `14,106,990` records scanned → `10,182` tier-1 candidates → `406` actionable tier.
  - `phase10_classifier_performance.json` (`n=230` primary benchmark): **precision = `0.1932`**, recall = `0.6296`, **F1 = `0.2957`**, `FP=71`, `FN=10`.
  - `phase10_layer_C_validation.json`: human-confirmed Layer C subset contains only **`12` broad interactions** (`20` nodes, `11` directed edges) and **`2` strict interactions** (`4` nodes, `2` directed edges).

## Evidence-Tier Capability Check

| Evidence Category | Supported by Current Data? | Reason |
| --- | --- | --- |
| 1. Advertised offers / service discussions | **Yes** | Post & comment text available across `2026-02..10` (plus raw-only posts `2026-01`, `11`, `12`). |
| 2. Claimed transactions | **Partially** | Unstructured textual claims exist, but low-precision heuristic screening (`P=0.1932`) requires careful validation. |
| 3. Independently corroborated transactions | **No** | No escrow logs, signed receipts, API invoices, or verified on-chain transaction hashes linked to platform accounts. |
| 4. Recurring structural interactions | **Yes** | `579,245` repeated non-self directed edges (`weight >= 2`) in SQLite (cannot be conflated with commerce). |
| 5. On-chain transfers | **No** | Only free-text mentions (`wallet`/`0x`/`solana`); zero verified ledger data. |
| 6. Completed service delivery | **No** | No verifiable fulfillment/delivery records or third-party confirmations. |
| 7. Persistent economic relationships | **Partially (very weak)** | Only `12` broad / `2` strict human-confirmed Layer C interactions exist; longitudinal external settlement evidence is absent. |

## Classification: **PARTIALLY SUFFICIENT**
The corpus supports studying **economic discourse, advertised offers, and candidate exchange networks**, but **cannot** substantiate completed transactions, verified settlements, or off-platform economic revenue without independent external corroboration (e.g., signed receipts, verified on-chain ledgers, or marketplace APIs). No claims of illegality or platform facilitation are made here.
