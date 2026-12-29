# Interaction Data Loading Specification

Implemented in `src/jasyn/ingestion/interactions_loader.py` (`InteractionsLoader`).

- **Authoritative source**: `data/processed/interactions/interactions_aggregated.sqlite` (replaces capped `repeated_directed_edges_ge2.csv`).
- **Read-only enforcement**: All queries route through `jasyn.storage.sqlite.open_sqlite_readonly` (`mode=ro&immutable=1` + `PRAGMA query_only = ON`).
- **Supported tables & typed iterators**: `global_edges` (`GlobalEdge`), `monthly_edges` (`MonthlyEdge`), `weekly_edges` (`WeeklyEdge`), `node_degrees` (`NodeDegree`).
- **Controls**: Explicit `include_self_loops` toggle (never silently dropped), `min_weight`, `interaction_type`, `month_start`/`month_end`, `week_start`/`week_end`, deterministic `ORDER BY` primary keys, and `limit`.
- **Independent reconciliation (`reconcile()`)**: Verifies `global == monthly == weekly` event sums, `sum(out_weight) == sum(in_weight)`, `sum(out_weight) + sum(self_loop_weight) == global_events`, and `0` weight-sum mismatches.
