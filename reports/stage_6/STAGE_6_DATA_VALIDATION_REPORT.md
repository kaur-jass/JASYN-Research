# Stage 6 Data Validation Report (`C + G`)

Machine-readable source: [data_validation_summary.json](../../outputs/stage_6/diagnostics/data_validation_summary.json).
Primary window: **`2026-02-01T00:00:00Z` → `2026-10-28T11:59:59Z`**.
Prohibited `repeated_directed_edges_ge2.csv`: **NOT USED**. Restricted files accessed: **`0`**.

## 1. Source Reconciliation

| Source / Check | Count / Value | Status |
| --- | ---: | --- |
| `jasyn_catalog.sqlite.posts` total rows | `2,228,717` | Verified |
| Posts in primary window | `1,795,095` | `2026-02-01T00:00:00` → `2026-10-28T11:59:59` |
| Eligible mapped posts (non-null author & submolt) | `1,795,079` | `15` missing `author_id`, `1` missing `submolt_id`, `0` missing timestamps |
| Posts outside primary window | `433,622` | Excluded (raw-only Jan/Nov/Dec + Oct 29–31) |
| Stage 5 baseline `interactions_aggregated.sqlite` global rows | `1,505,263` | `11,878,154` events (`358,533` self-loop) |
| Primary non-self dyads / events | `1,484,620` / `11,502,876` | Exact sum verified |
| Primary self-loop events | `357,027` | Tracked separately (`3.01%` of primary events) |
| Excluded outside-month `monthly_edges` rows / events | `4,721` / `13,833` | Excluded from primary window |
| Excluded post-cutoff-only `monthly_edges` rows / events | `2,908` / `4,418` | `first_ts > 2026-10-28T11:59:59` |
| **Event-sum conservation check** | **`11,859,903 + 13,833 + 4,418 = 11,878,154`** | **EXACT (`diff = 0`)** |
| Boundary-spanning rows (`first_ts <= Oct 28`, `last_ts > Oct 28`) | `5,226` | Retained in Oct snapshot (max `last_ts`: `2026-10-31T23:59:43`) |
| `weekly_edges` complete ISO weeks used (`W06`–`W43`) | `2,232,957` / `2,309,671` | Partial boundary weeks (`W05`, `W44`) excluded |

## 2. Accounts, Communities & Missingness

- Posting authors mapped (`Layer 1`): **`72,761`** across **`6,215`** active submolts (`128,122` bipartite edges; `21,240` multi-submolt authors `>= 2`, max `654`).
- Non-self interacting accounts (`Layer 2`): **`58,856`** (`6,825` lack a post-based primary community map).
- Union active accounts: **`79,586`**, of which **`21,458` (`26.96%`)** lack a cleaned record in `agents_cleaned.csv` (`58,128` profiled).
- **Note on `author_id` recovery:** Only `15` catalog posts in the primary window lack `author_id`, confirming `jasyn_catalog.sqlite` already resolved the legacy nested `author.id` gap.
