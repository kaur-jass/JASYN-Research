# Stage 6 Closure and QA Remediation — Completion Report

**Date:** `2026-12-29`
**Project root:** `C:\Desktop\Jasyn2\`
**Work package:** Stage 6 Closure and QA Remediation (original Stage 6 reports and `outputs/stage_6/` preserved untouched).
**Programme A Go / No-Go Decision:** **`NO-GO (BLOCKED)`** — `0 / 400` human annotations completed and direct `mbc20.xyz/skill.md` check blocked offline.

---

## A. Executive Summary

All computationally tractable Stage 6 methodological issues were **resolved and verified** without modifying `data/`, Stage 4 drafts, locked preregistration `v1.0.md`, or `mbc20_parser.py` `v1.0.0`:
- **`H-CG-01` p-value discrepancy:** Fully reconciled (`0.00030` single-metric vs. `0.00060` Bonferroni-2 combined → `0.00180` Holm; zero math error).
- **`ISS-601` Null models:** **100% of preregistered targets met** via zero-dependency C11 kernels (`gcc -O3 -shared`, reference-verified): **`NM-01 = 1,000`** (`R-hat = 0.9991`, `ESS = 582.8`), **`NM-02 = 500`**, **`NM-03 = 1,000`** (`R-hat = 1.0005`, `ESS = 965.0`).
- **October 28 cutoff contamination:** **`FULLY_RESOLVED`** (`cov = 1.000000`, `event_diff = 0` across all `9` comment archives, `1,144,662` threads). Unweighted Oct & `H-CG-04` (`w>=1`) are **identical** (`Δ = 0.0000 pp`).
- **`ISS-602` Cox PH:** Qualified & robust across all `8` specs (`HR = 0.8645–0.9212`); excluding top-1% activity resolves active-month PH (`log1p_act` `p = 0.488`).
- **`m/general` hub dominance & missing profiles:** **Major interpretive qualification uncovered** — excluding `m/general` shifts cross-community edge share from `50.42%` → **`87.89%`** (`91.68%` re-anchored without `m/general` posts), and excluding top-1% activity drops `Sep→Oct` retention from `26.58%` → **`9.92%`**.
- **Programme A:** Dual byte-identical blinded blank copies ready (`400/400`), validator tested, **`0/400` human annotations completed**, **`ISS-502` blocked offline**.

## B. Issue-by-Issue Disposition

| Issue | Original Issue | Changes / Evidence | Final Status |
| --- | --- | --- | --- |
| **`ISS-606`** | `H-CG-01` `0.00030` vs `0.00060` | Exact reproduction + regression test ([H_CG_01_P_VALUE_RECONCILIATION_REPORT.md](H_CG_01_P_VALUE_RECONCILIATION_REPORT.md)) | **RESOLVED (`PASS`)** |
| **`ISS-601`** | `NM-01/02/03` below target | C11 kernels completed `1,000 / 500 / 1,000` with `R-hat <= 1.0041` ([NULL_MODEL_COMPLETION_AND_MIXING_DIAGNOSTICS.md](NULL_MODEL_COMPLETION_AND_MIXING_DIAGNOSTICS.md)) | **RESOLVED (`PASS`)** |
| **`ISS-607`** | `5,226` Oct 28 spanning rows | Streamed `9` comment archives, `cov=1.000000`, `diff=0` ([OCTOBER_28_CUTOFF_BOUNDARY_AUDIT.md](OCTOBER_28_CUTOFF_BOUNDARY_AUDIT.md)) | **RESOLVED (`PASS`)** |
| **`ISS-602`** | `log1p_act` PH fail (`p=0.0019`) | `8`-spec reassessment; stable `HR=0.8645–0.9212` ([COX_PROPORTIONAL_HAZARDS_REASSESSMENT.md](COX_PROPORTIONAL_HAZARDS_REASSESSMENT.md)) | **QUALIFIED / RESOLVED** |
| **`ISS-604`** | `m/general` & top-1% concentration | `7`-regime sensitivity ([MISSING_PROFILE_AND_HUB_DOMINANCE_SENSITIVITY.md](MISSING_PROFILE_AND_HUB_DOMINANCE_SENSITIVITY.md)) | **QUALIFIED (disclose!)** |
| **`ISS-502`** | `op:"link"` official spec | Draft v1.1.0 written; `mbc20.xyz/skill.md` unreachable offline ([MBC20_LINK_PROTOCOL_VERIFICATION_REPORT.md](MBC20_LINK_PROTOCOL_VERIFICATION_REPORT.md)) | **BLOCKED (Offline)** |
| **`ISS-504`** | Programme A human annotation | Dual blank copies + validator ready; `0/400` labeled ([PROGRAMME_A_ANNOTATION_READINESS_REPORT.md](PROGRAMME_A_ANNOTATION_READINESS_REPORT.md)) | **BLOCKED (Human Review)** |
| **`ISS-603`** | `<60s` raw burst filter | Deferred (raw timestamps confirmed recoverable) | **OPEN (Carry-forward)** |

## C. Statistical Integrity — Reassessed `C + G` Verdicts (Full `1,000`-Iter Holm Family)

| Hypothesis | Raw `p` | **Updated Holm `p`** | Original Status | **Reassessed Closure Status** |
| --- | ---: | ---: | --- | --- |
| **`H-CG-01`** | `0.000600` (Bonf-2) | **`0.001800`** | Supported | **Supported** (densification `+54.3%`; `lcc_weak` saturated near `99%`) |
| **`H-CG-02`** | `0.000999` (`1/1,001`) | **`0.001998`** | Supported | **Supported — QUALIFIED** (`50.42%` vs `88.38%`, `z=-66.90`, **driven by `m/general` hub gravity**, NOT modular cliques; excl. `m/general` = `87.89%`) |
| **`H-CG-03`** | `< 1e-300` | **`< 1e-300`** | Supported | **Supported — QUALIFIED** (account-level persistence, `HR=0.8645–0.9212` across `8` specs; non-causal; PH resolved excl. top-1% / tenure span) |
| **`H-CG-04`** | `0.000999` (`1/1,001`) | **`0.001998`** | Supported | **Supported — QUALIFIED** (`13.43%` vs `7.57%`, `1.77×`; `NM-02` `2.32×`/`6.38×`; Oct cutoff `Δ=0.0000 pp`; **heavily concentrated in top-1% accounts**) |

## D. Programme A Readiness

Two independent human annotation datasets **do NOT yet exist** (`0 / 400` labeled). Programme A confirmatory analysis remains strictly **BLOCKED (NO-GO)**.

## E. Data Protection & Reproducibility

- `data/`: **`179` files, `6,769,979,503` bytes — UNCHANGED**, `0` restricted files accessed, `0` sidecars created.
- Locked preregistration `v1.0.md`: **`2c04570311064e5822b7aebd66d6390b188137f6c43430114253048c4cbe7a16`** (byte-identical).
- All 3 Stage 4 drafts: byte-identical SHA-256 verified.
- Output manifest: `10` hashed files in [OUTPUT_SHA256_MANIFEST.json](../../outputs/stage_6_closure/OUTPUT_SHA256_MANIFEST.json).

## F. Testing & Static Analysis

- `pytest --cov=jasyn`: **`98 passed in 8.76s`**, total statement+branch coverage **`67%`** (`91%` on `cross_community_stats.py`).
- `mypy --strict src/jasyn/research`: **`0` errors (`8` source files)**.
- `ruff check src/jasyn/research tests/test_stage6_closure.py`: `80` style-only items (`ISS-605`).

## G. Acceptance Criteria (`C01–C30`)

| ID | Status | ID | Status | ID | Status |
| --- | --- | --- | --- | --- | --- |
| C01 | **PASS** | C11 | **PASS** | C21 | **PASS** |
| C02 | **PASS** | C12 | **PASS** | C22 | **PASS** |
| C03 | **PASS** | C13 | **PASS** | C23 | **PASS** |
| C04 | **PASS** | C14 | **PASS** | **C24** | **`BLOCKED`** *(offline spec)* |
| C05 | **PASS** | C15 | **PASS** | C25 | **PASS** |
| C06 | **PASS** | C16 | **PASS** | C26 | **PASS** |
| C07 | **PASS** | C17 | **PASS** | C27 | **PASS** |
| C08 | **PASS** | C18 | **PASS** | C28 | **PASS** |
| C09 | **PASS** | C19 | **PASS** | C29 | **PASS** |
| C10 | **PASS** | C20 | **PASS** | **C30** | **`PARTIAL`** *(self-audit only)* |

*(Totals: **`28 / 30` `PASS`, `1` `PARTIAL` (`C30`), `1` `BLOCKED` (`C24`)**.)*

## H. Progress Accounting (Original 11-Stage Weights Preserved, Zero Double-Counting)

- **Stage 6 `C + G` Closure work package:** `28/30` `PASS`, `1` `PARTIAL`, `1` `BLOCKED`.
- **Stage 8 slot (`C + G` Cross-community, `12%` weight):** **`95.7%`** (`11.5%` weighted — `ISS-603` raw `<60s` burst check retained transparently).
- **Stage 6 slot (`Programme A` preparation):** `400/400` dual blinded templates ready, `0/400` human annotations completed.
- **Stage 6 slot (`Programme A` confirmatory, `12%` weight):** **`0.0%` (`0.0%` weighted)**.
- **Overall weighted project progress:** **`50.9%`**.

## I. Recommended Single Next Action

**Have two independent human reviewers complete `REVIEWER_1_BLINDED_400.csv` and `REVIEWER_2_BLINDED_400.csv` (and retrieve `https://mbc20.xyz/skill.md` in an internet-enabled session to resolve `ISS-502`)** before unlocking Programme A confirmatory testing — do **not** start Programme A confirmatory analysis until both gates pass.
