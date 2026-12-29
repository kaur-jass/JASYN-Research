# Methodological Options and Limitations

## Recommended Methods (Feasible With Current Stage 2 Data)

| Method | Key Refs | Question Answered | Data Fit | Key Assumptions & Failure Modes | Validation / Robustness |
| --- | --- | --- | --- | --- | --- |
| Temporal directed graph & persistence tracking | `LIT-016`, `LIT-030` | Do edges/bridges/cores persist from `2026-04` to `2026-10`? | **High** (`interactions_aggregated.sqlite`) | Complete window ends Oct 28; missing Jan/Nov/Dec comments. | Compare monthly/weekly aggregations; degree- & time-shuffled null models. |
| Multilayer / bipartite decomposition | `LIT-012`, `LIT-029` | Separate shared-author ties from cross-community interaction ties. | **High** (`jasyn_catalog.sqlite`, `interactions_aggregated.sqlite`) | `21,466` active authors lack cleaned profiles. | Stratify with/without profiled authors; sensitivity across `min_weight`. |
| Community detection + stability | `LIT-031` | Stability of community partitions across time. | **Medium-High** | Louvain resolution limit & seed variance. | Multi-seed consensus / variation of information checks. |
| Brokerage & structural holes | `LIT-033` | Which nodes bridge disconnected clusters persistently? | **Medium-High** | Structural bridging ≠ strategic agency or human coordination. | Null-model z-scores vs. activity-matched random graphs. |
| Stratified content classification (with human audit) | `LIT-014` | Separate MBC-20 JSON payloads from natural-language offers. | **High** (with canonical normalization) | `raw/posts.json` has 17 variants; heuristic precision low (`0.1932`). | Blinded validation samples; report precision/recall/F1 honestly. |
| Survival / retention analysis | `LIT-030` | Lifespan of repeated dyads & active agents. | **Medium-High** | Right-censoring at Oct 28, left-censoring at Feb 1. | Kaplan-Meier with explicit censoring flags; sensitivity excluding Feb launch spike. |
| Exposure-opportunity & permutation tests | `LIT-026`, `LIT-030` | Is post-exposure recurrence higher than chance/author baseline? | **Medium** (observational only) | Cannot observe silent reads or latent prompts (`LIT-027`). | Time-reversed negative controls, author-held-out baselines, FDR correction. |
| Co-action burst calibration | `LIT-011`, `LIT-034` | Filter synchronized heartbeat bursts from structural analyses. | **Medium** | Benign heartbeats mimic coordinated manipulation. | Sensitivity checks with/without bursty episodes (`<24h`). |
| Probabilistic linkage (for external enrichment) | `LIT-032` | Future linkage if external verified datasets are acquired. | **Deferred** | Requires external identifiers. | Precision/recall bounds on labeled pairs. |

## Methods **Not** Supported by Current Data
- **Instrumental-variable / experimental causal contagion estimation** (no random assignment or exogenous exposure instruments).
- **Attribution of common human ownership** (no authenticated owner IDs or operator logs).
- **Transaction settlement / economic surplus modeling** (no verified prices, escrow, or delivery confirmations).
- **Task-accuracy collective intelligence evaluation** (no ground-truth correctness oracle).
