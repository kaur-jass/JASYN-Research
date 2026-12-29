# October 28, 2026 Cutoff Boundary Audit

**Resolution Status:** **`FULLY_RESOLVED`** (`coverage = 1.000000`, **`event_diff = 0`** vs. `interactions_aggregated.sqlite`).
**Machine-readable source:** [october_28_cutoff_audit.json](../../outputs/stage_6_closure/boundary_audit/october_28_cutoff_audit.json).

## 1. Aggregation Semantics & Exact Event-Level Reconstruction

All **9** archived comment files (`comments-2026-02.jsonl.zst`–`comments-2026-10.jsonl.zst`, `1,144,662` threads) were streamed read-only in `319.83s` to recover exact `created_at` timestamps for every `post_comment` and recursive `comment_reply` event.

| Reconciliation Metric | SQLite Baseline | Reconstructed Raw Events | Diff |
| --- | ---: | ---: | ---: |
| Total October 2026 events (`all`) | **`1,144,617`** | **`1,144,617`** | **`0`** |
| Non-self October 2026 events | `1,105,761` | `1,086,975` (in) + `18,786` (after) = **`1,105,761`** | **`0`** |
| Self-loop October 2026 events | `38,856` | `37,808` (in) + `1,048` (after) = **`38,856`** | **`0`** |
| November tail events seen in scanned archives | `13,833` | **`13,833`** | **`0`** |

*(Every `comments-2026-02..10` archive contributed October events on older evergreen posts — e.g., `35,264` in-window events from `comments-2026-09.jsonl.zst` alone — confirming full 9-archive reconstruction was essential.)*

## 2. Exact Contamination Breakdown (`cutoff = 2026-10-28T11:59:59Z`)

- **Strict in-window (`<= 2026-10-28T11:59:59Z`):** `1,086,975` non-self + `37,808` self-loop = **`1,124,783` events (`98.27%`)**.
- **After cutoff (`2026-10-28T12:00:00Z`–`2026-10-31T23:59:59Z`):** `18,786` non-self + `1,048` self-loop = **`19,834` events (`1.73%`)**.
  - Already excluded in Stage 6 (`2,908` post-cutoff-only rows): **`4,418` events**.
  - Inside `5,226` boundary-spanning rows (`246,875` total events): **`15,416` post-cutoff events (`1.35%` of Oct total)**.

## 3. Impact on Stage 6 October & `H-CG-01` / `H-CG-04` Results

| Metric | Stage 6 (`excl_post_only`) | Exact Reconstructed Strict Cutoff | Full Unfiltered Oct | Conservative Drop All Spanning |
| --- | ---: | ---: | ---: | ---: |
| October active non-self nodes | **`6,701`** | **`6,701` (`Δ = 0`)** | `6,897` | — |
| October non-self directed dyads | **`162,312`** | **`162,312` (`Δ = 0`)** | `164,666` | — |
| October `edges_per_account` | **`24.2221`** | **`24.2221` (`Δ = 0`)** | `23.8750` | — |
| October `lcc_weak_share` | **`0.995523`** | **`0.995523` (`Δ = 0`)** | `0.995215` | — |
| October `lcc_strong_share` | **`0.557976`** | **`0.557976` (`Δ = 0`)** | `0.552849` | — |
| `Sep → Oct` retention (`w >= 1`) | **`26.2831%`** | **`26.2831%` (`Δ = 0.000 pp`)** | `26.3648%` | `25.3630%` |
| `Sep → Oct` retention (`w >= 2`) | `30.5210%` | **`30.4558%` (`-0.065 pp`)** | — | — |
| `Sep → Oct` retention (`w >= 5`) | `37.5796%` | **`37.4319%` (`-0.148 pp`)** | — | — |
| **Pooled `H-CG-04` (`8` trans., `w >= 1`)** | **`13.4255%`** | **`13.4255%` (`Δ = 0.0000 pp`)** | — | — |

## 4. Conclusion

Because every boundary-spanning row had `first_ts <= 2026-10-28T11:59:59Z`, **all unweighted Stage 6 October dyadic, node, `edges/account`, `LCC`, and `H-CG-04` (`w >= 1`) figures are exact and unaffected by the `15,416` post-cutoff events.** Weighted threshold metrics (`w >= 2`, `w >= 5`) shifted by only `-0.065 pp` and `-0.148 pp`.
