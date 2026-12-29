# Stage 3 Data Feasibility Report

Built strictly on Stage 2 verified findings ([INVESTIGATION_SUITABILITY_MATRIX.md](../stage_2/INVESTIGATION_SUITABILITY_MATRIX.md)).

## Carried-Forward Stage 2 Constraints (14 / 14 Reflected in Stage 3 Decisions)
1. Missing comment archives for `2026-01`, `2026-11`, `2026-12` (`416,315` raw-only posts).
2. `posts-2026-10.jsonl.zst` terminates `2026-10-28T11:59:59Z`.
3. `raw/posts.json` has `17` schema variants.
4. `360,163` raw posts lack top-level `author_id` (recoverable via nested `author.id`).
5. `21,466` active authors (`23.1%`) lack cleaned profile records.
6. `jasyn_catalog.sqlite` (`2.23M` unique posts) vs. `platform_stats.json` (`5.11M`) denominator unreconciled.
7. `repeated_directed_edges_ge2.csv` capped at `200,000` rows (use `interactions_aggregated.sqlite`).
8. `evidence_table.csv` (`722` rows) is post-only.
9. No authenticated human operator or prompt history.
10. No comprehensive moderation audit trail.
11. No external transaction settlement or delivery oracle.
12. No general task-completion / correctness oracle.
13. No silent read/exposure logs.
14. No authoritative human-ownership mapping.

## Feasibility Alignment Across Prioritized Programme
- **Rank 1 (`C + G`)**: Strongest match to existing SQLite archives (`2026-02..10-28`, `11.88M` reconciled events).
- **Rank 2 (`A`, narrowed)**: Feasible for **inscription vs. discursive offer separation**, **not** settled commerce.
- **Rank 3 (`B + E`, non-causal)**: Feasible for **observational temporal recurrence vs. null models**, **not** causal contagion.
- **Deferred (`D`, `H`, `I`)**: Directly blocked by constraints #9, #10, #12, #14.
