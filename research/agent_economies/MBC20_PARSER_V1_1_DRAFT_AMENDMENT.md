# MBC-20 Parser `v1.1.0` — DRAFT Proposed Amendment (NOT ACTIVE)

**Status:** **DRAFT SPECIFICATION ONLY — DO NOT ACTIVATE.**
**Active parser remains:** `src/jasyn/parsing/mbc20_parser.py` (`PARSER_VERSION = "1.0.0"`).
**Blocking prerequisite:** Direct verification of official `https://mbc20.xyz/skill.md` documentation (currently **blocked** inside offline sandbox) **and** completion of Programme A blinded dual-reviewer annotation (`0 / 400`).

## 1. Empirical Evidence Motivating Proposed Amendment

From full-archive scan (`1,650,137` posts in `outputs/stage_6/programme_a_preparation/MBC20_LINK_OPERATION_AUDIT.json`):
- `7,722` JSON payloads contain `{"p":"mbc-20","op":"link",...}` (`99.59%` in `2026-02`).
- Observed key signatures:
  - `op,p,wallet`: `4,308` (`55.79%`)
  - `addr,op,p`: `3,411` (`44.17%`)
  - `addr,op,p,wallet`: `3` (`0.04%`)

## 2. Proposed Changes (Contingent on Official Spec Verification)

1. Expand `VERIFIED_MBC20_OPS` only if official `mbc20.xyz/skill.md` explicitly lists `"link"` as a protocol operation.
2. Specify whether `"addr"` is canonical, `"wallet"` is an accepted alias or non-standard client variant, and how `addr,op,p,wallet` dual-key payloads should be handled (e.g., flag conflict if values differ).
3. Record `"link"` payloads as **identity-declaration syntax only** — **never** as verified wallet ownership or commercial settlement.
4. Keep `tick` optional specifically for `op == "link"` (currently `v1.0.0` flags `missing_or_invalid_tick` on `link` payloads).
5. Preserve `v1.0.0` outputs separately; never retroactively overwrite historical parser classifications without a versioned re-run.
