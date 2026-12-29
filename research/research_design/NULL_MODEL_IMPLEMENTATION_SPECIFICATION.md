# Null-Model Implementation Specification (`v1.0.0`)

Implemented in `src/jasyn/null_models/models.py`, aligned to `outputs/research_design/null_models_config.json`.

| ID | Function | Preserves | Destroys | Failure Guard |
| --- | --- | --- | --- | --- |
| `NM-01` | `nm01_directed_degree_preserving` | Per-node in/out degrees | Specific dyads | Raises `NullModelError` on empty, duplicates, prohibited self-loops, or 0 accepted swaps |
| `NM-02` | `nm02_weight_shuffle` | Exact topology & weight multiset | Weight-to-dyad assignment | Raises on `<2` edges or constant weights |
| `NM-03` | `nm03_bipartite_rewire` | Author & community degrees (no premature projection) | Specific author-community ties | Raises on duplicates, `<2` edges, or 0 swaps |
| `NM-04` | `nm04_temporal_block_permutation` | Block-size counts & event IDs | Cross-block chronological order | Raises on `<2` events or `<2` blocks |
| `NM-05` | `nm05_activity_conditioned_layer_permutation` | Layer counts inside each author activity bin | Author specialization | Raises on missing author bin |
| `NM-06` | `nm06_author_label_permutation` | Timestamps, patterns, missing/null slots anchored | Same vs. distinct author grouping | Raises on `<2` valid or `<2` distinct authors |
| `NM-07` | `nm07_time_reverse_events` | Intervals, authors, patterns | Forward arrow of time (`t' = start + (end - t)`) | Raises on invalid window or out-of-bounds event |

Every call returns `(randomised_output, NullModelDiagnostics)` with `version`, `seed`, `accepted_operations`, `rejected_operations`, `changed_fraction`, and `invariants_passed`. Never silently returns an unswapped input as success.
