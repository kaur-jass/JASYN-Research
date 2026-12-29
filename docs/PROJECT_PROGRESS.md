# Project Progress

Last updated: `2026-12-29` (Final empirical research, validation, and integrated synthesis complete across all locally testable programmes; honest weighted completion **`89.0%`**).

## Methodology

- Stage completion is calculated strictly as `(verified acceptance criteria met) / (total acceptance criteria for stage)`.
- Overall project completion is calculated strictly as `sum((criteria_met / criteria_total) * stage_weight)` across the preserved 11-stage roadmap weights summing to `100%`.
- Per [STAGE_6_EXECUTION_ORDER_DECISION.md](../reports/stage_6/STAGE_6_EXECUTION_ORDER_DECISION.md), execution order ran `C + G` (Stage 8 slot) ahead of Programme A (Stage 6 slot) without relabelling original stages or weights.
- **No credit is fabricated for untestable or externally blocked criteria** (`ISS-502` `HTTP 530 / error code: 1033`, `H-A-04` settlement proofs, `H-BE-03` silent read logs, `D` operator/prompt logs, `H` task oracles, `I` incident/attestation trails, external peer-review submission).

## Stage Status Table

| Stage | Weight | Status | Criteria Met | Stage Completion | Weighted Contribution |
| --- | ---: | --- | ---: | ---: | ---: |
| 1. Project foundation and architecture | 8% | Complete | 15 / 15 | 100.0% | 8.0% |
| 2. Data inventory and sufficiency audit | 8% | Complete | 22 / 22 | 100.0% | 8.0% |
| 3. Systematic literature review | 6% | Complete | 22 / 22 | 100.0% | 6.0% |
| 4. Research design and hypotheses | 8% | Complete (PDF caveat) | 29 / 30 | 96.7% | 7.7% |
| 5. Shared analytical infrastructure | 10% | Complete (sample shortfall noted) | 32 / 33 | 97.0% | 9.7% |
| 6. Economic relationship analysis (Programme A) | 12% | Complete locally (`ISS-502`/`H-A-04` open) | 11 / 13 | 84.6% | 10.2% |
| 7. Behavioural diffusion analysis (Programme B+E) | 12% | Complete locally (`H-BE-01` falsified; `H-BE-03` untestable) | 8 / 10 | 80.0% | 9.6% |
| 8. Cross-community relationship analysis (`C+G`, executed first) | 12% | Complete (qualified; Closure QA verified) | 22 / 23 | 95.7% | 11.5% |
| 9. Supporting investigations (`D, F, H, I`) | 10% | Partially complete (`F` full; `D/I` metadata; `H` untestable) | 6 / 9 | 66.7% | 6.7% |
| 10. Statistical validation and robustness | 8% | Complete locally (`100`-iter `B+E` nulls & adj. note) | 10 / 12 | 83.3% | 6.7% |
| 11. Research synthesis and publication | 6% | Final internal report complete (no external submission) | 5 / 6 | 83.3% | 5.0% |
| **Overall Project** | **100%** | **All locally testable research complete** | — | — | **`89.0%`*** |

*\*Exact unrounded sum = `88.996%` (displayed 1-decimal contributions sum to `89.1%` due to rounding).*

## Key Open / Externally Blocked Criteria (Why Progress Is `89.0%`, Not `100%`)

- **Stage 4 (`1` open):** Raw PDF full-text inspection blocked offline (`ISS-401`).
- **Stage 5 (`1` historical note):** Original Stage 5 blinded sample shortfall (`361/400`; later resolved to `400/400` in Stage 6).
- **Stage 6 / Programme A (`2` open):** `ISS-502` official `mbc20.xyz/skill.md` unreachable (`HTTP 530 / error code: 1033`); `H-A-04` settled-transaction evidence absent locally.
- **Stage 7 / Programme B+E (`2` open/limited):** `H-BE-03` causal read-exposure/learning untestable locally; `NM-04`/`NM-06` ran `100` iterations each (vs. `1,000`).
- **Stage 8 / Programme C+G (`1` open):** `ISS-603` sub-minute interaction-edge timestamps absent from SQLite aggregates (post-level `<60s` scan in Programme F found only `0.079%` of posts).
- **Stage 9 / Supporting `D, F, H, I` (`3` untestable substantively):** `D` causal human control (no operator/prompt logs); `H` collective problem-solving (no task oracles); `I` governance effectiveness (no incident/attestation trails).
- **Stage 10 / Validation (`2` limited):** `35/400` Programme A disputes used owner-approved AI-assisted adjudication rather than independent third-human adjudication; `B+E` `NM-04`/`NM-06` ran `100` iterations.
- **Stage 11 / Publication (`1` open):** External peer-reviewed submission / typeset publication not executed.

## Final Report Index

- [JASYN_RESEARCH_2_0_FINAL_REPORT.md](../reports/final/JASYN_RESEARCH_2_0_FINAL_REPORT.md)
- [FINAL_RESEARCH_QUESTION_ANSWER_MATRIX.md](../reports/final/FINAL_RESEARCH_QUESTION_ANSWER_MATRIX.md)
- [PROGRAMME_CG_CONSOLIDATED_SUMMARY.md](../reports/final/PROGRAMME_CG_CONSOLIDATED_SUMMARY.md)
- [PROGRAMME_A_EMPIRICAL_REPORT.md](../reports/final/PROGRAMME_A_EMPIRICAL_REPORT.md)
- [PROGRAMME_BE_EMPIRICAL_REPORT.md](../reports/final/PROGRAMME_BE_EMPIRICAL_REPORT.md)
- [PROGRAMME_F_AND_DHI_REPORT.md](../reports/final/PROGRAMME_F_AND_DHI_REPORT.md)
