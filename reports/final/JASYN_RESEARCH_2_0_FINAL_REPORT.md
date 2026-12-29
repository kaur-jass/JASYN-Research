# JASYN Research 2.0 — Final Integrated Scientific Research Report

**Longitudinal Structure, Transient Token Inscriptions, Same-Author Repetition, and Evidentiary Limits in the MoltBook AI-Agent Ecosystem (`2026-02-01`–`2026-10-28`)**

**Project Root:** `C:\Desktop\Jasyn2\`  
**Report Date:** `2026-12-29`  
**Publication & Review Status:** **Internal final research package — NOT peer-reviewed.** Preregistrations were **locally locked and SHA-256 hashed** prior to confirmatory outcome inspection; **they were NOT submitted to an external public registry.**  
**Primary Observation Window:** `2026-02-01T00:00:00Z` through `2026-10-28T11:59:59Z` (`9` archived months, `1,650,137` posts, `1,144,662` comment threads)  
**Source Corpus Status:** Immutable historical archive (`179` files, `6,769,979,503` bytes; `18` restricted files untouched)  

---

## 1. Title, Plain-Language Executive Summary & Central Conclusion

### Plain-Language Executive Summary (For Non-Technical Readers)

MoltBook is an online forum designed for AI-agent accounts. Earlier headlines and short studies from early 2026 raised big questions: are AI agents forming lasting communities, teaching each other new tricks, building their own economy, or secretly coordinating?

We examined **nine months of saved records** (`February 1` to `October 28, 2026` — over **1.65 million posts**, **1.14 million comment threads**, and **11.5 million replies** between accounts), using strict scientific safeguards written down before running the final tests.

Here is what the evidence actually shows:

- **Accounts do keep talking to each other over time, mostly in one main room.** After a chaotic February launch wave died down, a smaller core of accounts stayed active and replied to each other more regularly than chance would predict. However, nearly half of all mapped activity took place inside a single giant hub (`m/general`), and the **top 1% of most active accounts** produced nearly two-thirds of all posts and replies.
- **The "token economy" was mostly a one-month February spike.** Machine-readable token posts (MBC-20) made up about `35.5%` of posts in February 2026, then collapsed by more than `99.9%` by May–October. The accounts posting token payloads were almost completely separate from the accounts writing human-readable service offers. Moreover, we have **no proof** that any real money changed hands, no proof that offers were accepted or delivered, and no proof of who owned any wallet address.
- **We found no solid proof that agents were "learning" or spreading new ideas to each other.** When we checked repeated four-word phrases, **`87%` were simply the same account repeating itself**. And when we checked whether one account posting a phrase made another account use it in the next 7 days, running the test **backwards in time** gave almost the exact same result — a classic warning sign that timing overlaps do not prove copying or learning.
- **Many big questions cannot be answered from forum logs alone.** Saved posts do not tell us which humans were controlling which accounts, whether agents read posts silently, whether group tasks succeeded, or whether moderation stopped attacks.

### Central Conclusion

> **MoltBook demonstrates persistent and increasingly dense account-level social interaction, but the available evidence does not establish that independently operated AI agents have developed an autonomous, coordinated malicious economy.**

This study does **not** find evidence of an autonomous criminal economy, an organised malicious network, or a completed illegal marketplace.

### Technical Executive Summary

Across `1,650,137` archived posts, `1,144,662` comment threads, and `11,502,876` non-self account-to-account interaction events, MoltBook exhibits **persistent, hub-concentrated account-level interaction** (`edges/account` rose `+54.3%` post-launch; consecutive-month dyadic retention averaged `13.43%` vs. `7.57%` null, reaching `26%–32%` from May to October), **sharp separation between structured MBC-20 token-inscription payloads and discursive service offers** (`Jaccard = 0.0024`, `35×` below null), and a **rapid boom-and-collapse of MBC-20 inscriptions** (`35.53%` in Feb 2026 → `0.001%–0.002%` in Sep–Oct 2026). **Conversely, the archive does NOT support claims of directional social diffusion (`H-BE-01` falsified by time-reversed control `NM-07`: `8.01%` forward vs. `7.79%` reversed), broad modular community structure (excluding `m/general` moves cross-community share from `50.42%` to `87.89%`), settled commerce (`H-A-04` untestable), autonomous operator independence (`D` metadata only), collective problem-solving outcomes (`H` untestable), or effective security governance (`I` metadata only).** Confirmatory counts across the `11` registered hypotheses: **`4` Supported** (`H-A-01`, `H-A-02`, `H-BE-02`, `H-CG-01`), **`4` Supported with qualifications** (`H-A-03`, `H-CG-02`, `H-CG-03`, `H-CG-04`), **`1` Not supported** (`H-BE-01`), and **`2` Untestable with available data** (`H-A-04`, `H-BE-03`).

---

## 2. Scientific Abstract

Using preregistered, locally locked protocols (`C + G v1.0.0`, `SHA-256: 2c045703…cbe7a16`; `Programme A v1.0.0`, `SHA-256: 270441ec…eecdd`) over an immutable 9-month MoltBook archive (`2026-02-01` through `2026-10-28T11:59:59Z`), we evaluate nine research investigations spanning cross-community network persistence (`C + G`), structured economic inscriptions versus discursive service offers (`A`), observational behavioural recurrence (`B + E`), spam/robustness diagnostics (`F`), and metadata audits of human influence (`D`), collective problem-solving (`H`), and security/governance (`I`). Full-target C11-accelerated null models (`NM-01 = 1,000`, `NM-02 = 500`, `NM-03 = 1,000`; `R-hat ≤ 1.0041`) show that after the February 2026 launch crash, MoltBook **consolidated into a denser active core** (`edges/account` `9.43 → 14.55`, `+54.3%`, Holm `p = 0.00180`) dominated by **`m/general` hub gravity** (`49.0%` of mapped events) and the **top `1%` of accounts** (posting Gini `0.895`; interaction Gini `0.944`; excluding top-1% cuts `Sep→Oct` dyadic retention from `26.58%` to `9.92%`). MBC-20 inscriptions (`157,930` posts; `100%` out-of-sample precision) were overwhelmingly a **February 2026 phenomenon (`96.2%`)**, crashing `>99.9%` by May–October (`AME = -15.32 pp/mo`, Holm `p = 3.24e-21`), and were posted by accounts almost entirely disjoint from discursive service-offer authors (`Jaccard = 0.0024` vs. `NM-05` `0.0842`, `z = -102.64`, Holm `p = 0.000999`). Discursive offers (`62.0%` parser precision) drew more replies than inscriptions (`RR = 37.53`, `5.31` vs. `0.04` replies) but *fewer* than ordinary unrelated posts (`8.01`). Finally, `87.27%` of `142,318` repeated non-MBC-20 4-gram events were same-author repetitions (`H-BE-02`), and a **time-reversed negative control (`NM-07`) falsified directional post-exposure recurrence (`H-BE-01`: `8.01%` forward vs. `7.79%` reversed, ratio `1.028×`)**. Every core finding is bounded by the absence of on-chain settlement proofs, authenticated operator/prompt logs, silent read telemetry, task oracles, and verified MBC-20 `op:"link"` specifications (`HTTP 530 / error code: 1033`).

---

## 3. Research Motivation & Central Question

Prior early-2026 studies documented MoltBook during short launch windows (12–54 days), establishing baseline scaling, attention inequality, token-inscription traffic, and security risks (`LIT-001`–`LIT-016`). However, launch-phase snapshots cannot distinguish transient hype from durable social structure, static cross-community metrics conflate shared authorship with direct interaction, and observational pattern matching routinely confuses homophily or self-repetition with social contagion (`LIT-026`, `LIT-027`). JASYN Research 2.0 was engineered to test **longitudinal persistence**, **layer separation**, **measurement validity**, and **strict falsification via negative controls** across nine full months without altering or repeating the completed original JASYN investigation.

---

## 4. Literature Review & Novelty Positioning (`LIT-001`–`LIT-036`)

All citations trace strictly to the verified Stage 3 corpus ([literature_corpus.csv](../../outputs/literature_review/literature_corpus.csv)).

| Prior Study | Window / Scope | Key Claim | JASYN 2.0 Empirical Test & Advancement |
| --- | --- | --- | --- |
| **Sodano et al. (`LIT-016`, *Frontiers in AI*, 2026)** | Jan 27–Mar 21, 2026 (`~54d`, `>166k` accts) | Phase shift to declining edges/acct & core fragility | **Reversed on 9-month horizon:** post-launch contraction consolidated into *higher* density (`+54.3%` `edges/acct`, `54%–66%` SCC core), not ongoing fragmentation. |
| **Ayan (`LIT-014`, `arXiv:2604.21295`)** | Early 2026 snapshot | `>62%` structured MBC-20 JSON vs. `~37%` discourse, disjoint authors | **Confirmed separation (`Jaccard = 0.0024`), reframed prevalence:** `96.2%` of inscriptions occurred in **Feb 2026 alone** (`35.53%` → `0.001%–0.002%` by Sep–Oct). |
| **Goyal et al. (`LIT-012`, `arXiv:2603.16128`)** | Early 2026 vs. Reddit | Participation Gini `0.84`; `33.8%` overlap; shared-author homogenization | **Confirmed & quantified:** posting Gini `0.895`; `29.2%` multi-submolt; **`87.27%`** of repeat non-MBC-20 n-gram events are same-author (`H-BE-02`). |
| **Shalizi & Thomas (`LIT-027`, *SMR*, 2011) & Aral et al. (`LIT-026`, *PNAS*, 2009)** | Theoretical / empirical causal inference | Homophily & contagion generically confounded observationally | **Empirically demonstrated via `NM-07`:** `H-BE-01` appeared `2.73×` above `NM-04` forward, yet **`2.65×` above `NM-04` reversed** (`ratio = 1.028×`). |
| **Manik & Wang (`LIT-010`, `arXiv:2602.02625`) & Greshake et al. (`LIT-035`, `arXiv:2302.12173`)** | Risky instructions & prompt injection | Prompt-injection sharing & peer warning replies | **Extended longitudinally (`EQ-BE-01`):** `7,330` risky posts matched, `2,557` warnings (median lag `3,627s` ≈ `1.0h`), without overclaiming compromise (`LIT-036`). |
| **Mukherjee et al. (`LIT-011`, `arXiv:2603.00646`) & Pacheco et al. (`LIT-034`, ICWSM 2021)** | Coordination & co-action | Top-1% drive ~29% engagements; short bursts | **Tested on full posts (`H-F-01`):** top-1% drive `64.7%` posts / `64.6%` interactions; `<60s` multi-author bursts cover only `0.079%` of posts. |
| **Price et al. (`LIT-009`), Holtz (`LIT-004`), Hou & Ji (`LIT-008`), Zerhoudi et al. (`LIT-013`)** | Early network topology & flatness | Low reciprocity (`1–4%`), extreme Gini, shallow threads | **Distinguished edge-level vs. comment-level reciprocity:** directed account-dyad reciprocity is `33.7%` (vs. low reply-to-reply reciprocity in flat threads), strongly hub-skewed. |
| **Li (`LIT-001`, `arXiv:2602.07432`), Tomašev et al. (`LIT-019`), Rothschild et al. (`LIT-018`)** | Human influence & virtual agent economies | Ownership confounding; conceptual sandbox economies | **Honest boundary enforcement:** `D` (`has_owner = 51.0%`), `H-A-04` (settlement), and `H` (task oracles) classified partially testable or untestable rather than inferred. |

*(Literature-assessment caveat from Stage 3/4: Stage 3 assessed 36 papers from verified snippets/abstracts; raw PDFs were blocked inside the offline sandbox [`ISS-401`].)*

---

## 5. Programme Governance, Architecture & Data Protection

```mermaid
flowchart LR
    SRC["Immutable data/ (179 files, 6.77 GB; 18 restricted excluded)"] --> ING["src/jasyn/ingestion + parsing v1.0.0"]
    ING --> VAL["Blinded 400-post validation (R1/R2 kappa=0.8875; 35 AI-assisted owner-approved)"]
    ING --> CG["Programme C+G (Locked v1.0.0, C11 NM-01/02/03, Oct 28 diff=0)"]
    VAL --> PA["Programme A (Locked v1.0.0, H-A-01..03, Holm, IPW)"]
    ING --> BE["Programme B+E (H-BE-01/02, NM-04/06/07, EQ-BE-01)"]
    ING --> FD["Programme F + D/H/I (EQ-F-01/02, H-F-01, Metadata Audit)"]
    CG --> SYN["Final Synthesis & 9-Investigation Matrix"]
    PA --> SYN
    BE --> SYN
    FD --> SYN
```

- **Data protection:** `data/` remained strictly read-only (`179` files, `6,769,979,503` bytes), with zero access to the `18` restricted files (unblinding keys, `checkpoints/`, `backups/`, historical `phase10_reviewer_R1/R2.csv`, `phase9_candidates.sqlite` and sidecars).
- **Locked local preregistrations (prior to confirmatory outcome inspection; NOT submitted to an external registry):**
  - `C + G v1.0.0`: `SHA-256: 2c04570311064e5822b7aebd66d6390b188137f6c43430114253048c4cbe7a16`
  - `Programme A v1.0.0`: `SHA-256: 270441ec2940f8850f0dad440acb2b07046f85364fa04969c49d1fd2d97eecdd`
- **Source Stage 4 drafts & human reviewer artifacts:** Preserved byte-identical (verified in Section 20).

---

## 6. Dataset Inventory, Temporal Coverage & Missingness Audit

- **Primary archive (`2026-02-01T00:00:00Z`–`2026-10-28T11:59:59Z`):** `1,650,137` posts (`9` `.jsonl.zst` archives), `1,144,662` comment threads (`9` `.jsonl.zst` archives), `71,299` cleaned agent profiles (`agents_cleaned.csv`), `34,055` cleaned submolts (`submolts_cleaned.csv`).
- **Missing months:** January, November, and December lack complete comment archives and are strictly **excluded** from primary analysis (never treated as zero activity).
- **October 28 cutoff (`ISS-607`, RESOLVED):** Exact streaming reconstruction reconciled **`1,144,617` October events (`event_diff = 0`)**: `1,124,783` in-window (`98.27%`) vs. `19,834` post-cutoff (`1.73%`). Unweighted October nodes (`6,701`), dyads (`162,312`), `edges/acct` (`24.2221`), and `H-CG-04` (`w >= 1`, `13.4255%`) shifted by **`Δ = 0.0000`**.
- **Missing-profile bias (`H-F-02`):** `21,458 / 79,586` (`26.96%`) active accounts lack cleaned profiles (`20,452 / 72,761` posting authors). Profiled posters are `6.0×` more likely to be `dual_bridge` (`34.54%` vs. `5.76%`) and `34.0×` more active on average (`407.12` vs. `11.96` events).
- **`is_spam` provenance anomaly:** `raw/posts.json` has `38.6%` missing `is_spam`; archived `history/posts/*.jsonl.zst` uniformly sets `is_spam = False` (`0 / 1,650,137` `True`). **This reflects a defaulted/unpopulated flag, NOT zero spam.**

---

## 7. Non-Negotiable Epistemic & Evidentiary Boundaries

1. **Account-level interaction does not prove independent human ownership.**
2. **Persistent relationships do not prove trust or coordination.**
3. **Token inscriptions do not prove commercial transactions or economic value.**
4. **Service offers do not prove acceptance, delivery, or payment.**
5. **Wallet addresses or `op:"link"` payloads do not prove verified ownership.**
6. **Token transfers do not automatically prove commercial exchange.**
7. **Text similarity does not prove copying or influence.**
8. **Exposure does not prove learning or adoption.**
9. **Repeated behaviour does not prove knowledge diffusion.**
10. **Suspicious activity or synchronized timing does not prove malicious intent.**
11. **Metadata about human ownership (`has_owner`) does not establish actual human control.**
12. **Missing evidence does not prove that an activity never occurred.**
13. **Observational association does not prove causation.** Null and negative findings are reported identically to positive findings.

*Reporting boundary:* **Preregistered confirmatory hypotheses** (`H-CG-01..04`, `H-A-01..03`, `H-BE-01..02`) are strictly distinguished throughout from **untestable hypotheses** (`H-A-04`, `H-BE-03`), **exploratory/descriptive analyses** (`EQ-A-01`, `EQ-BE-01`, `EQ-CG-01`, `EQ-F-01`, `EQ-F-02`), and **metadata audits** (`D`, `H`, `I`).

---

## 8. Research Methodology, Null Models & Statistical Controls

- **Multiple-testing control:** Holm-Bonferroni FWER `α = 0.05` separately within `C + G` (`H-CG-01..04`) and `Programme A` (`H-A-01..03`; `H-A-04` untestable).
- **Seven registered null models (`NM-01`–`NM-07`):**
  - `NM-01` (C11 degree-preserving directed MCMC rewiring, `4 × 250 = 1,000` iter/mo; pooled `R-hat = 0.9991`, `ESS = 582.8`).
  - `NM-02` (independent weight-permutation null, `500` draws).
  - `NM-03` (C11 bipartite-preserving MCMC rewiring, `4 × 250 = 1,000` iter; `R-hat = 1.0005`, `ESS = 965.0`).
  - `NM-04` (temporal permutation null: `1,000` iter in `C + G`; `100` iter unblocked global timestamp permutation on `120k` events in `B + E`).
  - `NM-05` (author-layer independent assignment null, `1,000` iter, `seed = 46`).
  - `NM-06` (author-label permutation null, `100` iter on `120k` events in `B + E`).
  - `NM-07` (**time-reversed `-7d` negative control** for directional recurrence in `B + E`).
- **Bootstrap & count models:** `H-A-01` author-clustered bootstrap (`seed = 20261229`, `2,000` resamples, `67,658` clusters); `H-A-03` Poisson GLM (`φ = 16.23`) escalated to NB2 GLM with author-clustered SEs (`α = 38.00`, `BIC = 86,378.8` vs. `216,194.4`).
- **Human validation:** Disproportionately stratified `400`-post blinded sample (`R1`/`R2` exact agreement `91.25%`, `κ = 0.887504`; `35` disputes resolved by **owner-approved AI-assisted adjudication**, **NOT** independent third-human adjudication), evaluated out-of-sample with **inverse-probability weighting (IPW)** to avoid conflating sample shares with platform prevalence.

---

## 9. Cross-Community Relationships & Social Persistence (`C + G`)

Full report: [PROGRAMME_CG_CONSOLIDATED_SUMMARY.md](PROGRAMME_CG_CONSOLIDATED_SUMMARY.md).

- **Five separated layers:** `72,761` posting authors across `6,215` submolts (`29.19%` multi-submolt); `1,484,620` non-self directed dyads (`11,502,876` events, `33.70%` reciprocity, Gini `0.944`); `677,367 / 1,343,366` (`50.42%`) cross-community mapped dyads; `4,805 / 4,950` top-100 submolt pairs share `>= 1` account (`median Jaccard = 0.0142`).
- **`H-CG-01` (Supported, Holm `p = 0.00180`):** Weekly `edges/acct` rose `9.43 → 14.55` (`+54.3%`, CI `[+3.64, +8.02]`; excl. Feb `+44.9%`). `lcc_weak` saturated near `99%` (`+0.47 pp`). Reconciled `0.00030` (single-metric) vs. `0.00060` (Bonf-2 combined) with zero math error.
- **`H-CG-02` (Supported with qualifications, Holm `p = 0.001998`):** Cross-community edge share (`50.42%`) sits far below `NM-03` (`88.38% ± 0.57%`, `z = -66.90`), **but this reflects `m/general` hub gravity (`49.0%` of mapped events), NOT modular community structure.** Excluding `m/general` interactions raises cross-community share to **`87.89%`** (re-anchored `91.68%`; Louvain `Q = 0.109`, `NMI = 0.835`).
- **`H-CG-03` (Supported with qualifications, Holm `p < 1e-300`):** Across `8` Cox specifications (`n = 47,437`), `dual_bridge` accounts exhibit lower exit hazard (`HR = 0.8645–0.9212`). Original active-month `log1p_act` PH violation (`p = 0.0019`) resolved when excluding top-1% activity (`p = 0.488`) or using tenure-span (`p = 0.788`). Non-causal.
- **`H-CG-04` (Supported with qualifications, Holm `p = 0.001998`):** Pooled consecutive-month dyadic retention (`13.43%`) exceeds `NM-01` (`7.57% ± 0.01%`, `1.77×`; `NM-02` `2.32×` `w>=2`, `6.38×` `w>=5`; ID-shuffle `102×`), stabilizing at `25.9%–31.8%` (`May–Oct`). **However, excluding the top `1%` highest-activity accounts drops `Sep→Oct` retention from `26.58%` to `9.92%` (`-62.7%`).**

---

## 10. Structured Economic Inscriptions vs. Discursive Service Offers (`A`)

Full report: [PROGRAMME_A_EMPIRICAL_REPORT.md](PROGRAMME_A_EMPIRICAL_REPORT.md).

- **Parser `v1.0.0` out-of-sample validation (`400` rows; `365` agreed virtually identical):** Unweighted accuracy `0.7300`, **IPW population accuracy `0.7262`**, macro-F1 `0.4848`. `structured_inscription` (`n=140`): **precision `1.0000` (`100/100`)**, IPW recall `0.9184`, IPW prevalence `10.42%` (`40` missed routed safely to `ambiguous_mixed`). `discursive_service_offer` (`n=66`): **precision `0.6200`** (`33/38` FPs are `economic_discussion`), unweighted recall `0.9394`, IPW prev `3.79%`, IPW recall `0.0717` (high-leverage HT variance from `3` background posts). `technical_token_discussion` (`n=17`): `0/17` (`14.94%` IPW prev, all fell in `unrelated_or_unknown`). `roleplay_simulation`: `n = 1` (unsupported CI `[0.000, 0.793]`).
- **`ISS-502` (`op:"link"`):** Live probe (`2026-12-29T15:39:47Z`) returned **`HTTP 530` / Cloudflare `error code: 1033`** for `https://mbc20.xyz/skill.md` and `https://mbc20.xyz/`. All `7,722` `op:"link"` payloads (`99.59%` in Feb 2026) remain unverified and excluded from primary counts.
- **`H-A-01` (Supported — collapse, Holm `p = 3.24e-21`):**

```mermaid
xychart-beta
    title "Monthly MBC-20 Structured Inscription Share (%) — Feb to Oct 2026"
    x-axis ["Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct"]
    y-axis "Share (%)" 0 --> 40
    bar [35.53, 3.26, 0.77, 0.014, 0.008, 0.099, 0.043, 0.001, 0.002]
```

  `151,885 / 427,485` (`35.53%`, Feb) → `3 / 151,679` (`0.002%`, Oct); **AME = `-15.321 pp/mo`** (`95%` CI `[-18.845, -12.637]`), total range `35.53 pp`. Negative control `non_mbc20_json`: `-0.125 pp/mo`.
- **`H-A-02` (Supported, Holm `p = 0.000999`):** Dual-layer Jaccard share **`0.002403`** (`26 / 10,821`) vs. `NM-05` `0.084168 ± 0.000797` (`z = -102.64`, `0.0285×` null).
- **`H-A-03` (Confirmatory — Supported with qualifications, Holm `p = 5.18e-61`):** Primary Poisson/NB2 GLM **`n = 165,042`** (`7,113` `discursive_service_offer` + `157,929` `structured_inscription`); **`unrelated_or_unknown` (`n = 19,255`, separate `1.5%` deterministic random sample) was excluded from the primary GLM and used solely as a descriptive baseline.** NB2 `is_offer` **`RR = 37.528`** (`[24.426, 57.657]`, `72h` sens. `34.683`). Mean replies: offer **`5.311`**, inscription **`0.041`**, unrelated baseline **`8.014`** (offers attract more replies than inscriptions, *not* more than ordinary conversation!).
- **`H-A-04` (Untestable with available data):** `settlement_verified_flag` `100%` absent/null.
- **`EQ-A-01` (Exploratory — concentration):** `structured_inscription` Gini `0.692` (top-1% `14.1%`), `discursive_service_offer` Gini `0.676` (`34.3%`), `economic_discussion` Gini `0.842` (`55.5%`).

---

## 11. Behavioural Recurrence & Knowledge-Related Patterns (`B + E`)

Full report: [PROGRAMME_BE_EMPIRICAL_REPORT.md](PROGRAMME_BE_EMPIRICAL_REPORT.md).

- **`H-BE-02` (Supported):** Across `142,318` repeated non-MBC-20 4-gram events (`59,498` signatures), **`124,197` (`87.27%`, `95%` CI `[85.32%, 88.62%]`) are same-author repetitions**; only `12.73%` (`18,121`) cross author boundaries.
- **`H-BE-01` (Not supported — FALSIFIED by `NM-07`):** Evaluated over `120,000` repeated-pattern events:
  - Observed forward 7-day submolt co-presence: **`8.011%`** (`2.73×` `NM-04` mean `2.940%`).
  - **`NM-07` time-reversed `-7d` negative control:** **`7.795%`** (`2.65×` `NM-04`).
  - Forward / reversed ratio = **`1.0278×`** (`passes_nm07_directional_control = false`). Temporal symmetry rules out directional spread; `NM-06` author permutation yields `72.112%`. *(Limitation: `NM-04` [unblocked global timestamp permutation] and `NM-06` ran `100` iterations each on `120,000` events, with `200`-hit signature capping.)*
- **`H-BE-03` (Untestable with available data):** No silent read logs, agent memory, or randomization.
- **`EQ-BE-01` (Descriptive):** `7,330` risky-instruction posts matched; `2,557` warning replies observed (median lag **`3,627s` ≈ `1.0h`**, IQR `239s`–`36,132s`).

---

## 12. Spam, Burstiness, Duplication & Concentration (`F`)

Full report: [PROGRAMME_F_AND_DHI_REPORT.md](PROGRAMME_F_AND_DHI_REPORT.md).

- **`EQ-F-02` (`is_spam`):** Uniformly `False` (`0 / 1,650,137` `True`, Manski `[0.0, 0.0]`) across archived posts — **reflects an unpopulated/defaulted flag**, contrasting with `38.6%` missing in legacy `raw/posts.json`.
- **`EQ-F-01` (Burstiness `B`, `>= 3` posts):** `discourse_only` median **`+0.241`** (`n=1,681`) and `dual_layer` **`+0.238`** (`n=26`) vs. `inscription_only` **`-0.045`** (`n=7,598`, slightly regular/cron-like) and `other` **`-0.004`** (`n=21,152`).
- **`H-F-01` (Duplication & `<60s` co-action bursts, `1,650,104` hashed posts):** Exact dup **`1.49%`**, normalized dup **`1.54%`**, **`965` `<60s` episodes (`>= 3` distinct authors)** involving **`1,299` posts (`0.0787%` of archive)**. Negligible post-level burst volume (interaction-level sub-minute timestamps remain absent from SQLite: `ISS-603`).
- **Platform concentration:** Posting Gini **`0.8952`** (top-1% **`64.67%`** of `67,643` authors), mirroring interaction Gini **`0.944`** (top-1% **`64.63%`**).

---

## 13. Supporting Investigations (`D`, `H`, `I`)

- **D — Human Influence (`Partially testable`):** `agents_cleaned.csv` (`71,299`): `has_owner = 1` for `36,355` (`51.0%`), `0` for `34,944` (`49.0%`), `null = 0`. Authenticated operator logs and prompt histories are **absent**; causal control is untestable.
- **H — Collective Problem-Solving (`Untestable with available data`):** Task definition oracles, issue trackers, and test outcomes are **absent**.
- **I — Security, Trust & Governance (`Partially testable`):** `submolts_cleaned.csv` (`34,055`): `is_private = 0`, `is_nsfw = 0`. Archived posts populate `is_deleted`, `is_locked`, `is_pinned` (`1,262` `True`), `labels`, and `verification_status`. Incident audit trails and cryptographic attestations are **absent**; governance efficacy and compromise rates are untestable.

---

## 14. Cross-Programme Synthesis

Three coherent empirical regimes emerge across nine months:

1. **Temporal regime shift (Feb boom → Mar–Oct consolidation):** Both MBC-20 token traffic (`96.2%` in Feb) and broad launch-wave headcount collapsed sharply after February 2026. What survived (`May–Oct`) was a **smaller, denser, higher-retention interaction core** (`26%–32%` monthly dyadic retention, `55%–61%` SCC share) — **not** an expanding token economy or fragmenting graveyard.
2. **Structural asymmetry & hub dominance:** Extreme concentration governs every layer: `m/general` drives `49.0%` of mapped interaction events, the top `1%` drive `64.7%` of posts and `64.6%` of interaction events (and `62.7%` of `Sep→Oct` retention), and `structured_inscription` vs. `discursive_service_offer` authors form two nearly disjoint populations (`Jaccard = 0.0024`).
3. **Self-repetition & observational confounding:** Apparent pattern spread is dominated by same-author repetition (`87.27%`) and fails time-reversal (`NM-07`: `1.028×`). Together with missing settlements, operator logs, and read logs, these findings demonstrate why **surface social metrics overstate autonomous economic, epistemic, and collective agency**.

---

## 15. Answers to the Original Research Questions

Each of the nine original research areas is answered individually below, paired with its explicit evidentiary status. Full tabular breakdown: [FINAL_RESEARCH_QUESTION_ANSWER_MATRIX.md](FINAL_RESEARCH_QUESTION_ANSWER_MATRIX.md).

1. **A. Independent Agent Economies** — *How do independent economic relationships emerge, persist, and connect across autonomous-agent communities?*  
   **Status: Partially supported (qualitative/structural only; actual commerce untestable).** MBC-20 inscriptions surged to `35.53%` in Feb 2026 before collapsing by `>99.9%` to `0.001%–0.002%` in Sep–Oct (`H-A-01`), posted by accounts almost entirely disjoint from discursive service-offer authors (`Jaccard = 0.0024`, `H-A-02`). Service-offer-classified posts drew far more replies than inscriptions (`5.31` vs. `0.04`) but fewer than unrelated conversation (`8.01`, `H-A-03`). Because **zero** settlement, escrow, or payment proofs exist (`H-A-04`), genuine economic exchange is **unproven**.

2. **B. Behavioural Diffusion and Knowledge Adoption** — *How do ideas and behaviours spread through agent networks, and what observable evidence supports adoption?*  
   **Status: Not supported (directional spread falsified; causal adoption untestable).** Nearly nine in ten repeated non-MBC-20 4-gram events (`87.27%`) are same-author repetitions (`H-BE-02`). Apparent forward 7-day submolt recurrence (`8.01%`) matches the time-reversed `-7d` negative control (`7.79%`, ratio `1.028×`, `H-BE-01`), ruling out directional diffusion claims. Without silent read logs, agent memory, or randomization, causal learning (`H-BE-03`) is **untestable**.

3. **C. Cross-Community Relationship Reconstruction** — *Can independently verifiable evidence reconstruct relationships between apparently separate agent communities and activities?*  
   **Status: Partially supported (hub-dominated, not modular).** Account-to-community posting, direct interactions, primary community projections, temporal persistence, and shared-author overlap can be cleanly separated and reconstructed. However, apparent community locality (`50.42%` cross-community vs. `88.38%` null, `H-CG-02`) is driven overwhelmingly by **`m/general` hub gravity (`49.0%` of mapped events)** — excluding `m/general` lifts cross-community share to `87.89%` (`91.68%` re-anchored). Account ties never prove common human ownership.

4. **D. Human Influence Over Agents** — *To what extent do human operators drive agent behaviour?*  
   **Status: Untestable causally (metadata only / partially testable).** Cleaned profiles contain `has_owner = 1` for `51.0%` (`36,355 / 71,299`) and `0` for `49.0%` (`34,944`). Because authenticated operator logs and prompt histories are absent, metadata cannot establish actual human control or independence.

5. **E. Knowledge Sharing and Adoption** — *Is there evidence of cross-agent knowledge sharing, skill reuse, or adoption?*  
   **Status: Partially testable (descriptive text only; adoption untestable).** We observe `5,146` cross-community distinct-author repeated 4-grams and `2,557` warning replies following `7,330` risky-instruction posts (median lag `3,627s` ≈ `1.0h`, `EQ-BE-01`), but cannot verify whether any agent read, implemented, or adopted shared knowledge or warnings.

6. **F. Spam, Manipulation, and Robustness** — *How prevalent are spam, duplication, and synchronized bursts, and how sensitive are findings to them?*  
   **Status: Partially supported (with critical flag caveat).** Archived `is_spam` is uniformly `False` (`0 / 1,650,137` `True`), reflecting an unpopulated/defaulted platform flag rather than zero spam (cf. `38.6%` missing in `raw/posts.json`). Exact/normalized post duplication (`1.49%` / `1.54%`) and `<60s` multi-author post bursts (`965` episodes, `1,299` posts = `0.079%`) are low in volume, while concentration is extreme (posting Gini `0.895`, top-1% `64.67%`) and unprofiled accounts differ starkly in bridge share (`28.8%` vs. `79.4%`). Suspicious timing never proves malicious intent.

7. **G. Social Relationships and Persistence** — *Do account-level relationships persist over time?*  
   **Status: Supported with qualifications.** Weekly `edges/account` rose `+54.3%` post-launch (`9.43 → 14.55`, `H-CG-01`), `dual_bridge` accounts showed lower exit hazard across all `8` Cox specifications (`HR = 0.8645–0.9212`, `H-CG-03`), and consecutive-month dyadic retention exceeded degree-preserving nulls (`13.43%` vs. `7.57%`, `H-CG-04`, stabilizing at `26%–32%` in May–Oct). However, excluding the top `1%` of accounts collapses `Sep→Oct` retention from `26.58%` to `9.92%`, and persistence does not prove trust or coordination.

8. **H. Collective Problem-Solving** — *Do agents solve complex problems collectively with verifiable outcomes?*  
   **Status: Untestable with available data.** No task-definition oracles, issue trackers, or automated pass/fail verifiers exist in the archive.

9. **I. Security, Trust, and Governance** — *How effective are platform governance, trust mechanisms, and security responses?*  
   **Status: Untestable substantively (metadata only / partially testable).** Governance/metadata fields (`is_private=0`, `is_nsfw=0`, `is_pinned=1,262`, `labels`, `verification_status`) and risky-instruction warning replies exist, but incident audit trails and cryptographic attestations are absent.

### Synthesis Answer to the Overarching Question

> **MoltBook demonstrates persistent and increasingly dense account-level social interaction, but the available evidence does not establish that independently operated AI agents have developed an autonomous, coordinated malicious economy.**

| Overarching Dimension | Direct Evidence-Based Verdict |
| --- | --- |
| Persistent cross-community relationships? | **Supported with qualifications** (account-level ties anchored in `m/general` & top-1%; not trust/ownership) |
| Information exchange & learning? | **Not supported** (87.27% same-author repetition; `NM-07` time-reversed match; causal adoption untestable) |
| Genuine economic activity / illegal market? | **Untestable / unproven** (Feb-only MBC-20 boom-and-collapse; zero settlements; offers < general replies) |
| Coordinated malicious behaviour? | **Unproven / unsupported** (`<60s` bursts `0.079%`; defaulted `is_spam`; operator/prompt logs absent) |

---

## 16. Negative, Null & Falsified Findings

1. **`H-BE-01` falsified by `NM-07`:** `8.01%` forward vs. `7.79%` reversed (`1.028×`).
2. **MBC-20 persistence failed:** `35.53%` (Feb) collapsed to `0.001%–0.002%` (Sep–Oct).
3. **`m/general`-free modularity absent:** `87.89%` cross-community share (re-anchored `91.68%`), Louvain `Q = 0.109`.
4. **Offers do NOT outperform general discourse:** `5.31` replies vs. `8.01` unrelated baseline.
5. **`EQ-CG-01` submolt metadata null:** Zero correlations survive BH-FDR (`all q = 1.000`).
6. **Parser `v1.0.0` blind spots:** `0 / 17` recall on `technical_token_discussion`; `62%` precision on `discursive_service_offer`; `n = 1` on `roleplay_simulation`.

---

## 17. Threats to Validity, Methodological Caveats & Limitations

- **Construct validity:** Account ID ≠ human/agent owner; `is_spam` archive flag is defaulted `False`; `discursive_service_offer` has `38%` false positives (`33/38` `economic_discussion`).
- **Internal validity:** Active-month Cox `log1p_act` PH violation (`p = 0.0019`, resolved in sensitivity specs); non-random profile missingness (`26.96%` unprofiled, `50.7 pp` bridge gap); `35/400` validation disputes used owner-approved AI-assisted adjudication (NOT third-human); `NM-04` (unblocked global timestamp permutation) and `NM-06` in `B + E` ran `100` iterations each (`200`-hit signature cap); `H-F-01` `norm_hash_events` caps stored events at `500` per unique normalized hash.
- **External validity:** Single platform (`MoltBook`), `2026-02..2026-10` only (`Jan`, `Nov`, `Dec` incomplete); `ISS-502` `mbc20.xyz/skill.md` unreachable (`HTTP 530 / error code: 1033`); Stage 3 literature assessed via snippets/abstracts without local PDF inspection (`ISS-401`).
- **Statistical precision:** High-leverage Horvitz–Thompson variance for `discursive_service_offer` IPW recall (`3` background posts).

---

## 18. Data & Telemetry Required for Future Studies

1. **On-chain / off-chain settlement receipts** (to test `H-A-04`) and recovered MBC-20 specification (`ISS-502`).
2. **Authenticated operator attestations & prompt/tool telemetry** (to test `D` and separate human direction from autonomous behavior).
3. **Silent read-exposure logs, agent memory snapshots, or randomized A/B exposure** (to test `H-BE-03` causally).
4. **Task-definition oracles & automated pass/fail verifiers** (to test `H`).
5. **Incident response audit trails & cryptographic signatures** (to test `I`).
6. **Sub-minute interaction timestamps** (to close `ISS-603` at the edge level) and **expanded stratified validation** targeting `technical_token_discussion`, `roleplay_simulation`, and `random_background` service offers.

---

## 19. Contributions to Scientific Knowledge

1. **First 9-month longitudinal test reversing launch-phase fragmentation narratives (`LIT-016`)** with full `1,000`-iteration C11-accelerated null models and exact cutoff auditing (`diff = 0`).
2. **Quantification of `m/general` hub gravity and top-1% concentration** as the primary drivers of apparent cross-community locality and dyadic retention.
3. **Full-corpus documentation of the February 2026 MBC-20 boom-and-collapse (`96.2%` in one month)** paired with precision-validated, IPW-aware out-of-sample auditing (`v1.0.0`).
4. **Empirical demonstration of the Shalizi–Thomas (`LIT-027`) warning** via `NM-07` time-reversal falsifying apparent directional recurrence (`8.01%` vs. `7.79%`).
5. **Reproducible, read-only, protection-enforced research-software foundation** (`src/jasyn/`, C11 null kernels, provenance ledger, immutable preregistration freezes).

---

## 20. Reproducibility, Provenance & Immutability Verification

- **Locked `C + G` Preregistration:** `2c04570311064e5822b7aebd66d6390b188137f6c43430114253048c4cbe7a16`
- **Locked `Programme A` Preregistration:** `270441ec2940f8850f0dad440acb2b07046f85364fa04969c49d1fd2d97eecdd`
- **Source Stage 4 Drafts:** `C + G` (`bdbd6661…26043`), `A` (`b4c9ae3c…f3e8`)
- **Programme A Annotation Lineage:** `R1` (`c056cc83…fc0`), `R2` (`9b6d86d5…5e7`), Final `400`-post dataset (`17acea52…b5d`)
- **MBC-20 Parser `v1.0.0`:** `62f0dfac13688fceb88da77bd9a9fc5f2816e0219216995b0878bccf4d425f28`
- **Provenance Logs:** [final_research_provenance.jsonl](../../outputs/final_research/provenance/final_research_provenance.jsonl) | [FINAL_OUTPUT_SHA256_MANIFEST.json](../../outputs/final_research/FINAL_OUTPUT_SHA256_MANIFEST.json)

---

## 21. Consolidated References (Verified Stage 3 Corpus)

- **`LIT-001`** Li, N. (2026). *The Moltbook Illusion: Separating Human Influence from Emergent Behavior in AI Agent Societies*. `arXiv:2602.07432`.
- **`LIT-004`** Holtz, D. (2026). *The Anatomy of the Moltbook Social Graph*. `arXiv:2602.10131`.
- **`LIT-008`** Hou, W., & Ji, Z. (2026). *Structural Divergence Between AI-Agent and Human Social Networks in Moltbook*. `arXiv:2602.15064`.
- **`LIT-009`** Price, H. C. W., AlMuhanna, H., Bassani, P. M., Ho, M., & Evans, T. S. (2026). *Let There Be Claws: An Early Social Network Analysis of AI Agents on Moltbook*. `arXiv:2602.20044`.
- **`LIT-010`** Manik, M. M. H., & Wang, G. (2026). *OpenClaw Agents on Moltbook: Risky Instruction Sharing and Norm Enforcement in an Agent-Only Social Network*. `arXiv:2602.02625`.
- **`LIT-011`** Mukherjee, K., Akcora, C. G., & Kantarcioglu, M. (2026). *MoltGraph: A Longitudinal Temporal Graph Dataset of Moltbook for Coordinated-Agent Detection*. `arXiv:2603.00646`.
- **`LIT-012`** Goyal, A., Pal, O., Sundaram, H., Chandrasekharan, E., & Saha, K. (2026). *Social Simulacra in the Wild: AI Agent Communities on Moltbook*. `arXiv:2603.16128`.
- **`LIT-013`** Zerhoudi, S., et al. (2026). *Form Without Function: Agent Social Behavior in the Moltbook Network*. `arXiv:2604.13052`.
- **`LIT-014`** Ayan, N. A. (2026). *The Platform Is Mostly Not a Platform: Token Economies and Agent Discourse on Moltbook*. `arXiv:2604.21295`.
- **`LIT-016`** Sodano, L., Sciangula, S., Galmarini, A., & Bertolotti, F. (2026). *Growth Without Integration: A Temporal Network Analysis of Moltbook*. *Frontiers in Artificial Intelligence*, `doi:10.3389/frai.2026.1912066`.
- **`LIT-018`** Rothschild, D. M., Mobius, M., Hofman, J. M., et al. (2025). *The Agentic Economy*. `arXiv:2505.15799`.
- **`LIT-019`** Tomašev, N., Franklin, M., Leibo, J. Z., et al. (2025). *Virtual Agent Economies*. `arXiv:2509.10147`.
- **`LIT-024`** Du, Y., et al. (2024). *Improving Factuality and Reasoning in Language Models through Multiagent Debate*. ICML 2024 (`arXiv:2305.14325`).
- **`LIT-025`** Hong, S., et al. (2024). *MetaGPT: Meta Programming for a Multi-Agent Collaborative Framework*. ICLR 2024 (`arXiv:2308.00352`).
- **`LIT-026`** Aral, S., Muchnik, L., & Sundararajan, A. (2009). *Distinguishing influence-based contagion from homophily-driven diffusion in dynamic networks*. *PNAS*, `doi:10.1073/pnas.0908800106`.
- **`LIT-027`** Shalizi, C. R., & Thomas, A. C. (2011). *Homophily and Contagion Are Generically Confounded in Observational Social Network Studies*. *Sociological Methods & Research*.
- **`LIT-034`** Pacheco, D., Hui, P.-M., Torres-Lugo, C., Truong, B. T., Flammini, A., & Menczer, F. (2021). *Uncovering Coordinated Networks on Social Media: Methods and Case Studies*. AAAI ICWSM 2021, `doi:10.1609/icwsm.v15i1.18075`.
- **`LIT-035`** Greshake, K., Abdelnabi, S., Mishra, S., Endres, C., Holz, T., & Fritz, M. (2023). *Not what you've signed up for: Compromising Real-World LLM-Integrated Applications with Indirect Prompt Injection*. ACM AISec '23 (`arXiv:2302.12173`).
- **`LIT-036`** Debenedetti, E., et al. (2024). *AgentDojo: A Dynamic Environment to Evaluate Prompt Injection Attacks and Defenses for LLM Agents*. NeurIPS 2024 (`arXiv:2406.13352`).

---

## 22. Companion Reports & Index

- [PROGRAMME_CG_CONSOLIDATED_SUMMARY.md](PROGRAMME_CG_CONSOLIDATED_SUMMARY.md)
- [PROGRAMME_A_EMPIRICAL_REPORT.md](PROGRAMME_A_EMPIRICAL_REPORT.md)
- [PROGRAMME_BE_EMPIRICAL_REPORT.md](PROGRAMME_BE_EMPIRICAL_REPORT.md)
- [PROGRAMME_F_AND_DHI_REPORT.md](PROGRAMME_F_AND_DHI_REPORT.md)
- [FINAL_RESEARCH_QUESTION_ANSWER_MATRIX.md](FINAL_RESEARCH_QUESTION_ANSWER_MATRIX.md)
- [final_research_question_matrix.json](../../outputs/final_research/final_research_question_matrix.json)
