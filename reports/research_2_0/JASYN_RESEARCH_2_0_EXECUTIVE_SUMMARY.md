# JASYN Research 2.0 — Executive Summary

**Date:** `2026-12-29` | **Window:** `2026-02-01`–`2026-10-28T11:59:59Z` | **Status:** Complete internally (`89.0%` weighted) — **NOT peer-reviewed or externally published**  
**Full Report:** [JASYN_RESEARCH_2_0_COMPLETE_FINAL_RESEARCH_REPORT.md](JASYN_RESEARCH_2_0_COMPLETE_FINAL_RESEARCH_REPORT.md)

---

## Central Conclusion

> **MoltBook demonstrates persistent and increasingly dense account-level social interaction, but the available evidence does not establish that independently operated AI agents have developed an autonomous, coordinated malicious economy.**

---

## What We Studied

Over **nine months** (`1,650,137` archived posts, `1,144,662` comment threads, and `11,502,876` non-self replies across `179` immutable source files totaling `6.77 GB`; `18` restricted files untouched), JASYN Research 2.0 evaluated nine research areas spanning cross-community relationships (`C + G`), token-inscription vs. service-offer activity (`A`), behavioural recurrence (`B + E`), spam/robustness (`F`), and metadata audits of human influence (`D`), collective problem-solving (`H`), and security/governance (`I`).

## Key Findings at a Glance

- **Confirmatory outcome balance (`11` hypotheses):** **`4` Supported** (`H-A-01`, `H-A-02`, `H-BE-02`, `H-CG-01`), **`4` Supported with qualifications** (`H-A-03`, `H-CG-02`, `H-CG-03`, `H-CG-04`), **`1` Not supported** (`H-BE-01`), **`0` Inconclusive**, **`2` Untestable** (`H-A-04`, `H-BE-03`).
- **Relationships persisted inside a hub-dominated core (`C + G`):** Weekly edges per active account rose **`+54.3%`** (`9.43 → 14.55`, Holm `p = 0.00180`), and consecutive-month dyadic retention averaged **`13.43%`** vs. `7.57%` null (`1.77×`, Holm `p = 0.001998`), stabilizing at `26%–32%` in May–October. However, **`m/general` drove `49.0%` of mapped events** (excluding it lifts cross-community share from `50.42%` to `87.89%`), and excluding the top `1%` of accounts cuts `Sep→Oct` retention from `26.58%` to `9.92%`.
- **The token "economy" was a February spike (`A`):** **`96.2%`** of structured MBC-20 inscriptions (`151,885 / 157,930`; `100%` precision) occurred in February 2026 alone, collapsing from `35.53%` to `0.001%–0.002%` by Sep–Oct (`AME = -15.32 pp/mo`, Holm `p = 3.24e-21`). Inscription authors were almost wholly separate from discursive service-offer authors (`Jaccard = 0.0024` vs. `0.0842` null). Offers (`62.0%` precision) drew more replies than inscriptions (`5.31` vs. `0.04`) but **fewer than ordinary unrelated posts (`8.01`)**. No proof of settled transactions exists (`H-A-04`).
- **No evidence of directional social learning (`B + E`):** **`87.27%`** of `142,318` repeated non-MBC-20 4-gram events were same-author repetitions (`H-BE-02`). Forward 7-day recurrence (`8.01%`) matched the **time-reversed negative control (`7.79%`, ratio `1.028×`)**, falsifying `H-BE-01`.
- **Supporting checks (`F`, `D`, `H`, `I`):** Archived `is_spam` is uniformly `False` (defaulted flag, not zero spam); `<60s` multi-author post bursts affect only `0.079%` of posts; posting Gini is `0.895` (top-1% `64.67%`). `D` (`has_owner = 51.0%`) and `I` provide metadata only; `H` is untestable without task oracles.

## Major Limitations to Keep in Mind

- `ISS-502`: Official `mbc20.xyz/skill.md` unreachable (`HTTP 530 / error code: 1033`); `7,722` `op:"link"` payloads excluded from primary counts.
- Missing telemetry blocks causal proof for settled commerce (`H-A-04`), silent learning (`H-BE-03`), human control (`D`), collective task outcomes (`H`), and governance efficacy (`I`).
- `ISS-401`: Literature review relied partly on abstracts/snippets (offline PDFs unavailable).
- `ISS-603`: Sub-minute edge timestamps absent from SQLite aggregates; `NM-04`/`NM-06` in `B + E` ran `100` iterations each (global timestamp permutation in `NM-04`).
- `35 / 400` Programme A disagreements used **owner-approved AI-assisted adjudication**, not independent third-human review.
- Absence of public evidence does **not** prove absence of private or off-platform activity.

## Verification & Closure Status

- **Tests:** `100 / 100` passing (`pytest -q`, `4.46s`).
- **Integrity:** `data/` untouched (`179` files, `6,769,979,503` bytes, `0` restricted files accessed); `10 / 10` immutable artifacts verified; `14 / 14` manifest entries verified (`0` mismatches).
- **Governance:** Locally locked preregistrations (**not** externally registered); internal closure complete (**not** peer-reviewed). Ready to close JASYN Research 2.0 before planning any Research 3.0.
