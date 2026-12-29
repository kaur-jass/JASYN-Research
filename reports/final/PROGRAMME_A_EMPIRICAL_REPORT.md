# Programme A Empirical Report — Structured Economic Inscriptions vs. Discursive Service Offers

**Programme:** A (Original Stage 6 Roadmap Slot, `12%` weight)  
**Observation Window:** `2026-02-01T00:00:00Z` through `2026-10-28T11:59:59Z` (`1,650,137` archived posts)  
**Locked Preregistration:** [ECONOMIC_INSCRIPTIONS_AND_DISCURSIVE_OFFERS_v1.0.md](../../research/preregistration/locked/ECONOMIC_INSCRIPTIONS_AND_DISCURSIVE_OFFERS_v1.0.md) (`SHA-256: 270441ec2940f8850f0dad440acb2b07046f85364fa04969c49d1fd2d97eecdd`)  
**Freeze Manifest:** [ECONOMIC_INSCRIPTIONS_PREREGISTRATION_FREEZE.json](../../outputs/preregistration/ECONOMIC_INSCRIPTIONS_PREREGISTRATION_FREEZE.json)  
**Machine-Readable Outputs:** [parser_validation_v1_results.json](../../outputs/final_research/programme_a/parser_validation_v1_results.json) | [programme_a_empirical_results.json](../../outputs/final_research/programme_a/programme_a_empirical_results.json)  
**Parser Version:** `mbc20_parser.py` `v1.0.0` (frozen, unmodified)  

> **Evidentiary Boundaries:** Structured MBC-20 inscriptions do **not** prove settled transactions or commercial value. Discursive service offers do **not** prove acceptance, delivery, or payment. Wallet addresses or `op:"link"` payloads do **not** prove ownership. All associations are observational and non-causal.

---

## 1. Pre-Analysis Governance & `ISS-502` Protocol Status

- **Preregistration lock:** Locked locally as a versioned record *prior* to inspecting confirmatory outcomes (`outcome_data_inspected_before_freeze: false`). Original Stage 4 draft (`SHA-256: b4c9ae3ceab4368d793ed0b4b7b4c2ed3720d46c9c672d9d96dcf94a7f8df3e8`) and review draft (`SHA-256: 8ab6f745717c14353f5c52adad1a016d422ddb4964ef11e059ca96d3581296b1`) remain byte-identical.
- **`ISS-502` (`op:"link"` external specification):** Earlier offline lookup ([MBC20_LINK_PROTOCOL_VERIFICATION_REPORT.md](../stage_6_closure/MBC20_LINK_PROTOCOL_VERIFICATION_REPORT.md)) recorded inability to retrieve `https://mbc20.xyz/skill.md`. A live HTTP probe outside the sandbox returned **`HTTP 530` (`error code: 1033`, Cloudflare Tunnel origin unreachable)** for both `https://mbc20.xyz/skill.md` and `https://mbc20.xyz/`.
  - **Consequence:** All `7,722` `op:"link"` payloads (`op,p,wallet`: `4,308` [`55.79%`]; `addr,op,p`: `3,411` [`44.17%`]; `addr,op,p,wallet`: `3` [`0.04%`]; `7,690` / `99.59%` in `2026-02`) remain **unverified** and are conservatively **excluded** from primary `structured_inscription` counts, appearing only in documented sensitivity analyses.
- **Agreed pre-lock decisions applied:** `H-A-01` deterministic author-clustered bootstrap (`seed = 20261229`, `2,000` resamples); `H-A-02` overlap measure termed **dual-layer Jaccard share** (not conditional probability); `H-A-03` primary model omits submolt size.

---

## 2. Human Annotation Validation Foundation (Unchanged)

- **Original blinded reviewer files:** `REVIEWER_1_BLINDED_400.csv` (`c056cc83cbf0a88318b09dfe7a10b38c7fda8804f9d4dade1059037b8dbd6fc0`) and `REVIEWER_2_BLINDED_400.csv` (`9b6d86d560a4b5392ca7ad622751c7eef915f8ca8340331317805d901a0db5e7`), both byte-identical.
- **Independent dual-reviewer agreement (unchanged):** `400` paired posts, `365` agreed (`91.25%`), `35` disagreed (all `ambiguous_mixed` [R1] vs. `structured_inscription` [R2]), unweighted Cohen's `κ = 0.887504`.
- **Adjudication disclosure:** All `35` disagreements (`26` `ambiguous_mixed`, `9` `structured_inscription`) were resolved via **owner-approved AI-assisted adjudication**, **NOT** independent third-human adjudication. See [PROGRAMME_A_FINAL_ANNOTATION_VALIDATION_REPORT.md](../stage_6_closure/PROGRAMME_A_FINAL_ANNOTATION_VALIDATION_REPORT.md) and [PROGRAMME_A_ADJUDICATION_PROVENANCE.md](../stage_6_closure/PROGRAMME_A_ADJUDICATION_PROVENANCE.md).
- **Consolidated dataset:** `PROGRAMME_A_FINAL_ANNOTATION_DATASET.csv` (`400 × 14`, `SHA-256: 17acea52d23f0a55dae3508931447da39101db82b18a6ac425b055f185308b5d`).
- **Disproportionate stratification:** Sampling frame sizes across `1,650,137` posts are `random_background: 1,449,913`, `structured_inscription: 157,930`, `ambiguous_mixed: 35,070`, and `candidate_service_offer: 7,224`. **Unweighted sample frequencies must never be cited as platform-wide prevalence.**

---

## 3. A2 — Parser `v1.0.0` Validation (Untuned Out-of-Sample Evaluation)

| Metric | Consolidated `400` Rows | Independent Agreed `365` Rows |
| --- | ---: | ---: |
| Unweighted Accuracy | `0.7300` | `0.7288` |
| **IPW Population Accuracy** | **`0.7262`** | **`0.7246`** |
| Unweighted Macro-F1 | `0.4848` | `0.4790` |
| Unweighted Weighted-F1 | `0.6939` | `0.6918` |
| Unweighted Balanced Accuracy | `0.5325` | `0.5322` |

### Per-Class Performance — Consolidated `400`-Post Dataset

| Class | Support | Pred. | TP | Precision (95% CI) | Recall (95% CI) | F1 | IPW Prev. | IPW Recall |
| --- | ---: | ---: | ---: | --- | --- | ---: | ---: | ---: |
| `structured_inscription` | `140` | `100` | `100` | **`1.0000`** (`[0.9630, 1.0000]`) | `0.7143` (`[0.6345, 0.7826]`) | `0.8333` | **`10.42%`** | **`0.9184`** |
| `discursive_service_offer` | `66` | `100` | `62` | **`0.6200`** (`[0.5221, 0.7090]`) | `0.9394` (`[0.8543, 0.9762]`) | `0.7470` | `3.79%` | `0.0717`* |
| `ambiguous_mixed` | `65` | `100` | `60` | `0.6000` (`[0.5020, 0.6906]`) | `0.9231` (`[0.8322, 0.9667]`) | `0.7273` | `2.17%` | `0.5873` |
| `unrelated_or_unknown` | `63` | `90` | `62` | `0.6889` (`[0.5872, 0.7751]`) | `0.9841` (`[0.9154, 0.9972]`) | `0.8105` | **`54.48%`** | `0.9999` |
| `economic_discussion` | `48` | `10` | `8` | `0.8000` (`[0.4902, 0.9433]`) | `0.1667` (`[0.0870, 0.2958]`) | `0.2759` | `13.32%` | `0.5276` |
| `technical_token_discussion` | `17` | `0` | `0` | `0.0000` (`[0.0000, 0.0000]`) | `0.0000` (`[0.0000, 0.1843]`) | `0.0000` | **`14.94%`** | `0.0000` |
| `roleplay_simulation` | `1` | `0` | `0` | `0.0000` (`[0.0000, 0.0000]`) | `0.0000` (`[0.0000, 0.7935]`) | `0.0000` | `0.88%` | `0.0000` |

*\*High-leverage Horvitz–Thompson variance: `3` `discursive_service_offer` posts sampled inside the `1,449,913`-post `random_background` stratum dominate the IPW denominator, depressing IPW recall sharply despite `93.94%` unweighted recall.*

### Key Diagnostic Errors (Confusion Matrix — `400` Rows)

- **`structured_inscription` is precision-perfect (`100 / 100`) and conservative:** All `40` missed inscriptions (`31` in the `365`-row agreed subset) were routed safely to `ambiguous_mixed`, never into discourse categories (`0` leakage to `discursive_service_offer`, `economic_discussion`, or `unrelated_or_unknown`).
- **`discursive_service_offer` suffers substantial false-positive dilution (`38 / 100` FPs):** **`33 / 38`** false positives are actually `economic_discussion` (`4` `ambiguous_mixed`, `1` `unrelated_or_unknown`). This directly qualifies `H-A-03`.
- **`technical_token_discussion` is completely unrecognised (`0 / 17`):** All `17` posts fell into `unrelated_or_unknown`.
- **`roleplay_simulation` (`n = 1`):** Unsupported for performance estimation (recall 95% CI `[0.0000, 0.7935]`); the single record fell into `unrelated_or_unknown`.

---

## 4. Confirmatory Hypothesis Results (Holm-Bonferroni FWER `α = 0.05`)

| Hypothesis | Raw `p` | Holm-Adjusted `p` | Outcome Label | Summary Finding |
| --- | ---: | ---: | --- | --- |
| **`H-A-01`** | `1.62e-21` | **`3.24e-21`** | **Supported** *(directional collapse, NOT stability)* | Structured inscriptions collapsed from **`35.53%`** (`2026-02`) to **`0.001%–0.002%`** (`2026-09..10`); AME **`-15.321 pp/month`** (`95%` CI `[-18.845, -12.637]`). |
| **`H-A-02`** | `0.000999` | **`0.000999`** | **Supported** | Dual-layer Jaccard share **`0.002403`** (`26 / 10,821`) vs. `NM-05` null **`0.084168 ± 0.000797`** (`z = -102.64`, **`0.0285×` null**). |
| **`H-A-03`** | `1.73e-61` | **`5.18e-61`** | **Supported with qualifications** | NB2 `is_offer` **`RR = 37.528`** (`[24.426, 57.657]`) vs. inscriptions (`5.311` vs. `0.041` replies/post), **qualified by `62%` offer precision** and **lower mean replies than unrelated posts (`8.014`)**. |
| **`H-A-04`** | `—` | `—` | **Untestable with available data** | `settlement_verified_flag` is `100%` absent/null; no independent on-chain or payment settlement records exist locally. |

---

## 5. `H-A-01` — Monthly Structured-Inscription Trajectory (`2026-02..2026-10`)

| Month | Structured Inscr. (`N`) | Eligible Posts (`D`) | Unclassifiable `M_m` | Proportion `p_m` | Excl. `m/general` | Unverified `op:"link"` | Non-MBC-20 JSON Control | Malformed JSON |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `2026-02` | **`151,885`** | `427,485` | `33` | **`35.53%`** | `53.58%` | `7,690` | `3,381` | `19,779` |
| `2026-03` | `4,804` | `147,245` | `0` | `3.26%` | `6.93%` | `9` | `505` | `593` |
| `2026-04` | `981` | `126,868` | `0` | `0.77%` | `1.88%` | `1` | `97` | `524` |
| `2026-05` | `19` | `136,881` | `0` | `0.014%` | `0.045%` | `1` | `138` | `313` |
| `2026-06` | `15` | `189,051` | `0` | `0.008%` | `0.032%` | `7` | `47` | `525` |
| `2026-07` | `157` | `159,432` | `0` | `0.099%` | `0.397%` | `6` | `120` | `459` |
| `2026-08` | `64` | `148,614` | `0` | `0.043%` | `0.169%` | `8` | `88` | `304` |
| `2026-09` | `2` | `162,849` | `0` | `0.001%` | `0.006%` | `0` | `66` | `414` |
| `2026-10` | `3` | `151,679` | `0` | `0.002%` | `0.008%` | `0` | `207` | `482` |

- **Primary model:** Logit slope `β = -2.4165`, **AME = `-15.321 pp/month`** (author-clustered bootstrap `SE = 1.608`, `95%` CI **`[-18.845, -12.637]`**, `seed = 20261229`, `2,000` resamples, `67,658` clusters), `Wald z = -9.53`, `p = 1.62e-21`.
- **Total observed range:** **`35.53 pp`** (`95%` CI `[34.40, 36.64]`). Manski bounds from `M_m = 33` in Feb are negligible (`[0.355272, 0.355349]`).
- **Sensitivities (AME, pp/month):** OLS `-2.555` | excl. Feb launch `-0.657` | excl. Oct partial `-16.889` | excl. `m/general` `-28.032` | incl. `op:"link"` `-15.984` | excl. top-1% authors `-43.445` | **negative control `non_mbc20_json`: `-0.125`**.
- **Reconciliation with `LIT-014` (Ayan, `arXiv:2604.21295`):** `96.2%` of all archived MBC-20 inscriptions (`151,885 / 157,930`) occurred in **February 2026 alone**. Thus, early-window observations reporting `>62%` structured-JSON prevalence reflect a **transient launch-month boom** that collapsed by `>99.9%` between May and October 2026.

---

## 6. `H-A-02` — Dual-Layer Author Separation (`NM-05`, `1,000` Iterations)

- **Primary population (`>= 2` eligible posts):** `41,587` authors (`inscription_layer = 9,035`, `discourse_layer = 1,812`, **`dual_layer = 26`**, `union = 10,821`).
- **Dual-layer Jaccard share:** **`0.002403` (`0.240%`)** (unconditional share across all eligible authors: `0.063%`).
- **`NM-05` null (`1,000` draws, `seed = 46`):** mean `0.084168 ± 0.000797` (`p5 = 0.08286`, `p95 = 0.08543`), **`z = -102.64`**, **`0.0285×` null** (`35×` below random expectation), one-sided `p = 0.000999`.
- **Sensitivities:**
  - `>= 5` posts: `J = 0.003364` (`25 / 7,431`)
  - Broad discourse (`offer ∪ economic_discussion`): `J = 0.006175` (`122 / 19,758`)
  - Incl. unverified `op:"link"`: `J = 0.002805` (`33 / 11,766`)
  - Excl. top-1% authors: `J = 0.000867` (`9 / 10,377`)
  - Excl. `m/general`: `J = 0.001904` (`19 / 9,981`)

---

## 7. `H-A-03` — Non-Self Reply Engagement Model (`n = 165,042`, `12,888` Clusters)

- **Sample definition (verified in `src/jasyn/research/final_empirical_suite.py`):**
  - **Primary Poisson / NB2 GLM design matrix (`n = 165,042`):** **`discursive_service_offer` (`n = 7,113`) + `structured_inscription` (`n = 157,929`)** (`7,113 + 157,929 = 165,042` exactly).
  - **Separate descriptive reference baseline (`n = 19,255`, *NOT* inside the primary GLM):** A deterministic `1.5%` random sample of `unrelated_or_unknown` posts (`random.Random(20261229)`, `random() < 0.015`, yielding `19,255` eligible posts after excluding final-72h posts) was retained strictly outside the primary design matrix for descriptive comparison (`neg_y`/`neg_x` vectors were collected but not fitted into the primary regression). *(Minor code-comment note: line 881 comment reads `"1%"`, whereas line 883 executes `0.015`, i.e., `1.5%`.)*
- **Exclusions:** `317` final-72h posts excluded across the combined `H-A-03` registry; `597` post-cutoff comments excluded; `0` unfetched threads / unresolved comment authors / invalid timestamps (`30,600` threads matched in comment archive). Primary model **omits submolt size** per locked preregistration.
- **Descriptive means:**
  - `discursive_service_offer` (`n = 7,113`): mean **`5.3113`** non-self replies, zero fraction `22.97%`.
  - `structured_inscription` (`n = 157,929`): mean **`0.0411`** non-self replies, zero fraction `1.0000` *(rounded to 4 decimal places; indicates overwhelming zero-reply mass)*.
  - `unrelated_or_unknown` reference baseline (`n = 19,255`): mean **`8.0135`** non-self replies.
- **Model selection:** Poisson GLM exhibited severe overdispersion (`Pearson φ = 16.228 > 1.5`, `BIC = 216,194.4`, `is_offer RR = 43.107`), triggering escalation to **`NB2_GLM_clustered_SE`** (converged in `3` outer iterations, `α = 37.996`, **`BIC = 86,378.8`**). Observed zeros (`94.87%`) were *lower* than NB2-predicted zeros (`98.04%`, excess `-3.17 pp`), so ZINB escalation was not triggered.
- **Primary NB2 estimates:** **`is_offer` `RR = 37.528`** (`95%` CI **`[24.426, 57.657]`**, `z = 16.55`, `p = 1.73e-61`); `profile_present` `RR = 27.475` (`[15.735, 47.974]`, `p = 2.28e-31`).
- **Fixed-horizon `72h` NB2 sensitivity:** `is_offer` **`RR = 34.683`** (`95%` CI `[22.161, 54.283]`, `p = 2.68e-54`, `α = 46.216`).
- **Crucial qualification:** Offer-classified posts draw far more replies than MBC-20 inscriptions (`5.31` vs. `0.04`), **not** more than ordinary non-economic conversation (`8.01`). Combined with `62%` precision (`33%` of predicted offers are `economic_discussion`), this measures **discourse-vs-inscription engagement divergence**, not validated commercial demand.

---

## 8. `EQ-A-01` — Author Concentration (Exploratory)

| Layer | Unique Authors | Gini Coefficient | Top-1% Share |
| --- | ---: | ---: | ---: |
| `structured_inscription` | `10,998` | `0.6922` | `14.12%` |
| `discursive_service_offer` | `1,940` | `0.6765` | `34.34%` |
| `economic_discussion` | `13,055` | `0.8419` | `55.52%` |

---

## 9. Limitations

1. **No settlement verification (`H-A-04`):** Zero on-chain, escrow, invoice, or external payment records exist locally.
2. **Unverified `op:"link"` (`ISS-502`):** `mbc20.xyz/skill.md` returned `HTTP 530 / error code: 1033`.
3. **Measurement error:** `discursive_service_offer` precision is `62.0%`; `technical_token_discussion` recall is `0.0%`; `roleplay_simulation` has `n = 1`.
4. **Adjudication provenance:** `35 / 400` validation labels used owner-approved AI-assisted adjudication rather than a third independent human.
5. **High-leverage IPW variance:** Only `3` offer posts appeared in the `random_background` stratum, inflating variance for IPW recall on `discursive_service_offer`.
