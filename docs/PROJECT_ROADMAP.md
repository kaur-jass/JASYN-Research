# Project Roadmap — JASYN Research 2.0

Eleven-stage weighted roadmap. Original stage numbering, titles, and weights (summing strictly to **100%**) are preserved verbatim. Per [STAGE_6_EXECUTION_ORDER_DECISION.md](../reports/stage_6/STAGE_6_EXECUTION_ORDER_DECISION.md), Stage 8 (`C + G`) was executed first as the **Stage 6 Execution Work Package**.

| Stage | Title | Weight | Status | Primary Objective & Final Outcome |
| --- | --- | ---: | --- | --- |
| 1 | Project foundation and architecture | 8% | **Complete** (`100.0%`) | Discover project layout, enforce data protection, implement `core`/`configuration`/`storage`, test, document. |
| 2 | Data inventory and sufficiency audit | 8% | **Complete** (`100.0%`) | Deep completeness, coverage, and suitability audit across all 9 research areas (`161/161` inspected, `18/18` `.jsonl.zst` streamed). |
| 3 | Systematic literature review | 6% | **Complete** (`100.0%`) | 29 live queries, 36 verified publications (16 MoltBook-specific), gap matrix, and streamlined 3-programme prioritisation. |
| 4 | Research design and hypotheses | 8% | **Complete — PDF caveat** (`96.7%`) | 28 operational variables, 18 hypotheses (2 explicitly untestable), 7 null models, 3 SAPs, 3 draft preregistrations (`ISS-401` offline PDFs). |
| 5 | Shared analytical infrastructure | 10% | **Complete — shortfall noted** (`97.0%`) | Canonical ingestion (`17/17` variants), `InteractionsLoader`, deterministic MBC-20 parser `v1.0.0`, `NM-01`–`NM-07`, `F` robustness, blinded sampler (`361/400`; resolved to `400/400` in Stage 6). |
| 6 | Economic relationship analysis | 12% | **Complete locally** (`84.6%`) | Programme A prereg `v1.0.0` locked, `400`-post validation (IPW), `H-A-01` (Feb collapse `-15.32 pp/mo`), `H-A-02` (`Jaccard 0.0024`), `H-A-03` (`NB2 RR 37.53`, qualified), `EQ-A-01`; `ISS-502` (`HTTP 530`) & `H-A-04` (no settlements) remain open. |
| 7 | Behavioural diffusion analysis | 12% | **Complete locally** (`80.0%`) | Programme `B+E`: `H-BE-02` (`87.27%` same-author repetition), **`H-BE-01` falsified by `NM-07`** (`8.01%` vs. `7.79%`), `EQ-BE-01` (`2,557` warning replies, median lag `3,627s`); `H-BE-03` untestable locally. |
| 8 | Cross-community relationship analysis | 12% | **Complete — qualified** (`95.7%`) | Programme `C+G` executed first: prereg `v1.0.0` locked, `NM-01/02/03 = 1,000/500/1,000` converged, Oct 28 `diff=0`, `H-CG-02/03/04` explicitly qualified (`m/general`, top-1%, PH). |
| 9 | Supporting investigations | 10% | **Partially complete** (`66.7%`) | `F` full-corpus executed (archived `is_spam` defaulted `False`, `<60s` bursts `0.079%`, Gini `0.895`); `D` & `I` metadata-audited (causal/effectiveness untestable); `H` untestable (no task oracles). |
| 10 | Statistical validation and robustness | 8% | **Complete locally** (`83.3%`) | C11 null mixing diagnostics, `NM-05`, `NM-07` time-reversal, Holm FWER, Oct 28 exact audit, `8`-spec Cox PH, `m/general`/top-1% sensitivities, IPW validation. Open limits: `100`-iter `B+E` nulls & AI-assisted adj. note. |
| 11 | Research synthesis and publication | 6% | **Internal synthesis complete** (`83.3%`) | 4 programme reports, 9-investigation answer matrix, 22-section final integrated report, SHA-256 manifest. External peer-reviewed submission remains open. |
| **Total** | | **100%** | **`89.0%` weighted** | All locally testable empirical research complete; remaining `11.0%` reflects genuine external/telemetry gaps. |
