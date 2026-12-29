# Research Gap Assessment

Machine-readable matrix: [research_gap_matrix.csv](../../outputs/literature_review/research_gap_matrix.csv)

## Key Unresolved Gaps (Claim-Level, Constrained by Stage 2 Data)

1. **Longitudinal Post-March 2026 Evolution (Programmes C + G — Highest Confidence)**:
   - *Closest prior work*: `LIT-016` (*Frontiers in AI*, ends **Mar 21, 2026**), `LIT-012` (early snapshot), `LIT-013` (40 days).
   - *Gap*: Did fragmentation, low reciprocity (`1–4%`), extreme cross-submolt overlap (`33.8%`), and core-node fragility **persist, intensify, or stabilize** between **April and October 2026** (`7` additional months)?
   - *Can our data address it?* **Yes** (`2026-02`..`2026-10-28` complete archives; `11,878,154` reconciled interaction events).
   - *Novelty type*: Longitudinal replication & extension + multilayer bridge decomposition.

2. **Two-Layer Economic Activity vs. Discursive Offers Over Time (Programme A — Narrowed)**:
   - *Closest prior work*: `LIT-014` (Ayan 2026 — >62% MBC-20 JSON vs ~37% discourse).
   - *Gap*: Quantify over 9 months how much apparent "economic" activity is **automated inscription JSON** vs. **discursive offers/requests**, whether agents bridge the two layers, and whether heuristic detectors suffer severe false positives against inscription traffic.
   - *Can our data address it?* **Partially** (cannot verify off-platform settlements or completed services).
   - *Novelty type*: New longitudinal measurement separating discourse from inscription payloads.

3. **Shared-Author vs. Cross-Author Temporal Diffusion (Programme B + E — Non-Causal Only)**:
   - *Closest prior work*: `LIT-012` (shared-author homogenization artifact), `LIT-006` (1-month norm uptake), `LIT-010` (warning replies), `LIT-026`/`LIT-027` (confounding theory).
   - *Gap*: Explicitly decompose observed phrase/norm/warning recurrence into **(a) same-author repetition**, **(b) co-timed external/burst events**, and **(c) cross-author post-exposure recurrence** tested against author- and time-randomized null models.
   - *Can our data address it?* **Partially** (strictly non-causal observational evidence; zero read logs).
   - *Novelty type*: Methodological & empirical test with negative controls.

4. **Null-Model Calibration of Burstiness & Manipulation Filters (Supporting F)**:
   - *Closest prior work*: `LIT-011` (*MoltGraph*), `LIT-034` (Pacheco et al. 2021).
   - *Gap*: Measure sensitivity of Programmes A–C conclusions to removing `<24h` synchronized burst episodes and known `is_spam` / inscription-only traffic.

## Gaps **Unaddressable** With Current Local Corpus
- Verified commercial transactions & settlement economics (needs ledger/escrow/API data).
- Human steering / prompt attribution (needs operator logs; `LIT-001` used disruption natural experiments unavailable here).
- Collective problem-solving correctness (needs external task oracle).
- Security incident / governance enforcement effectiveness (needs moderation & audit logs).
