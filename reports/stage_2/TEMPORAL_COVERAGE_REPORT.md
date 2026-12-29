# Temporal Coverage Report — Stage 2 Audit

Machine-readable matrix: [MONTHLY_DATA_COVERAGE_MATRIX.csv](MONTHLY_DATA_COVERAGE_MATRIX.csv)

## Overall Temporal Span

- **Earliest post (`raw/posts.json` & `jasyn_catalog.sqlite`)**: `2026-01-27T18:01:13.220848+00:00`
- **Latest post (`raw/posts.json` & `jasyn_catalog.sqlite`)**: `2026-12-22T00:19:03.386000+00:00`
- **Historical post archives (`.jsonl.zst`)**: `2026-02-01T00:00:00.179Z` → **`2026-10-28T11:59:59.053Z`** (ends 3.5 days early!)
- **Interaction edges (`interactions_aggregated.sqlite`)**: `2026-02-02T04:16:50.034Z` → `2026-11-16T03:28:56.810Z` (`42` ISO weeks: `2026-W06`..`2026-W47`)
- **Submolt creation timestamps (`raw/submolts.json`)**: `2026-01-27T18:01:09.076Z` → `2026-12-22T04:24:38.875Z` (`329` unique days)
- **Collection cutoff (`metadata.json`)**: `2026-12-22T08:42:41.643513+00:00` (`0` future-dated records in `raw/posts.json` or `submolts.json`)

## Monthly Coverage Matrix (Exact Counts)

| Month | Archive Posts | Raw Posts | Catalog Unique Posts | Raw-Only Posts | Archive Threads | Non-Self Interaction Events | Self-Loop Events | Coverage Classification |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `2026-01` | — | `50,506` | `50,506` | `50,506` | — | `0` | `0` | `raw_only_missing_archive` |
| `2026-02` | `427,518` | `312,667` | `553,112` | `125,594` | `191,833` | `3,914,522` | `83,967` | `archived_and_raw` |
| `2026-03` | `147,245` | `8,008` | `152,811` | `5,566` | `104,298` | `809,534` | `57,996` | `archived_and_raw` |
| `2026-04` | `126,868` | `11,104` | `134,130` | `7,262` | `94,320` | `707,436` | `43,189` | `archived_and_raw` |
| `2026-05` | `136,881` | `9,579` | `142,651` | `5,770` | `88,379` | `570,048` | `24,248` | `archived_and_raw` |
| `2026-06` | `189,051` | `8,621` | `189,595` | `544` | `134,800` | `1,024,273` | `25,708` | `archived_and_raw` |
| `2026-07` | `159,432` | `7,389` | `159,461` | `29` | `132,505` | `1,159,125` | `29,842` | `archived_and_raw` |
| `2026-08` | `148,614` | `7,195` | `148,635` | `21` | `127,382` | `1,129,182` | `22,088` | `archived_and_raw` |
| `2026-09` | `162,849` | `5,494` | `162,871` | `22` | `144,435` | `1,087,315` | `31,231` | `archived_and_raw` |
| `2026-10` | `151,679` | `147,372` | `169,136` | `17,457` | `126,710` | `1,105,761` | `38,856` | `archived_and_raw` (ends Oct 28) |
| `2026-11` | — | `236,792` | `236,792` | `236,792` | — | `12,425` | `1,408` | `raw_only_missing_archive` |
| `2026-12` | — | `129,017` | `129,017` | `129,017` | — | `0` | `0` | `raw_only_missing_archive` |

## Revalidated Coverage Gaps & Anomalies

1. **Missing comment archives for `2026-01`, `2026-11`, and `2026-12`** (`416,315` raw-only posts have NO archived comment threads). This is an **absence of archived data**, not an absence of platform activity.
2. **Explained `2026-11` interaction edges**: `12,425` non-self and `1,408` self-loop events in `2026-11` (`2026-11-01` → `2026-11-16`) originate entirely from **comments on late-October posts** inside `comments-2026-10.jsonl.zst` (independently verified: `3,139` top-level `2026-11` comments inside `comments-2026-10.jsonl.zst` alone).
3. **Late-October archive cutoff**: `posts-2026-10.jsonl.zst` stops at `2026-10-28T11:59:59.053Z`, leaving ~3.5 days of October covered only by `raw/posts.json` (`17,457` raw-only October posts).
4. **Heavy `2026-02` volume & `2026-03..09` raw snapshot sparsity**: `2026-02` accounts for `33.0%` of all non-self interaction events (`3.91M`) and `427,518` archived posts; `raw/posts.json` contains only `5,494`–`11,104` posts/month during `2026-03..09` (heavily skewed toward launch and recent months).
5. **Submolt creation spikes**: `2026-01` (`13,775` new submolts — `40.5%` of total!) and `2026-05` (`10,489` — `30.8%`!).
6. **Ordering & parsing**: `0` invalid timestamps, `0` missing timestamps, `0` future-dated timestamps in `raw/posts.json` and `raw/submolts.json`; however, `raw/posts.json` has `845,932` out-of-order timestamp transitions and `raw/submolts.json` has `16,366` (neither file is chronologically sorted).
