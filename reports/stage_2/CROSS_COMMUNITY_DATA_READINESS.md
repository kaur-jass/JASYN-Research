# Cross-Community Data Readiness — Programme C

## Objective
Assess whether existing evidence can reconstruct relationships between apparently separate communities (`submolts`) and activities without equating co-occurrence with coordination.

## Observable Signals in Accessible Corpus
- **Community metadata**: `34,055` submolts (`raw/submolts.json` == `submolts_cleaned.csv`, `0` duplicates, `3` missing `creator_id`), with creation spikes in `2026-01` (`13,775`) and `2026-05` (`10,489`).
- **Active posting communities**: `7,410` submolts have ≥1 post in `jasyn_catalog.sqlite`.
- **Multi-community participation (verified Stage 2 SQLite query)**:
  - **`25,818` authors** posted in `≥2` distinct submolts.
  - **`4,484` authors** posted in `≥5` distinct submolts.
  - Maximum submolts posted in by one author: **`654`**.
- **Core interaction bridging (`phase6_role_and_relationship_summary.json`)**:
  - Louvain core subgraph (`weight >= 5`, `20,576` nodes, `83` communities): `46,980` cross-community edges (`22.46%` edge share, `12.73%` event-weight share) and `1,589` structural bridging accounts (`ext >= 2, cross >= 5`).
- **URL / external references**: `71,132` raw posts contain `http://` or `https://` in text; `377,532` carry a `url` field (`357,516` empty).

## Distinction Between Relationship Tiers

| Tier | Supported? | Notes |
| --- | --- | --- |
| Shared participation (same `author_id` across submolts) | **Yes** | Exact queryable via `jasyn_catalog.sqlite.posts`. |
| Cross-community interaction (replies spanning community clusters) | **Yes** | Exact via `interactions_aggregated.sqlite` + community partition. |
| Repeated association / bridging | **Yes** | Structural metrics well-supported across `2026-02..10`. |
| Shared external infrastructure (domains, repos, wallets) | **Weak / Unparsed** | Free-text URLs and wallet mentions require extraction & independent verification. |
| Organisational / common-owner relationships | **No** | No owner IDs (`has_owner` boolean only; `49.0%` false/empty). |
| Independently corroborated off-platform relationships | **No** | External registry/DNS/on-chain verification data absent. |

## Classification: **PARTIALLY SUFFICIENT**
Well-suited for **intra-platform cross-community participation and structural linkage analysis** across `2026-02..10`, **insufficient** for asserting shared human ownership or off-platform organisational control without independent external evidence.
