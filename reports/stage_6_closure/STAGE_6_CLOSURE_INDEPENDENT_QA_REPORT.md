# Stage 6 Closure — QA Verification Report

> **Transparency Notice (§15):** This QA report was produced from **automated execution and reproduction checks performed by Antigravity itself**, **NOT** by an independent external human auditor. Criterion **C30** is therefore marked **`PARTIAL`** rather than claiming external independence.

## 1. Automated QA Suite Results

| Check | Result | Command / Scope |
| --- | --- | --- |
| Full test suite (`pytest --cov=jasyn`) | **`98 passed in 8.76s`** | Includes `7` new Stage 6 Closure regression/equivalence tests |
| Statement + branch coverage | **`67%`** overall (`5,781` stmts, `1,788` branches) | Core/storage/stats/nulls/parser/sampler: `83%–100%`; live multi-min pipelines lower (`12%–29%`) |
| `mypy --strict src/jasyn/research` | **`0 errors` (`8` source files)** | Strict type-checking clean |
| `ruff check src/jasyn/research tests/test_stage6_closure.py` | `80` style-only items (`1` auto-fixable) | Logged as `ISS-605`; zero runtime/correctness defects |
| C11 vs. Python `NM-01` equivalence | **PASS** | Exact degree preservation, uniqueness, no self-loops, deterministic seeding |
| `data/` immutability | **`179` files, `6,769,979,503` bytes — UNCHANGED** | Verified pre- and post-closure |
| Restricted files accessed/hashed | **`0`** | Protection layer enforced |
| Locked `v1.0.md` + 3 Stage 4 drafts SHA-256 | **4 / 4 BYTE-IDENTICAL** | Verified live via `Get-FileHash` |
| Output SHA-256 manifest | **`10` files hashed** | [OUTPUT_SHA256_MANIFEST.json](../../outputs/stage_6_closure/OUTPUT_SHA256_MANIFEST.json) |
| Provenance log | Present & validated | [stage6_closure_provenance.jsonl](../../outputs/stage_6_closure/provenance/stage6_closure_provenance.jsonl) |

## 2. Independent Algorithmic Reproduction Spot-Checks

1. **`H-CG-01` p-values & Holm:** Independently recomputed `3 / 10,001 = 0.00029997`, `× 2 = 0.00059994`, `× 3 = 0.00179982` (`EXACT`).
2. **October 28 raw reconstruction:** `1,144,617` reconstructed events vs. `1,144,617` SQLite baseline (`event_diff = 0`) and `13,833` Nov tail events (`diff = 0`).
3. **Null-model convergence:** `NM-01` `R-hat = 0.9991`, `ESS = 582.8`; `NM-03` `R-hat = 1.0005`, `ESS = 965.0`; `NM-02` `500` independent draws complete.
4. **Programme A blinding:** `400` unique `sample_id`s, `400` unique `source_post_id`s, `0` forbidden columns, `0` pre-filled reviewer rows, byte-identical R1/R2 blank copies.
5. **Parser `v1.0.0` preservation:** Verified via `test_parser_v1_preserved_unchanged`.
