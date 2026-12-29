# Interaction Reconciliation Report (Stage 5)

Executed strictly read-only via `jasyn.ingestion.interactions_loader.InteractionsLoader.reconcile()` on `data/processed/interactions/interactions_aggregated.sqlite` (`22.88s`).
Machine-readable artifact: [INTERACTIONS_RECONCILIATION.json](../../outputs/canonical_data/INTERACTIONS_RECONCILIATION.json).

| Check | Value | Status |
| --- | ---: | --- |
| `global_edge_rows` | `1,505,263` (`16,883` self-loops, `579,245` repeated non-self `≥2`) | Verified |
| `global_events` | `11,878,154` | Exact |
| `monthly_events` (`1,846,567` rows) | `11,878,154` (`358,533` self-loop) | **MATCH (`diff = 0`)** |
| `weekly_events` (`2,309,671` rows) | `11,878,154` (`358,533` self-loop) | **MATCH (`diff = 0`)** |
| `node_degrees` (`59,237` nodes) | `out = 11,519,621`, `in = 11,519,621`, `self = 358,533` | **MATCH (`out+self = global_events`)** |
| `global_weight_sum_mismatches` | `0` | **PASS** |
| **`all_invariants_passed`** | **`True`** | **PASS** |

Confirms exact agreement with Stage 2 baseline figures without modifying the source SQLite database.
