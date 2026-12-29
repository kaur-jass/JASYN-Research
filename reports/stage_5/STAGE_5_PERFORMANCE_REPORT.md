# Stage 5 Performance & Resource Report

Measured inside `C:\Desktop\Jasyn2\.venv\` (`Python 3.10.0`, Windows, single-process streaming — zero full-corpus RAM loading):

| Workload | Records / Scope | Elapsed (s) | Throughput | Notes |
| --- | --- | ---: | ---: | --- |
| Canonical ingestion slice (`50k` `.zst` + `50k` `raw/posts.json`) | `100,000` seen / `99,622` emitted | `13.09s` | **`7,628 rec/s`** | Bounded memory streaming; includes JSON decode + SHA-256 variant fingerprint + dedup map |
| `InteractionsLoader.reconcile()` (full live SQLite) | `11,878,154` events / `5.72M` table rows | `22.88s` | — | Read-only SQLite engine aggregation |
| MBC-20 parser technical slice | `99,622` canonicalized posts | `12.34s` | **`8,073 rec/s`** | Regex + incremental `raw_decode` |
| Full Stage 5 validation runner (incl. `135k` sampler scan across 9 `.zst` archives) | `235k+` records + live SQLite + 7 synthetic nulls | `66.7s` | — | End-to-end single-process |

## Projected Full-Corpus Runtime (Order-of-Magnitude Planning Estimates Only)
- Full `2,228,717` unique posts canonicalization + parsing: ~**8–12 minutes** single-process streaming.
- `1,000`-iteration `NM-01` rewiring on `1.49M` edges should be run **per-month** (`85k–623k` rows) rather than globally if needed quickly, or batched with durable checkpoints.
