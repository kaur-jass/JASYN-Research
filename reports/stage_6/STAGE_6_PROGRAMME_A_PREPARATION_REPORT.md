# Stage 6 Programme A — Parallel Preparation Report (No Confirmatory Testing)

**Scope:** Narrowly scoped preparation for Programme A (`ISS-501`, `ISS-502`, blinded annotation readiness).
**Empirical Programme A testing performed:** **NO** (`0%` confirmatory execution).
**Stage 5 outputs overwritten:** **NO** (all Stage 6 prep artefacts written under `outputs/stage_6/programme_a_preparation/`).

---

## 1. `ISS-501` — Full-Archive Validation Sampling Expansion (`400 / 400` Achieved)

All **9** archived post files (`posts-2026-02.jsonl.zst` through `posts-2026-10.jsonl.zst`) were streamed read-only using unchanged `mbc20_parser.py` (`v1.0.0`) in `170.89s`.

| Stratum | Full-Archive Eligible Frame (`1,650,137` posts) | Stage 5 Selected | Stage 6 Added | Final Selected | Remaining Shortfall |
| --- | ---: | ---: | ---: | ---: | ---: |
| `structured_inscription` | `157,930` | `100` | `0` | **`100`** | `0` |
| `candidate_service_offer` | `7,224` | `100` | `0` | **`100`** | `0` |
| `ambiguous_mixed` | `35,070` | `61` | `39` (`seed=202606`) | **`100`** | **`0`** |
| `random_background` | `1,449,913` | `100` | `0` | **`100`** | `0` |
| **Total** | **`1,650,137`** | **`361`** | **`39`** | **`400`** | **`0`** |

- All `361` original Stage 5 records (`VAL-0001`–`VAL-0361`) are preserved verbatim.
- The `39` new `ambiguous_mixed` records (`VAL-0362`–`VAL-0400`) were sampled deterministically from `35,009` eligible non-duplicate candidates (`selection_probability = 0.001114`).
- `ANNOTATION_TEMPLATE_EXPANDED_400.csv` is **strictly blinded** (omits `sampling_stratum` and parser predictions).
- **Parse-error flag count across full archive:** `31,124` posts (`1.89%`).
- **Completed human annotations:** **`0 / 400`** (awaiting two independent human reviewers; zero labels fabricated).
- Machine-readable manifest: [VALIDATION_SAMPLE_EXPANDED_MANIFEST.json](../../outputs/stage_6/programme_a_preparation/VALIDATION_SAMPLE_EXPANDED_MANIFEST.json).

---

## 2. `ISS-502` — MBC-20 `op: "link"` Protocol Verification & Corpus Audit

### External Protocol Status (Honest Source Level)
- **Verification source level:** Secondary search-grounded summaries of arXiv research (including `arXiv:2604.21295` / `LIT-014` and related MoltBook papers) and public `moltbook.com` posts. Direct live retrieval of `https://mbc20.xyz/skill.md` was **not** possible inside the offline sandbox.
- **Finding:** `op: "link"` is documented as a **fourth MBC-20 operation** used to associate a MoltBook account with an external wallet address (e.g., EVM/Base `0x...`).
- **Schema split observed externally:** arXiv documentation examples cite `"addr"`, while community `moltbook.com` posts frequently use `"wallet"`.

### Full-Archive Empirical Audit (`1,650,137` Archived Posts)

| Key Signature | Count | Share of `link` Payloads |
| --- | ---: | ---: |
| `op,p,wallet` | `4,308` | `55.79%` |
| `addr,op,p` | `3,411` | `44.17%` |
| `addr,op,p,wallet` | `3` | `0.04%` |
| **Total `op: "link"` payloads** | **`7,722`** | **`100.00%`** |

- **Temporal concentration:** `7,690` of `7,722` (`99.59%`) appeared in **`2026-02`** alone (`9` in Mar, `1` in Apr, `1` in May, `7` in Jun, `6` in Jul, `8` in Aug, `0` in Sep, `0` in Oct).
- **Parser integrity:** `mbc20_parser.py` **`v1.0.0` was NOT silently modified.** Pending direct verification of `mbc20.xyz/skill.md` and completion of blinded annotation, `link` payloads remain conservatively flagged (`unverified_op:link`). A separately versioned `v1.1.0` parser amendment is recommended **after** human annotation begins/completes rather than tuning rules on the validation sample.
- Machine-readable audit: [MBC20_LINK_OPERATION_AUDIT.json](../../outputs/stage_6/programme_a_preparation/MBC20_LINK_OPERATION_AUDIT.json).

---

## 3. Two-Reviewer Annotation Readiness

| Metric | Count | Status |
| --- | ---: | --- |
| Eligible frame archived posts | `1,650,137` | Audited |
| Selected blinded worksheet records | `400` (`100 × 4` strata) | Complete (`0` shortfall) |
| Human annotations completed (R1 / R2) | **`0 / 400`** | Pending human reviewers |
| Inter-rater agreement | Unavailable | Awaits R1 + R2 completion |
| Programme A preregistration | `DRAFT — NOT YET LOCKED` | Awaits Stage 6+ start |
