# Stage 4 Data Feasibility Report

All **14** Stage 2 limitations are explicitly embedded in `outputs/research_design/sampling_plan.json`, `variable_dictionary.csv`, and `hypothesis_register.csv`.

## Readiness by Investigation
| Investigation | Fully Testable | Qualified | Exploratory | Untestable | Stage 5 Prerequisite |
| --- | ---: | ---: | ---: | ---: | --- |
| **C + G** (Cross-Community & Persistence) | `3` (`H-CG-01..03`) | `1` (`H-CG-04`) | `1` (`EQ-CG-01`) | `0` | Authoritative SQLite loader + `NM-01`–`NM-04` runners |
| **A** (Inscriptions vs. Discursive Offers) | `2` (`H-A-01..02`) | `1` (`H-A-03`) | `1` (`EQ-A-01`) | **`1` (`H-A-04`)** | Canonical JSON parser + fresh 400-post blinded review sample |
| **B + E** (Non-Causal Recurrence) | `1` (`H-BE-02`) | `1` (`H-BE-01`) | `1` (`EQ-BE-01`) | **`1` (`H-BE-03`)** | Pattern extractor + `NM-04`/`NM-06`/`NM-07` runners |
| **F** (Shared Robustness Layer) | `0` | `2` (`H-F-01..02`) | `2` (`EQ-F-01..02`) | `0` | 60s burst detector + tri-state `is_spam` bounds |

## Non-Outcome-Bearing Schema Smoke Check
- `interactions_aggregated.sqlite.monthly_edges`: verified columns `['month', 'source_id', 'target_id', 'interaction_type', 'self_loop', 'weight', 'deleted_count', 'first_ts', 'last_ts']`.
- `jasyn_catalog.sqlite.posts`: verified columns `['post_id', 'author_id', 'author_name', 'submolt_id', 'submolt_name', 'created_at', 'month', 'in_history', 'in_raw', 'is_deleted', 'is_spam', 'comment_count', 'title_len', 'content_len']`.
- Zero empirical outcome statistics were inspected or used to alter hypotheses.
