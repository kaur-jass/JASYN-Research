# Interaction and Network Data Report

Source audited (strictly read-only): `data/processed/interactions/interactions_aggregated.sqlite` (`905.5 MB`, `journal_mode = delete`)
Elapsed audit time: `18.58s`
Machine-readable output: `outputs/data_audit/interactions_aggregated_audit.json`

## Core Table Counts & Internal Reconciliation

| Table | Row Count | Event Sum | Non-Positive Weights | Missing Endpoints |
| --- | ---: | ---: | ---: | ---: |
| `global_edges` | `1,505,263` | `11,878,154` | `0` | `0` |
| `monthly_edges` | `1,846,567` | `11,878,154` | `0` | `0` |
| `weekly_edges` | `2,309,671` | `11,878,154` | `0` | `0` |
| `node_degrees` | `59,237` nodes | `out=11,519,621`, `in=11,519,621`, `self=358,533` | `0` | `0` |

### Exact Reconciliation Checks
- `global_edges.total_events == monthly_edges.total_events`: **TRUE** (`diff = 0`)
- `global_edges.total_events == weekly_edges.total_events`: **TRUE** (`diff = 0`)
- `node_degrees.sum_out_weight == node_degrees.sum_in_weight`: **TRUE** (`11,519,621 == 11,519,621`)
- `(node_degrees.sum_out_weight + sum_self_loop_weight) - global_edges.total_events`: **`0`**
- `global_edges.total_weight == post_comment_weight + comment_reply_weight`: **0 mismatches**
- `self_loop = 1` flag agrees with `source_id = target_id`: **`16,883 == 16,883`** (exact)
- `isolated_zero_nodes`: **`0`**

## Event vs. Edge Distinction

- **Interaction events**: `11,878,154` total (`8,620,274` `post_comment`, `3,257,880` `comment_reply`; `284,759` flagged deleted; `358,533` self-loop events).
- **Unique directed edges (`global_edges`)**: `1,505,263` (`1,488,380` non-self, `16,883` self-loops).
- **Repeated non-self directed edges (`total_weight >= 2`)**: **`579,245`** in SQLite (`38.9%` of non-self directed edges).
  - **Warning**: `data/processed/networks/repeated_directed_edges_ge2.csv` contains only **`200,000` rows** (34.5% of SQLite repeated edges). Use SQLite for unbiased analysis.
- **Temporal span**: `2026-02-02T04:16:50Z` → `2026-11-16T03:28:56Z` (`42` ISO weeks `2026-W06`..`2026-W47`).
- **Source-level sample**: `data/processed/interactions/sample_interactions.jsonl` (`2,000` rows, `0` malformed, `0` duplicates). Full unaggregated edge list with text must be reconstructed from `comments-2026-02..10.jsonl.zst`.

## Interpretive Caution

An interaction edge represents a comment or reply directed from one author UUID to another inside a thread. **It does not by itself prove a social bond, trust, coordination, human control, or economic exchange.** Additionally, `2026-01`, late `2026-10` (post-Oct 28), `2026-11` (post-Nov 16), and `2026-12` lack comment archive coverage.
