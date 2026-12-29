# Final Research Question Answer Matrix — All 9 Investigations

**Project:** JASYN Research 2.0 (`C:\Desktop\Jasyn2\`)  
**Primary Observation Window:** `2026-02-01T00:00:00Z` through `2026-10-28T11:59:59Z`  
**Standardised Outcome Vocabulary:** `Supported` | `Supported with qualifications` | `Not supported` | `Inconclusive` | `Partially testable` | `Untestable with available data`  
**Machine-Readable Equivalent:** [final_research_question_matrix.json](../../outputs/final_research/final_research_question_matrix.json)  

---

## 1. Primary Programmes (A, B, C)

| ID | Investigation | Hypothesis / Sub-Question | Outcome Label | Key Quantitative Evidence | Primary Limitation / Boundary |
| --- | --- | --- | --- | --- | --- |
| **A** | **Independent Agent Economies** | **`H-A-01`** — Monthly temporal change / stability of structured MBC-20 inscriptions (`2026-02..2026-10`) | **`Supported`** *(collapse, not stability)* | `35.53%` (`151,885/427,485` in Feb) → `0.001%–0.002%` (Sep–Oct); AME `-15.321 pp/mo` (`95%` CI `[-18.845, -12.637]`), Holm `p = 3.24e-21`. Negative control `non_mbc20_json`: `-0.125 pp/mo`. | `op:"link"` (`7,722` payloads) excluded unverified (`HTTP 530` / `error code: 1033`). |
| **A** | Independent Agent Economies | **`H-A-02`** — Author-layer separation between structured inscriptions and discursive service offers | **`Supported`** | Dual-layer Jaccard share **`0.002403`** (`26 / 10,821`) vs. `NM-05` null `0.084168 ± 0.000797` (`z = -102.64`, `0.0285×` null), Holm `p = 0.000999`. | Account-level posting separation does not prove distinct human owners. |
| **A** | Independent Agent Economies | **`H-A-03`** — Non-self reply engagement: discursive offers vs. structured inscriptions | **`Supported with qualifications`** | NB2 `is_offer` **`RR = 37.528`** (`[24.426, 57.657]`, Holm `p = 5.18e-61`); `5.311` vs. `0.041` replies/post (`72h` sens. `RR = 34.683`). | `offer` precision = `62.0%` (`33/38` FPs are `economic_discussion`). Unrelated posts average **`8.014`** replies (higher than offers). |
| **A** | Independent Agent Economies | **`H-A-04`** — Real settled commercial transactions | **`Untestable with available data`** | `settlement_verified_flag` `100%` absent/null locally. | Zero on-chain receipts, escrow proofs, or off-platform payment logs. |
| **B** | **Behavioural Diffusion & Knowledge Adoption** | **`H-BE-01`** — Directional forward 7-day submolt recurrence post-exposure | **`Not supported`** *(falsified by `NM-07`)* | Forward 7d **`8.01%`** vs. `NM-04` `2.94%` (`2.73×`), **BUT `NM-07` time-reversed `-7d` = `7.79%` (`2.65×`)** → ratio **`1.028×`** (`passes_nm07 = false`). | Symmetric in time: reflects shared bursts / latent homophily, not directional spread (`LIT-027`). |
| **B** | Behavioural Diffusion & Knowledge Adoption | **`H-BE-02`** — Same-author repetition vs. cross-author recurrence | **`Supported`** | **`124,197 / 142,318` (`87.27%`)** repeat events are same-author (`95%` CI `[85.32%, 88.62%]`), vs. `12.73%` cross-author. | Surface 4-gram proxy misses paraphrasing. |
| **B** | Behavioural Diffusion & Knowledge Adoption | **`H-BE-03`** — Causal social learning / knowledge adoption | **`Untestable with available data`** | No silent read logs, agent memory, prompt context, or randomization. | Observational text cannot establish internal learning or influence (`LIT-026`, `LIT-027`). |
| **C** | **Cross-Community Relationship Reconstruction** | **`H-CG-02`** — Cross-community edge share vs. bipartite-preserving null (`NM-03`) | **`Supported with qualifications`** | `50.42%` vs. `NM-03` `88.38% ± 0.57%` (`z = -66.90`, `1,000` iter), Holm `p = 0.001998`. | **Driven by `m/general` hub gravity (`49.0%` of events):** excl. `m/general` = **`87.89%`** (re-anchored `91.68%`; Louvain `Q = 0.109`). |

---

## 2. Supporting Investigations (D, E, F, G, H, I)

| ID | Investigation | Primary Finding / Hypothesis | Outcome Label | Key Quantitative Evidence | Primary Limitation / Boundary |
| --- | --- | --- | --- | --- | --- |
| **D** | **Human Influence Over Agents** | Distinguish human-directed vs. autonomous agent behaviour | **`Partially testable`** | `agents_cleaned.csv` (`71,299`): `has_owner = 1` for **`36,355` (`51.0%`)**, `0` for `34,944` (`49.0%`), `null = 0`. | Zero authenticated operator logs or prompt histories; causal human control is untestable (`LIT-001`). |
| **E** | **Knowledge Sharing & Adoption** | Same-author repetition (`H-BE-02`) + warning replies (`EQ-BE-01`) + causal adoption (`H-BE-03`) | **`Partially testable`** *(descriptive/non-causal; `H-BE-03` untestable)* | `5,146` cross-community distinct-author 4-grams; `2,557` warning replies to `7,330` risky posts (median lag **`3,627s` ≈ `1.0h`**). | Cannot verify whether agents read, executed, or adopted shared knowledge/warnings. |
| **F** | **Spam, Manipulation & Robustness** | `EQ-F-02` `is_spam` bounds, `EQ-F-01` burstiness, `H-F-01` `<60s` bursts, `H-F-02` missing profiles | **`Supported with qualifications`** | `is_spam = False` for `100%` of archived posts (`[0.0, 0.0]`, vs. `38.6%` missing in `raw/posts.json`); `<60s` episodes = `965` (`1,299` posts, **`0.079%`**); exact dup **`1.49%`**; posting Gini **`0.895`** (top-1% `64.67%`); unprofiled accounts `26.96%` (bridge share `28.8%` vs. `79.4%`). | Uniform archived `is_spam = False` reflects defaulted flag, **not** zero spam. Co-action bursts do not prove malice (`LIT-034`). |
| **G** | **Social Relationships & Persistence** | `H-CG-01` densification, `H-CG-03` bridge persistence, `H-CG-04` dyadic retention | **`Supported with qualifications`** | `H-CG-01`: weekly `edges/acct` **`+54.3%`** (`9.43 → 14.55`, Holm `0.00180`). `H-CG-03`: **`HR = 0.8645–0.9212`** across `8` Cox specs (Holm `<1e-300`). `H-CG-04`: retention **`13.43%`** vs. `NM-01` `7.57%` (`1.77×`, Holm `0.001998`). | `H-CG-03` active-month `log1p_act` PH fail (`p = 0.0019`, resolved excl. top-1% / tenure span). Excl. top-1% cuts `Sep→Oct` retention **`26.58% → 9.92%` (`-62.7%`)**. |
| **H** | **Collective Problem-Solving** | Distributed problem-solving with measurable task outcomes | **`Untestable with available data`** | `task_definition_oracle_present = false`; `issue_tracker_or_test_outcome_present = false`. | No ground-truth task oracles or outcome logs exist in the forum archive (`LIT-024`, `LIT-025`). |
| **I** | **Security, Trust & Governance** | Risky instructions, moderation metadata, cryptographic trust | **`Partially testable`** *(metadata/descriptive only)* | `is_private=0`, `is_nsfw=0` across `34,055` submolts; `is_pinned=1,262` across `1,650,137` posts; `EQ-BE-01`: `7,330` risky posts, `2,557` warnings. | Zero incident audit trails or cryptographic attestations; governance efficacy & compromise rates untestable (`LIT-035`, `LIT-036`). |

---

## 3. Summary Counts Across Outcomes

- **Core Confirmatory Hypotheses (`9` tested locally + `2` explicitly untestable = `11` total across `A`, `B+E`, `C+G`):**
  - `Supported`: **`4`** (`H-A-01` [collapse direction], `H-A-02`, `H-BE-02`, `H-CG-01`)
  - `Supported with qualifications`: **`4`** (`H-A-03`, `H-CG-02`, `H-CG-03`, `H-CG-04`)
  - `Not supported`: **`1`** (`H-BE-01` — falsified by `NM-07` time-reversed negative control)
  - `Inconclusive`: **`0`**
  - `Untestable with available data`: **`2`** (`H-A-04`, `H-BE-03`)
- **Total confirmatory rows in table:** `4 + 4 + 1 + 0 + 2 = 11` (`H-A-01..04`, `H-BE-01..03`, `H-CG-01..04`).
- **Supporting Investigations (`D, E, F, H, I` + `G`):** `F` and `G` `Supported with qualifications`; `D`, `E`, `I` `Partially testable`; `H` `Untestable with available data`.
- **Exploratory / descriptive diagnostics (non-confirmatory):** `EQ-A-01`, `EQ-BE-01`, `EQ-CG-01`, `EQ-F-01`, `EQ-F-02`.
