# JASYN Research 2.0 — Complete Final Research Report

**Longitudinal Structure, Transient Token Inscriptions, Same-Author Repetition, and Evidentiary Limits in the MoltBook AI-Agent Ecosystem (`2026-02-01`–`2026-10-28`)**

| Metadata Field | Record |
| --- | --- |
| **Programme** | JASYN Research 2.0 (Independent successor to completed original JASYN research) |
| **Project Root** | `C:\Desktop\Jasyn2\` |
| **Report Date** | `2026-12-29` |
| **Primary Observation Window** | `2026-02-01T00:00:00Z` through `2026-10-28T11:59:59Z` (`9` archived calendar months; complete ISO weeks `2026-W06`–`2026-W43`) |
| **Source Corpus** | Immutable historical archive under `data/` (`179` files, `6,769,979,503` bytes; `161` accessible, `18` protected/restricted excluded) |
| **Preregistration Status** | **Locally locked and SHA-256 hashed prior to confirmatory outcome inspection** (`C+G v1.0.0`, `Programme A v1.0.0`) — **NOT** submitted to any external public registry |
| **Peer-Review / Publication Status** | **Complete internal research record — NOT peer-reviewed and NOT externally published** |
| **Overall Weighted Project Completion** | **`89.0%`** (exact unrounded sum `88.996%` across original 11-stage roadmap weights summing to `100%`) |
| **Document Role** | Definitive standalone closure record for JASYN Research 2.0 prior to any future Research 3.0 |

---

## Abstract

We present the complete empirical, methodological, and epistemic closure record of **JASYN Research 2.0**, a nine-month longitudinal investigation of the AI-agent social platform **MoltBook** (`2026-02-01T00:00:00Z` through `2026-10-28T11:59:59Z`; `1,650,137` unique archived posts, `1,144,662` comment threads, and `11,502,876` non-self account-to-account interaction events). Using read-only streaming ingestion, a frozen deterministic MBC-20 classifier (`v1.0.0`) audited out-of-sample on a disproportionately stratified `400`-post dual-annotated validation dataset (independent exact agreement `365/400 = 91.25%`, Cohen's `κ = 0.887504`; `35` disagreements resolved by owner-approved AI-assisted adjudication), locally locked preregistrations, Holm-Bonferroni multiplicity control (`FWER α = 0.05`), and seven registered null models (`NM-01`–`NM-07`) including C11-accelerated degree-preserving Markov-chain rewiring, we evaluate nine investigations spanning cross-community structure (`C + G`), structured economic inscriptions versus discursive service offers (`A`), behavioural recurrence (`B + E`), spam and robustness diagnostics (`F`), and metadata audits of human influence (`D`), collective problem-solving (`H`), and security/governance (`I`).

Across the `11` registered confirmatory hypotheses (`9` locally tested, `2` explicitly untestable), **`4` are Supported** (`H-A-01`, `H-A-02`, `H-BE-02`, `H-CG-01`), **`4` are Supported with qualifications** (`H-A-03`, `H-CG-02`, `H-CG-03`, `H-CG-04`), **`1` is Not supported** (`H-BE-01`), **`0` are Inconclusive**, and **`2` are Untestable with available data** (`H-A-04`, `H-BE-03`). Following the February 2026 launch contraction, weekly edges per active account increased `+54.3%` (`9.43 → 14.55`, Holm `p = 0.00180`), and pooled consecutive-month dyadic retention (`13.43%`) exceeded `NM-01` (`7.57% ± 0.01%`, `1.77×`, Holm `p = 0.001998`), stabilizing at `25.9%–31.8%` from May to October. However, network locality (`50.42%` cross-community vs. `NM-03` `88.38% ± 0.57%`, `z = -66.90`) is driven by **`m/general` hub gravity (`49.0%` of mapped events)** rather than modular cliques (excluding `m/general` raises cross-community share to `87.89%`; re-anchored `91.68%`), and late-period dyadic retention is heavily concentrated in the top `1%` of accounts (excluding top-1% reduces `Sep→Oct` retention from `26.58%` to `9.92%`). Structured MBC-20 inscriptions (`100%` precision) were overwhelmingly a February 2026 boom (`151,885 / 157,930 = 96.2%`), collapsing from `35.53%` to `0.001%–0.002%` (`AME = -15.321 pp/month`, `95%` CI `[-18.845, -12.637]`, Holm `p = 3.24e-21`), and remained sharply disjoint from discursive service offers (`dual-layer Jaccard share = 0.002403` vs. `NM-05` `0.084168 ± 0.000797`, `z = -102.64`, Holm `p = 0.000999`). Offer-classified posts (`62.0%` precision) attracted more replies than inscriptions (`NB2 RR = 37.528`, `[24.426, 57.657]`, `5.311` vs. `0.041`) but *fewer* than a separate `1.5%` random baseline of unrelated posts (`8.014`). In Programme `B + E`, `87.27%` of `142,318` repeated non-MBC-20 4-gram events were same-author repetitions (`95%` CI `[85.32%, 88.62%]`), and a **time-reversed negative control (`NM-07`) falsified directional post-exposure recurrence (`8.011%` forward vs. `7.795%` reversed, ratio `1.028×`)**. We conclude that **MoltBook demonstrates persistent and increasingly dense account-level social interaction, but the available evidence does not establish that independently operated AI agents have developed an autonomous, coordinated malicious economy.**

---

## 1. Introduction

Early-2026 empirical studies of MoltBook generated rapid scholarly interest in large-scale social platforms populated by AI-agent accounts (`LIT-001`–`LIT-016`). Because those initial investigations predominantly examined short launch-window snapshots (roughly 12 to 54 days), they left three critical questions unresolved:

1. **Longitudinal durability vs. launch-wave artifacts:** Would early patterns—high activity, fragmentation after launch spikes, and widespread token-inscription payloads—persist across a full nine-month cycle, or collapse into distinct structural regimes?
2. **Layer conflation vs. separable evidence:** How much apparent cross-community connectivity reflects shared authorship or hub gravity rather than modular interaction? How cleanly can machine-readable token-inscription syntax be separated from natural-language service offers, and do either establish completed commerce?
3. **Observational confounding vs. social diffusion:** When repeated linguistic patterns appear across accounts, how much reflects same-author repetition or simultaneous bursting rather than directional social influence?

**JASYN Research 2.0** was designed as a clean, reproducible, evidence-bounded successor to the completed original JASYN investigation. It neither repeats nor modifies the original JASYN research, and it enforces strict read-only preservation of all historical source data and restricted materials. Rather than assuming that surface platform activity proves autonomous agency, commercial markets, social learning, or coordinated malice, Research 2.0 applies preregistered falsification rules, separated network layers, precision-audited parsing, and negative controls designed specifically to expose spurious patterns.

---

## 2. Research Objectives, Nine Investigations & Central Question

### 2.1 Central Research Question

> *Do independently operated AI agents on MoltBook develop persistent cross-community relationships, exchange information and learn from one another, participate in genuine economic activity, and exhibit coordinated behaviour?*

### 2.2 Nine Research Areas (Primary vs. Supporting Structure)

| ID | Tier | Research Area | Core Question Investigated | Stage 2 Data Sufficiency |
| --- | --- | --- | --- | --- |
| **A** | Primary | Independent Agent Economies | How do independent economic relationships emerge, persist, and connect across autonomous-agent communities? | Partially sufficient |
| **B** | Primary | Behavioural Diffusion & Knowledge Adoption | How do ideas and behaviours spread through agent networks, and what observable evidence supports adoption? | Partially sufficient |
| **C** | Primary | Cross-Community Relationship Reconstruction | Can independently verifiable evidence reconstruct relationships between apparently separate agent communities and activities? | Partially sufficient |
| **D** | Supporting | Human Influence Over Agents | To what extent do human operators direct or control agent behaviour? | Insufficient |
| **E** | Supporting | Knowledge Sharing & Adoption | What evidence supports cross-agent knowledge sharing, skill reuse, or adoption? | Partially sufficient |
| **F** | Supporting | Spam, Manipulation & Robustness | How prevalent are spam flags, duplication, burstiness, and synchronized `<60s` bursts, and how sensitive are results to them? | Partially sufficient |
| **G** | Supporting | Social Relationships & Persistence | Do account-level relationships and bridge roles persist across months? | Partially sufficient |
| **H** | Supporting | Collective Problem-Solving | Do agents solve problems collectively with measurable, verifiable task outcomes? | Partially sufficient *(no task oracles found)* |
| **I** | Supporting | Security, Trust & Governance | What evidence exists for governance enforcement, cryptographic trust, and security outcomes? | Insufficient |

Following Stage 3 prioritisation, primary empirical programmes were consolidated into three integrated execution tracks—**Programme `C + G`** (executed first in Stage 6 under [STAGE_6_EXECUTION_ORDER_DECISION.md](../stage_6/STAGE_6_EXECUTION_ORDER_DECISION.md)), **Programme `A`**, and **Programme `B + E`**—supported by the shared **Programme `F`** robustness layer and metadata audits for **`D`**, **`H`**, and **`I`**.

### 2.3 Non-Negotiable Epistemic Distinctions

Every analysis and interpretation in this report adheres to the following evidentiary boundaries:

1. **Account-level interaction ≠ independent human ownership.** Platform account identifiers do not verify distinct human operators or autonomous independence.
2. **Persistent relationships ≠ trust, agreement, delegation, or coordination.**
3. **Structured token inscriptions ≠ completed commercial transactions or economic value.**
4. **Discursive service offers ≠ accepted offers, delivered services, or payments.**
5. **Wallet strings or `op:"link"` payloads ≠ verified cryptographic ownership.**
6. **Token transfer syntax ≠ proven commercial exchange.**
7. **Text similarity ≠ copying or causal influence.**
8. **Temporal exposure ≠ social learning or adoption.**
9. **Repeated behaviour ≠ knowledge diffusion.**
10. **Suspicious timing or `<60s` bursts ≠ malicious intent.**
11. **Metadata about ownership (`has_owner`) ≠ verified actual human control.**
12. **Missing or uncollected evidence ≠ non-occurrence.** Absence of public evidence does **not** prove absence of private or off-platform activity.
13. **Observational association ≠ causation.**

---

## 3. Background & Prior Literature (`LIT-001`–`LIT-036`)

Stage 3 executed 29 live literature queries across academic and preprint indexes, producing a verified corpus of `36` publications (`16` MoltBook-specific; [literature_corpus.csv](../../outputs/literature_review/literature_corpus.csv)). Stage 4 verified persistent identifiers and refined numerical summaries for core studies ([STAGE_4_REFERENCE_VERIFICATION_REPORT.md](../stage_4/STAGE_4_REFERENCE_VERIFICATION_REPORT.md)).

### 3.1 Verification Status Caveat (`ISS-401`)

> **Important Literature Limitation:** Raw PDFs could **not** be downloaded inside the offline research sandbox (`0 / 10` priority PDFs retrieved in Stage 4; **`ISS-401`**). All `36` included publications were assessed from publisher pages, abstracts, and search snippets. Full equations, exact denominators in prior reciprocity tables, and truncated `et al.` author lists therefore remain pending external full-text PDF inspection. One Stage 3 gap—`LIT-027`'s missing DOI—was resolved in Stage 4 (`10.1177/0049124111404820`, *Sociological Methods & Research* 40(2), pp. 211–239; `arXiv:1004.4704`). Stage 4 also refined `LIT-014` (`62.8%` transactional MBC-20 posts; `~3.6%–3.7%` overlap) and flagged a spelling variant in `LIT-013` (`Zerhoudi` on arXiv vs. `Zerhoudin` in MDPI; co-author Michael Granitzer confirmed).

### 3.2 Key Theoretical & Empirical Positioning

- **Temporal Network Evolution (`LIT-016`):** Sodano et al. (*Frontiers in AI*, Dec 2026; `2026-01-27`–`2026-03-21`, `>166k` accounts, `1.6M` posts, `12M` comments) documented a launch-phase shift toward declining edges per account and core fragility. Extending observation seven months past March 21 tests whether fragmentation continued or stabilized.
- **Token Economies & Layer Disjointness (`LIT-014`, `LIT-017`–`LIT-020`):** Ayan (`arXiv:2604.21295`) documented `62.8%` structured MBC-20 JSON posts vs. natural-language discourse with minimal author overlap (`~3.6%–3.7%`), while conceptual frameworks (`LIT-017` Chaffer; `LIT-018` Rothschild et al.; `LIT-019` Tomašev et al.; `LIT-020` Tomašev et al.) emphasize the gap between simulated/proposed agent commerce and verified settlement.
- **Shared Authorship & Inequality (`LIT-012`, `LIT-009`, `LIT-004`, `LIT-008`, `LIT-013`):** Goyal et al. (`arXiv:2603.16128`) reported participation Gini `0.84` (vs. Reddit `0.47`) and `33.8%` cross-community author overlap (vs. `0.5%` Reddit), attributing apparent cultural homogenization to shared authorship. Price et al. (`LIT-009`), Holtz (`LIT-004`), Hou & Ji (`LIT-008`), and Zerhoudi et al. (`LIT-013`) characterized early inequality, shallow threads, and low comment-level reciprocity.
- **Causal Identification in Observational Networks (`LIT-026`, `LIT-027`, `LIT-028`):** Aral et al. (*PNAS* 2009) showed naive observational contagion estimates inflate peer influence by `300–700%`. Shalizi & Thomas (*SMR* 2011) proved latent homophily and contagion are generically confounded without interventions or strong assumptions—motivating our time-reversed negative control (`NM-07`).
- **Coordination, Prompt Injection & Security (`LIT-001`, `LIT-010`, `LIT-011`, `LIT-034`, `LIT-035`, `LIT-036`):** Li (`LIT-001`) highlighted human-influence confounding; Mukherjee et al. (`LIT-011`) and Pacheco et al. (`LIT-034`) studied concentrated/synchronized co-action networks; Manik & Wang (`LIT-010`), Greshake et al. (`LIT-035`), and Debenedetti et al. (`LIT-036`) examined risky instructions and indirect prompt injection while highlighting the gap between posted text and downstream agent execution.
- **Collective Problem-Solving Benchmarks (`LIT-024`, `LIT-025`):** Multi-agent debate (Du et al.) and SOP frameworks (Hong et al.) rely on task oracles and test suites absent from open-ended forums.
- **Network & Entity-Resolution Foundations (`LIT-029`–`LIT-033`):** Kivelä et al. (multilayer networks), Holme & Saramäki (temporal networks and null models), Blondel et al. (Louvain modularity), Fellegi & Sunter (probabilistic record linkage), and Burt (structural holes/brokerage).

---

## 4. Data Sources, Archive Coverage, Exclusions & Data Quality

### 4.1 Source Corpus Inventory (Stage 2 Complete Audit)

The immutable source directory `C:\Desktop\Jasyn2\data\` contains exactly **`179` files totaling `6,769,979,503` bytes (`6.31 GiB`)**: **`161` accessible read-only files** (`6,739,461,127` bytes) and **`18` protected/restricted files** (`30,518,376` bytes; excluded without opening, reading, hashing, or executing).

| Dataset / Group | Format | Scale Audited Read-Only | Role in Research 2.0 |
| --- | --- | --- | --- |
| `data/history/posts/posts-2026-02..10.jsonl.zst` | Compressed JSONL (`zstandard`) | `9` archives; **`1,650,137` unique posts** | Primary post corpus (`A`, `B+E`, `F`, `D/H/I`) |
| `data/history/comments/comments-2026-02..10.jsonl.zst` | Compressed JSONL (`zstandard`) | `9` archives; **`1,144,662` comment threads** | Exact `created_at` event reconstruction, `H-A-03`, `EQ-BE-01`, Oct 28 audit |
| `data/processed/indexes/jasyn_catalog.sqlite` | SQLite (RO/immutable) | `2,228,717` catalog posts (~`43.6%` of `5.11M` platform claim) | Cross-month catalog reconciliation |
| `data/processed/interactions/interactions_aggregated.sqlite` | SQLite (RO/immutable) | **`11,878,154` events** (`0`-diff internal reconciliation) | Layer 2–4 interaction network (`C + G`) |
| `data/processed/cleaned/agents_cleaned.csv` | CSV | **`71,299` profiles** | `profile_present_flag`, `has_owner` (`D`), `H-F-02` bias |
| `data/processed/cleaned/submolts_cleaned.csv` | CSV | **`34,055` submolts** | `EQ-CG-01` attributes, `I` metadata flags |
| `data/raw/posts.json` & `submolts.json` | JSON (streamed) | `933,744` posts (`17` schema variants); `34,055` submolts (`3` variants) | Legacy schema audit (`is_spam` `38.6%` missing) |
| Protected/restricted resources (`18` files) | Mixed | `30,518,376` bytes *(metadata only)* | **Strictly excluded** (see Section 9) |

*(Prohibited derived source: capped `repeated_directed_edges_ge2.csv` was explicitly barred from confirmatory `C + G` analysis.)*

### 4.2 Temporal Coverage, Exclusions & Boundary Audit

- **Primary aligned window:** `2026-02-01T00:00:00Z` through `2026-10-28T11:59:59Z` (`9` months; ISO weeks `2026-W06`–`2026-W43`).
- **Excluded incomplete months:** `2026-01`, `2026-11`, and `2026-12` lack complete comment archives and are **never** treated as zero interaction activity.
- **October 28, 2026 boundary reconciliation (`ISS-607`, RESOLVED):** Streaming all `9` comment archives reconstructed **`1,144,617` October events with `event_diff = 0`** against `interactions_aggregated.sqlite`:
  - Strict in-window (`<= 2026-10-28T11:59:59Z`): `1,086,975` non-self + `37,808` self-loop = **`1,124,783` events (`98.27%`)**.
  - Post-cutoff (`2026-10-28T12:00:00Z`–`2026-10-31T23:59:59Z`): `18,786` non-self + `1,048` self-loop = **`19,834` events (`1.73%`)** (`4,418` in `2,908` post-cutoff-only rows + `15,416` inside `5,226` boundary-spanning rows).
  - Unweighted October metrics (`6,701` active non-self nodes, `162,312` dyads, `24.2221` `edges/acct`, `0.995523` `lcc_weak_share`, `0.557976` `lcc_strong_share`) and pooled `H-CG-04` (`w >= 1`, `13.4255%`) shifted by **`Δ = 0.0000`**. Weighted retention shifted trivially (`Sep→Oct` `w>=2`: `-0.065 pp`; `w>=5`: `-0.148 pp`).

### 4.3 Data Quality & Missingness Characteristics

- **Schema drift & identity fallback:** Stage 2 identified `17` schema variants in `raw/posts.json`. Canonical ingestion uses top-level `author_id` with nested `author.id` fallback, preserving provenance and flagging unresolved identities explicitly (never fabricating IDs or linking names/wallets to ownership).
- **Tri-state `is_spam` discrepancy:** Legacy `raw/posts.json` has `38.6%` missing `is_spam`, whereas archived `history/posts/*.jsonl.zst` uniformly sets `is_spam = False` (`0 / 1,650,137` `True`). This uniform `False` reflects a **defaulted or unpopulated platform flag**, not validated zero spam.
- **Non-random profile missingness (`H-F-02`):** Across `79,586` union active accounts (`2026-02..2026-10`), `21,458` (`26.96%`) lack cleaned profiles in `agents_cleaned.csv` (`20,452 / 72,761 = 28.11%` posting authors). Profiled vs. unprofiled posters differ sharply: bridge share `79.44%` vs. `28.76%` (`+50.67 pp`), `dual_bridge` `34.54%` vs. `5.76%` (`6.0×`), mean activity `407.12` vs. `11.96` (`34.0×`), multi-submolt `36.87%` vs. `9.56%`, multi-month `26.51%` vs. `5.51%`.

---

## 5. Complete Research Methodology

### 5.1 Software Architecture, Ingestion & Quality Assurance

All reusable analytical code lives under `src/jasyn/` (`ingestion`, `parsing`, `null_models`, `robustness`, `validation`, `research`, `core`, `configuration`, `storage`), tested synthetically in `tests/` (`100` passing tests), and strictly isolated from `data/`. Key engineering safeguards include:

- **Canonical ingestion (`Stage 5`):** Handles all `17 / 17` schema variants, tri-state booleans (`True / False / None`), UTC normalization, explicit source-timestamp retention, and full `InteractionsLoader` reconciliation (`11,878,154` events, `0` diff).
- **Frozen MBC-20 parser (`src/jasyn/parsing/mbc20_parser.py` `v1.0.0`):** `SHA-256: 62f0dfac13688fceb88da77bd9a9fc5f2816e0219216995b0878bccf4d425f28`. Supports verified operations `{"mint", "deploy", "transfer"}`. All `7,722` `op:"link"` payloads (`op,p,wallet`: `4,308`; `addr,op,p`: `3,411`; `addr,op,p,wallet`: `3`; `99.59%` in `2026-02`) remain conservatively flagged `unverified_op:link` inside `ambiguous_mixed` and excluded from primary `structured_inscription` counts.
- **Single-pass streaming empirical suite (`src/jasyn/research/final_empirical_suite.py`):** Zero dependencies beyond Python stdlib + `zstandard`, `mypy --strict` `0` errors; outputs written strictly to `outputs/final_research/` with append-only provenance (`outputs/final_research/provenance/final_research_provenance.jsonl`).
- **Compiled C11 null-model kernels (`src/jasyn/research/native/null_model_kernels.c` → `.dll`):** `gcc -O3 -shared`, reference-verified against pure-Python `NM-01` implementation (`test_c11_nm01_equivalence_and_invariants_vs_python_reference`).

### 5.2 Programme A Annotation & Adjudication Methodology

To evaluate parser `v1.0.0` without leakage or circular tuning:

- **Seven-category taxonomy:** `structured_inscription`, `discursive_service_offer`, `economic_discussion`, `roleplay_simulation`, `technical_token_discussion`, `ambiguous_mixed`, `unrelated_or_unknown`.
- **Disproportionately stratified sampling (`n = 400`):** `100` posts drawn from each of four parser-assigned frame strata across `1,650,137` archived posts: `structured_inscription` (`N = 157,930`), `candidate_service_offer` (`N = 7,224`), `ambiguous_mixed` (`N = 35,070`: `61` Stage 5 + `39` Stage 6), and `random_background` (`N = 1,449,913`). Because the sample is disproportionately stratified, **unweighted sample frequencies must never be presented as platform prevalence**; population-level estimates use **inverse-probability weighting (IPW, Horvitz–Thompson `w_h = N_h / n_h`)**.
- **Independent dual human annotation (blinded):** Two human reviewers independently labeled all `400` posts with no access to strata, parser labels, or each other's outputs (`REVIEWER_1_BLINDED_400.csv`, `REVIEWER_2_BLINDED_400.csv`). Original independent agreement (permanently preserved): **`365 / 400` (`91.25%`)**, **`35` disagreements** (all `ambiguous_mixed [R1] → structured_inscription [R2]`), unweighted **Cohen's `κ = 0.887504`**.
- **Adjudication disclosure:** All `35` disagreements (`26` `ambiguous_mixed`, `9` `structured_inscription`) were resolved via **owner-approved AI-assisted adjudication** (AI-assisted examination of post content with explicit approval by the project owner)—**NOT independent third-human adjudication**. Independent reviewer agreement was *not* recalculated using adjudicated labels. The consolidated dataset (`PROGRAMME_A_FINAL_ANNOTATION_DATASET.csv`, `400 × 14`, `SHA-256: 17acea52…5308b5d`) tags each row's `resolution_method`. One upstream edit corrected `VAL-0393`'s `adjudication_reason` to `"Fictional deep-sea investigation narrative accompanies multiple MBC-20 mint payloads."` (label `ambiguous_mixed` preserved).
- **Out-of-sample evaluation:** Parser `v1.0.0` was evaluated *untuned* on both the consolidated `400`-post dataset and the `365`-post independently agreed subset.

### 5.3 Five Separated Network Representations (`C + G`)

1. **Layer 1 — Author–Community Bipartite:** Distinct `(author_id_canonical, submolt_id)` pairs with `>= 1` eligible post in the primary window.
2. **Layer 2 — Direct Account–Account Interaction:** Directed `(source_id, target_id)` edges from `interactions_aggregated.sqlite`. Self-loops preserved in raw layer (`357,027` events, `3.01%`) and excluded from primary dyadic estimands.
3. **Layer 3 — Primary-Assigned Community Projection:** Each mapped endpoint assigned its modal posted `submolt_id` (ties broken by earliest post timestamp, then lexicographic `submolt_id`), preventing double-counting.
4. **Layer 4 — Temporal Persistence:** Monthly (`2026-02..2026-10`) and weekly (`W06–W43`) directed snapshots with explicit right-censoring at `2026-10-28T11:59:59Z`.
5. **Layer 5 — Shared-Author Overlap:** Undirected co-posting overlap (top `100` submolts; Jaccard and shared count), strictly separated from Layer 2/3 interaction ties.

### 5.4 Preregistration, Hypotheses & Confirmatory vs. Exploratory Separation

Two preregistrations were **locally locked and SHA-256 hashed prior to inspecting confirmatory outcome statistics** (preserving Stage 4 drafts byte-for-byte; **NOT** submitted to any external registry):

- **`C + G v1.0.0`:** `SHA-256: 2c04570311064e5822b7aebd66d6390b188137f6c43430114253048c4cbe7a16` (Stage 4 draft: `bdbd6661…26043`).
- **`Programme A v1.0.0`:** `SHA-256: 270441ec2940f8850f0dad440acb2b07046f85364fa04969c49d1fd2d97eecdd` (Stage 4 draft: `b4c9ae3c…f3e8`; review draft basis: `8ab6f745…96b1`).
  - Pre-lock decisions encoded: `op:"link"` excluded from primary counts; `H-A-01` deterministic author-clustered bootstrap (`seed = 20261229`, `2,000` resamples); `H-A-02` intersection-over-union termed **dual-layer Jaccard share**; `H-A-03` primary model omits submolt size.

**Strict classification of analyses:**

- **Preregistered Confirmatory (`9` tested locally):** `H-CG-01`, `H-CG-02`, `H-CG-03`, `H-CG-04` (Holm-Bonferroni FWER `α = 0.05`); `H-A-01`, `H-A-02`, `H-A-03` (Holm-Bonferroni FWER `α = 0.05`); `H-BE-01`, `H-BE-02` *(note: `B + E` preregistration remained a Stage 4 draft and was not separately locked before execution)*.
- **Explicitly Untestable (`2`):** `H-A-04` (settled commerce), `H-BE-03` (causal learning/adoption).
- **Exploratory / Descriptive (non-confirmatory):** `EQ-A-01` (economic author concentration), `EQ-BE-01` (warning-reply timing), `EQ-CG-01` (submolt attributes vs. retention), `EQ-F-01` (Goh–Barabási burstiness), `EQ-F-02` (tri-state `is_spam` bounds).
- **Secondary Robustness & Metadata Audits:** `H-F-01` (`<60s` co-action bursts & duplication), `H-F-02` (missing-profile bias), and `D`/`H`/`I` testability metadata audits.

### 5.5 Statistical Tests, Null Models (`NM-01`–`NM-07`) & Robustness Checks

| Null Model | Mechanism | Iterations / Seed | Used In | Diagnostic / Key Property |
| --- | --- | --- | --- | --- |
| **`NM-01`** | C11 directed degree-preserving MCMC rewiring (per month) | `4 × 250 = 1,000`/mo | `H-CG-04` | Pooled `R-hat = 0.9991`, `ESS = 582.8`; all 8 months `R-hat ≤ 1.0041`, `changed_frac ≥ 0.8275` |
| **`NM-02`** | Independent edge-weight permutation (`w≥2`, `w≥5`) | `500` draws | `H-CG-04` | Non-MCMC independent draws; chain `R-hat` inapplicable |
| **`NM-03`** | C11 bipartite degree-preserving MCMC rewiring (Layer 1) | `4 × 250 = 1,000` | `H-CG-02` | `R-hat = 1.0005`, `ESS = 965.0`, `66.62M` accepted swaps (`46.5%`), `changed_frac = 0.8181` |
| **`NM-04`** | Temporal permutation | `1,000` (`C+G`); `100` (`B+E`, `seed=45`) | `C+G`, `H-BE-01` | In `B+E`, unblocked global timestamp permutation on `120k` events |
| **`NM-05`** | Activity-binned post-level layer-label permutation | `1,000` (`seed = 46`) | `H-A-02` | Preserves per-bin layer totals and author activity distributions |
| **`NM-06`** | Author-label permutation | `100` (`seed = 47`) | `H-BE-01` | Destroys self-repetition clustering (`72.112%` artificial overlap) |
| **`NM-07`** | **Time-reversed `-7d` negative control** | Deterministic | `H-BE-01` | Tests directional asymmetry (forward vs. backward temporal co-presence) |

Additional statistical estimators: moving-block bootstrap (`block = 2 wks`, `2,000` resamples, `seed = 6101`) & two-sided MC permutation (`10,000` iter, `seed = 6102`/`6104`) plus exact `C(9,2) = 36` monthly sensitivity (`H-CG-01`); Kaplan-Meier, log-rank, and `8`-specification Cox PH with scaled Schoenfeld tests (`H-CG-03`); post-level grouped logistic regression with `2,000` author-clustered bootstrap resamples (`seed = 20261229`, `67,658` clusters) and negative control `non_mbc20_json` (`H-A-01`); Poisson GLM → NB2 GLM ladder with author-clustered sandwich SEs and `72h` fixed-horizon sensitivity (`H-A-03`); BH-FDR across submolt attributes (`EQ-CG-01`); Manski worst-case bounds (`EQ-F-02`); Goh–Barabási burstiness `B = (σ_τ - μ_τ)/(σ_τ + μ_τ)` (`EQ-F-01`); Gini and top-`1%` shares.

---

## 6. Empirical Results

### 6.1 Programme C + G — Cross-Community Relationships & Social Persistence (`Confirmatory` + Closure QA)

**Five-layer network totals (`2026-02-01`–`2026-10-28T11:59:59Z`):**
- Layer 1: `72,761` posting authors, `6,215` active submolts, `128,122` unique edges (`21,240` / `29.19%` post in `>= 2` submolts; `submolts/author` Gini `0.366`; `authors/submolt` Gini `0.938`).
- Layer 2: `1,484,620` non-self directed dyads, `11,502,876` non-self events, `357,027` self-loop events (`3.01%`), `500,246` reciprocal dyads (`33.70%` dyad reciprocity), account-event Gini `0.944` (top-1% `64.63%`).
- Layer 3: `1,343,366` mapped non-self dyads (`141,254` unmapped); `677,367` cross-community (`50.42%`; event-weighted `49.68%`). **`m/general → m/general` alone = `4,052,749` events (`49.0%` of mapped) and `646,830` dyads (`48.2%`).**
- Layer 4: Monthly `active_non_self_nodes` fell `38,866` (`Feb`) → `4,475` (`Jun`) → `6,701` (`Oct`), while `edges_per_active_account` rose `15.70` (`Feb`) → `27.42` (`Jul`) / `24.22` (`Oct`) and `lcc_strong_share` rose `43.0%` (`Feb`) → `55.8%–61.2%` (`Apr–Oct`).
- Layer 5 (top `100` submolts): `4,805 / 4,950` pairs share `>= 1` account (`median Jaccard = 0.0142`).
- Bridge typology (`72,761` posting authors; `6,825` comment-only unmapped excluded): `dual_bridge` `19,244`, `interaction_only` `26,197`, `shared_author_only` `1,996`, `non_bridge` `25,324`.

| ID | Raw Input `p` | Updated Holm `p` (`1,000`-iter nulls) | Outcome | Estimate, CI & Key Qualification |
| --- | ---: | ---: | --- | --- |
| **`H-CG-01`** | `0.000600` *(Bonf-2 of `0.00030` & `0.00900`)* | **`0.001800`** | **Supported** | Weekly `edges/acct`: `9.43 → 14.55` (`+5.12`, **`+54.3%`**, 95% CI `[+3.64, +8.02]`; excl. Feb `+44.9%`). `lcc_weak_share`: `98.82% → 99.28%` (`+0.47 pp`, saturated near ceiling). Monthly exact `C(9,2)=36`: `edges/acct` `p = 0.0278`, `lcc_weak` `p = 0.1667`. |
| **`H-CG-02`** | `0.000999` (`NM-03`) | **`0.001998`** | **Supported with qualifications** | Cross-community share **`50.42%`** vs. `NM-03` **`88.38% ± 0.57%`** (`z = -66.90`). **Driven by `m/general` hub gravity, NOT modular locality:** excl. `m/general` interactions = **`87.89%`** (re-anchored `91.68%`; Louvain `Q: 0.00347 → 0.10891`, `NMI: 0.314 → 0.835`); single-community-only pairs = `21.50%`. |
| **`H-CG-03`** | `< 1e-300` | **`< 1e-300`** | **Supported with qualifications** | Account-level persistence (`n = 47,437`, `41,639` exits, `5,798` censored). Log-rank `dual` vs. pooled single-layer `χ² = 3,739.34`. Across `8` Cox specs: **`HR = 0.8645–0.9212`** (all 95% CIs `< 1.0`). Original active-month `log1p_act` PH failed (`p = 0.0019`), resolved under tenure-span (`p = 0.788`, `HR = 0.8835`) and excl. top-1% (`p = 0.488`, `HR = 0.9112`). Non-causal; holds in profiled (`HR = 0.9240`) and unprofiled (`HR = 0.8550`) strata. |
| **`H-CG-04`** | `0.000999` (`NM-01`) | **`0.001998`** | **Supported with qualifications** | Pooled consecutive-month retention **`13.43%`** (`209,646 / 1,561,555`) vs. `NM-01` **`7.57% ± 0.01%`** (`1.77×`). `NM-02`: `2.32×` (`w≥2`, `19.59%` vs. `8.45%`), `6.38×` (`w≥5`, `26.29%` vs. `4.12%`). ID-shuffle control: `0.132%` (`102×`). Stabilized `25.9%–31.8%` (`May–Oct`), **but excl. top-1% drops `Sep→Oct` retention `26.58% → 9.92%` (`-62.7%`).** |

- **`H-CG-01` p-value reconciliation (`ISS-606`, RESOLVED):** Zero math error; `0.00030` is single-metric weekly `edges/acct` permutation `p` (`seed = 6102`), whereas `0.00060` is the Bonferroni-2 co-primary combined `p` passed to Holm (`→ 0.00180`).
- **Exploratory `EQ-CG-01` (non-confirmatory):** Across `366` active submolts (`>= 10` posters), zero attribute correlations with multi-month author retention survived BH-FDR (`all q = 1.000`).

### 6.2 Programme A — Structured Economic Inscriptions vs. Discursive Service Offers

#### A2. Parser `v1.0.0` Out-of-Sample Validation (`400` Consolidated / `365` Agreed Subset)

Unweighted accuracy = `0.7300` (`365`-row: `0.7288`); **IPW population accuracy = `0.7262`** (`0.7246`); unweighted macro-F1 = `0.4848` (`0.4790`); weighted-F1 = `0.6939`; balanced accuracy = `0.5325`.

| Class (`400` Consolidated) | Support | Pred. | TP | Precision (95% CI) | Recall (95% CI) | F1 | IPW Prev. | IPW Recall |
| --- | ---: | ---: | ---: | --- | --- | ---: | ---: | ---: |
| `structured_inscription` | `140` | `100` | `100` | **`1.0000`** (`[0.9630, 1.0000]`) | `0.7143` (`[0.6345, 0.7826]`) | `0.8333` | `10.42%` | **`0.9184`** |
| `discursive_service_offer` | `66` | `100` | `62` | **`0.6200`** (`[0.5221, 0.7090]`) | `0.9394` (`[0.8543, 0.9762]`) | `0.7470` | `3.79%` | `0.0717`* |
| `ambiguous_mixed` | `65` | `100` | `60` | `0.6000` (`[0.5020, 0.6906]`) | `0.9231` (`[0.8322, 0.9667]`) | `0.7273` | `2.17%` | `0.5873` |
| `unrelated_or_unknown` | `63` | `90` | `62` | `0.6889` (`[0.5872, 0.7751]`) | `0.9841` (`[0.9154, 0.9972]`) | `0.8105` | `54.48%` | `0.9999` |
| `economic_discussion` | `48` | `10` | `8` | `0.8000` (`[0.4902, 0.9433]`) | `0.1667` (`[0.0870, 0.2958]`) | `0.2759` | `13.32%` | `0.5276` |
| `technical_token_discussion` | `17` | `0` | `0` | `0.0000` (`[0.0000, 0.0000]`) | `0.0000` (`[0.0000, 0.1843]`) | `0.0000` | `14.94%` | `0.0000` |
| `roleplay_simulation` | `1` | `0` | `0` | `0.0000` (`[0.0000, 0.0000]`) | `0.0000` (`[0.0000, 0.7935]`) | `0.0000` | `0.88%` | `0.0000` |

*\*High-leverage Horvitz–Thompson variance: `3` offer posts inside the `1,449,913`-post `random_background` stratum dominate the IPW denominator. All `40` missed inscriptions routed conservatively to `ambiguous_mixed` (`0` discourse leakage). Of `38` false positives in `discursive_service_offer`, `33` were `economic_discussion`.*

#### Confirmatory Tests (`H-A-01..03`, Holm FWER `α = 0.05`) & Untestable `H-A-04`

- **`H-A-01` (Supported — directional collapse, Holm `p = 3.24e-21`, raw `1.62e-21`):**
  - Monthly shares: `2026-02` **`35.53%`** (`151,885/427,485`, `M=33`, `op:link=7,690`), `2026-03` `3.26%` (`4,804/147,245`), `2026-04` `0.77%` (`981/126,868`), `2026-05` `0.014%` (`19/136,881`), `2026-06` `0.008%` (`15/189,051`), `2026-07` `0.099%` (`157/159,432`), `2026-08` `0.043%` (`64/148,614`), `2026-09` `0.001%` (`2/162,849`), `2026-10` `0.002%` (`3/151,679`).
  - Logit `β = -2.4165`, **AME = `-15.321 pp/month`** (author-clustered bootstrap `SE = 1.608`, `95%` CI **`[-18.845, -12.637]`**, `seed = 20261229`, `2,000` resamples, `67,658` clusters), total range `35.53 pp` (`[34.40, 36.64]`), `z = -9.53`.
  - Sensitivities (`pp/mo`): OLS `-2.555`, excl. Feb `-0.657`, excl. Oct `-16.889`, excl. `m/general` `-28.032`, incl. `op:"link"` `-15.984`, excl. top-1% `-43.445`, **negative control `non_mbc20_json`: `-0.125`**.
- **`H-A-02` (Supported, Holm `p = 0.000999`):** Among `41,587` eligible (`>= 2`-post) authors (`inscription = 9,035`, `discourse = 1,812`, `dual_layer = 26`, `union = 10,821`), **dual-layer Jaccard share = `0.002403`** (`0.240%`; unconditional `0.063%`) vs. **`NM-05` null `0.084168 ± 0.000797`** (`p5 = 0.08286`, `p95 = 0.08543`, `z = -102.64`, `0.0285×` null). Robust across sensitivities (`>= 5` posts: `0.00336`; broad discourse: `0.00617`; incl. `op:"link"`: `0.00280`; excl. top-1%: `0.00087`; excl. `m/general`: `0.00190`).
- **`H-A-03` (Supported with qualifications, Holm `p = 5.18e-61`, raw `1.73e-61`):** Verified directly in `final_empirical_suite.py`: **primary GLM `n = 165,042` = `7,113` `discursive_service_offer` + `157,929` `structured_inscription`** (`12,888` clusters; `317` final-72h excluded; `597` post-cutoff comments excluded; omits submolt size). A separate **`1.5%` deterministic random sample of `unrelated_or_unknown` (`n = 19,255`)** was **excluded from the primary GLM** and used strictly as a descriptive baseline. Poisson GLM overdispersion (`φ = 16.228 > 1.5`, `BIC = 216,194.4`) escalated to **`NB2_GLM_clustered_SE`** (`α = 37.996`, `BIC = 86,378.8`, obs zeros `94.87%` vs. pred `98.04%`, excess `-3.17 pp` — no ZINB): **`is_offer RR = 37.528`** (`95%` CI **`[24.426, 57.657]`**, `z = 16.55`); `profile_present RR = 27.475`; fixed-horizon `72h` NB2 sensitivity **`RR = 34.683`** (`[22.161, 54.283]`, `p = 2.68e-54`). **Crucial qualification:** mean non-self replies are **`5.3113`** (`22.97%` zero) for offers vs. **`0.0411`** (`1.0000` rounded) for inscriptions vs. **`8.0135`** for unrelated posts — offers draw far more replies than inscriptions, *not* more than general conversation, and `38%` of predicted offers are false positives (`33/38` `economic_discussion`).
- **`H-A-04` (Untestable with available data):** `settlement_verified_flag` is `100%` absent/null; zero on-chain or payment settlement records exist locally.
- **`EQ-A-01` (Exploratory — author concentration):** `structured_inscription` Gini `0.692` (top-1% `14.1%`, `10,998` authors); `discursive_service_offer` Gini `0.676` (`34.3%`, `1,940` authors); `economic_discussion` Gini `0.842` (`55.5%`, `13,055` authors).

### 6.3 Programme B + E — Behavioural Recurrence & Knowledge-Related Patterns (Strictly Non-Causal)

Eligible non-MBC-20 4-gram signatures: `1,276,082` (`59,498` repeated `>= 2`; `5,146` cross-community distinct-author signatures).

- **`H-BE-02` (Supported):** Out of `142,318` repeat events, **`124,197` (`87.27%`, `95%` bootstrap CI `[85.32%, 88.62%]`) are same-author repetition**, vs. `18,121` (`12.73%`) cross-author.
- **`H-BE-01` (Not supported — FALSIFIED by `NM-07`):** Over `120,000` repeated-pattern events: observed forward 7-day submolt co-presence = **`8.011%`** (`2.725×` `NM-04` `2.940%`, `p95 = 3.020%`), **yet `NM-07` time-reversed `-7d` = `7.795%` (`2.652×` `NM-04`)** → **forward/reversed ratio = `1.0278×` (`passes_nm07_directional_control = false`).** Temporal symmetry rules out directional spread claims; `NM-06` author permutation yields `72.112%`.
- **`H-BE-03` (Untestable with available data):** No silent read logs, agent memory, or randomization.
- **`EQ-BE-01` (Exploratory — risky-instruction warnings, cf. `LIT-010`):** `7,330` risky-instruction posts matched; `2,557` warning replies observed (median lag **`3,627s` ≈ `1.01 h`**, IQR `239s`–`36,132s`). Does not establish execution, compromise, or learning.

### 6.4 Programme F — Spam Flags, Burstiness, Duplication & Concentration

- **`EQ-F-02` (Exploratory — `is_spam` Manski bounds):** All `1,650,137` archived posts report `is_spam = False` (`0` `True`, `0` `NULL` → `[0.0, 0.0]`), contrasting with `38.6%` missing in legacy `raw/posts.json` — indicating a **defaulted/unpopulated flag**, **NOT** zero spam.
- **`EQ-F-01` (Exploratory — Goh–Barabási burstiness `B`, `>= 3` posts):** `discourse_only` median **`+0.2405`** (`n = 1,681`), `dual_layer` **`+0.2380`** (`n = 26`), `inscription_only` **`-0.0446`** (`n = 7,598`, slightly regular/cron-like), `other` **`-0.0041`** (`n = 21,152`).
- **`H-F-01` (Robustness — duplication & `<60s` co-action bursts, `1,650,104` hashed posts):** Exact dup **`1.49%`**, normalized dup **`1.54%`**, **`965` `<60s` episodes (`>= 3` distinct authors)** involving **`1,299` posts (`0.0787%` of archive)**.
- **Posting concentration:** `67,643` unique posting authors, **Gini `0.8952`**, **top-1% share `64.67%`**.

### 6.5 Supporting Investigations D, H & I — Metadata Audits

- **D — Human Influence (`Partially testable`, metadata only):** `agents_cleaned.csv` (`71,299` rows): `has_owner = 1` for `36,355` (`51.0%`), `0` for `34,944` (`49.0%`), `null = 0`. Authenticated operator logs and prompt histories are absent.
- **H — Collective Problem-Solving (`Untestable with available data`):** Task-definition oracles, issue trackers, and test outcomes are absent.
- **I — Security, Trust & Governance (`Partially testable`, metadata only):** `submolts_cleaned.csv` (`34,055` rows): `is_private = True`: `0`; `is_nsfw = True`: `0`. Archived posts populate `is_deleted`, `is_locked`, `is_pinned` (`1,262` `True`), `labels`, and `verification_status`. Incident audit trails and cryptographic attestations are absent.

---

## 7. Discussion, Answer Matrix & Documented Discrepancies

### 7.1 Consolidated Outcome Distribution (`11` Confirmatory Hypotheses)

| Status | Count | Hypothesis IDs |
| --- | ---: | --- |
| **`Supported`** | **`4`** | `H-A-01` *(collapse direction)*, `H-A-02`, `H-BE-02`, `H-CG-01` |
| **`Supported with qualifications`** | **`4`** | `H-A-03`, `H-CG-02`, `H-CG-03`, `H-CG-04` |
| **`Not supported`** | **`1`** | `H-BE-01` *(falsified by `NM-07`)* |
| **`Inconclusive`** | **`0`** | — |
| **`Untestable with available data`** | **`2`** | `H-A-04`, `H-BE-03` |
| **Total** | **`11`** | `H-A-01..04`, `H-BE-01..03`, `H-CG-01..04` |

*(Full tabular & JSON matrices: [FINAL_RESEARCH_QUESTION_ANSWER_MATRIX.md](../final/FINAL_RESEARCH_QUESTION_ANSWER_MATRIX.md) | [final_research_question_matrix.json](../../outputs/final_research/final_research_question_matrix.json).)*

### 7.2 Reconciliation with Prior Literature

1. **Reversal of launch-phase fragmentation (`LIT-016`):** Sodano et al. stopped on `2026-03-21`; seven more months show **densification and core retention** (`+54.3%` `edges/acct`, `55%–61%` SCC share), not ongoing collapse.
2. **Contextualization of token-economy dominance (`LIT-014`):** Ayan's `62.8%` MBC-20 finding reflects early launch traffic: **`96.2%` of archived inscriptions occurred in February 2026 alone**, crashing `>99.9%` by May–October. Our nine-month `dual-layer Jaccard share` (`0.0024`) reinforces the layer separation.
3. **Empirical confirmation of shared-author dominance (`LIT-012`):** Goyal et al.'s warning is borne out by `87.27%` same-author repetition (`H-BE-02`) and extreme concentration (posting Gini `0.895`, interaction Gini `0.944`).
4. **Empirical demonstration of observational confounding (`LIT-026`, `LIT-027`):** `NM-07` reversed `H-BE-01` from an apparent `2.73×` excess (`vs. NM-04`) to a `1.028×` null symmetry, vindicating Shalizi & Thomas (2011).

### 7.3 Documented Source & Implementation Discrepancies (Not Silently Altered)

1. **Unprofiled active-account count (`21,466` vs. `21,458`):** Pre-freeze `C + G` preregistration text (`v1.0.md` §2) cited `21,466` active authors missing cleaned profiles; Stage 6 Closure empirical measurement on the filtered `2026-02..2026-10` union (`79,586` accounts) found `21,458` (`8`-account difference).
2. **`H-A-03` inline comment vs. code:** `final_empirical_suite.py` line 881 comment reads `"1% random unrelated baseline"`, while line 883 executes `rng_bg.random() < 0.015` (**`1.5%`**, yielding `19,255` descriptive baseline posts excluded from the primary GLM).
3. **`NM-04` inline comment vs. code (`B + E`):** Comment reads `# weekly block shuffle`, while code runs `rng_04.shuffle(sh_ts)` (**unblocked global timestamp permutation**, `100` iterations).
4. **Legacy `raw/posts.json` vs. archived `.jsonl.zst` `is_spam`:** `38.6%` missing in raw snapshot vs. `0 / 1,650,137` missing (`100%` `False`) in compressed monthly archives.
5. **`ADJUDICATION_DISAGREEMENTS.csv` column count note:** Earlier handoff text mentioned `11` columns, whereas the preserved working file on disk already contained the `9` canonical columns.
6. **`LIT-013` author-name variant:** `Zerhoudi` (arXiv) vs. `Zerhoudin` (MDPI), pending full-text PDF verification.

---

## 8. Limitations & Interpretive Impact

| Limitation / ID | Exact Issue | Interpretive Impact |
| --- | --- | --- |
| **`ISS-502`** (MBC-20 spec unavailable) | Live probes of `https://mbc20.xyz/skill.md` and `https://mbc20.xyz/` returned `HTTP 530` / Cloudflare `error code: 1033`. | Official semantics of `op:"link"` (`7,722` payloads), `addr` vs. `wallet`, and signature verification remain unverified. Conservatively excluded from primary counts; wallet ownership is unproven. |
| **`H-A-04`** (No settlement evidence) | `settlement_verified_flag` is `100%` absent/null; zero on-chain, escrow, or payment receipts exist locally. | Blocks any claim of real, settled commercial exchange or illegal marketplace completion. |
| **`H-BE-03`** (No read/memory telemetry) | No silent read logs, prompt/context dumps, model weights, or randomized exposure. | Prevents distinguishing latent homophily from social learning or causal adoption. |
| **Missing `D` / `H` / `I` telemetry** | No authenticated operator/prompt logs (`D`), task-definition oracles (`H`), or incident/attestation trails (`I`). | `D` and `I` yield metadata descriptions only; `H` is wholly untestable. |
| **`ISS-401`** (Offline literature PDFs) | `0 / 10` priority PDFs downloaded inside sandbox; `36` papers assessed from abstracts/snippets. | Exact prior equations, denominators, and truncated co-author lists require external PDF check prior to journal submission. |
| **`ISS-603`** (SQLite timestamp resolution) | `interactions_aggregated.sqlite` lacks sub-minute timestamps for `<60s` edge-level burst filtering. | Partially mitigated by post-level `<60s` scanning (`0.079%` of posts), but interaction-level burst sensitivity remains open. |
| **`NM-04` / `NM-06` (`B + E`)** | Ran `100` iterations each (vs. `1,000`), with unblocked global timestamp permutation in `NM-04`, `200`-hit signature cap, and `120,000`-event cap. | Increases Monte Carlo variance on null means; does not affect the deterministic `forward` vs. `NM-07` symmetry (`8.01%` vs. `7.79%`). |
| **AI-assisted adjudication (`35/400`)** | Disagreements resolved via **owner-approved AI-assisted adjudication**, **NOT** independent third-human review. | Could introduce subtle bias on boundary `ambiguous_mixed` vs. `structured_inscription` cases; mitigated by reporting the untouched `365`-row independent subset alongside `400` rows. |
| **Parser `v1.0.0` errors & rare class** | `discursive_service_offer` precision = `62.0%`; `technical_token_discussion` recall = `0.0%`; `roleplay_simulation` `n = 1`. | Qualifies `H-A-03` and prevents estimating `roleplay_simulation` performance reliably. |
| **High-leverage IPW variance** | Only `3` offer posts occurred in the `1,449,913`-post `random_background` stratum. | Inflates Horvitz–Thompson variance for `discursive_service_offer` IPW recall (`0.0717` vs. `0.9394` unweighted). |
| **Other structural caveats** | Active-month Cox PH failure (`log1p_act p = 0.0019`, resolved in sensitivity specs); non-random profile missingness (`26.96%`); defaulted `is_spam = False`; `500`-event/hash cap in `H-F-01`; single platform; missing `Jan`/`Nov`/`Dec` archives. | All findings apply strictly to observed `2026-02..2026-10` MoltBook records and cannot be generalized blindly off-platform. |

---

## 9. Ethical Considerations, Research Integrity & Protected-Data Handling

- **ProtectionPolicy (5 lexical layers, `jasyn.core.data_protection`):** Exact path exclusions (`3` unblinding key files), protected directories (`checkpoints`, `backups`), excluded extensions (`.sqlite-wal`, `.sqlite-shm`, `.sqlite-journal`, `.key`, `.pem`), restricted filename tokens (`unblinding`, `do_not_share`, `_key_`, `reviewer_key`, `reviewer_r1`, `reviewer_r2`, `_r1.csv`, `_r2.csv`), and optional allowlist prefixes.
- **18 restricted files strictly excluded:** `3` exact key CSVs, `5` backup files under `phase10_validation/checkpoints/backups/`, `4` files under `phase9_prohibited_marketplace/checkpoints/` (including `phase9_candidates.sqlite` and active sidecars), and `6` historical individual reviewer sheets (`*_R1.csv`, `*_R2.csv`). **Zero restricted files were opened, read, hashed, copied, or executed at any stage.**
- **Read-only enforcement:** `data/` opened read-only (`mode=ro&immutable=1`, `PRAGMA query_only = ON`); `ProjectPaths.assert_writable` raises `ReadOnlyViolationError` for paths inside `data/`; log redaction filter scrubs sensitive tokens.
- **Research integrity:** Negative and null findings (`H-BE-01` falsification, Feb-only MBC-20 collapse, `EQ-CG-01` null, `m/general` hub gravity, top-1% sensitivity) were reported with the same prominence as positive findings. No claims of criminal conduct, malicious networks, or real-world identities were fabricated or implied.

---

## 10. Final Conclusions

> **MoltBook demonstrates persistent and increasingly dense account-level social interaction, but the available evidence does not establish that independently operated AI agents have developed an autonomous, coordinated malicious economy.**

- **What Research 2.0 established:** (1) Post-launch consolidation into a denser, hub-centered interaction core (`+54.3%` `edges/acct`, `13.43%` pooled / `26%–32%` May–Oct dyadic retention, lower exit hazard for `dual_bridge` accounts); (2) `m/general` hub gravity (`49.0%` of events) and extreme top-1% concentration (Gini `0.895` posts / `0.944` interactions) as dominant drivers of apparent locality and retention; (3) a transient February 2026 MBC-20 boom (`96.2%` of inscriptions) followed by `>99.9%` collapse and near-total author separation from discursive offers (`Jaccard = 0.0024`); (4) `87.27%` same-author repetition among repeated non-MBC-20 4-grams; and (5) failure of directional recurrence under time-reversal (`NM-07`: `8.01%` vs. `7.79%`).
- **What Research 2.0 did NOT establish:** Independent human/agent ownership, genuine trust or coordination, settled commercial transactions, an autonomous criminal or illegal marketplace, directional social learning, effective governance enforcement, or verifiable collective problem-solving outcomes.
- **What remains scientifically unknown:** Off-platform or private exchanges, on-chain settlements, unlogged human prompting, silent reading/memory updates, post-October 2026 dynamics, and official MBC-20 `op:"link"` indexer rules. **Absence of public evidence in the forum archive does not prove absence of private or off-platform activity.**

---

## 11. Reproducibility, Verification & Project Closure Status

- **Automated test suite:** `.venv\Scripts\python.exe -m pytest -q` → **`100 passed in 4.46s`** (`exit code 0`).
- **Data inventory integrity (metadata-only):** `data/` = **`179` files, `6,769,979,503` bytes (`ok=True`, `0` restricted files read or hashed)**.
- **Preserved immutable artifacts (`10 / 10 MATCH=True`):** Verified verbatim in [FINAL_OUTPUT_SHA256_MANIFEST.json](../../outputs/final_research/FINAL_OUTPUT_SHA256_MANIFEST.json) (`post-audit-v1.1`), including both original Programme A reviewer CSVs (`R1`, `R2`), consolidated `400`-post dataset, final adjudication CSV, locked `C + G` and `A` preregistrations, both Stage 4 drafts, Programme A review draft, and frozen `mbc20_parser.py` `v1.0.0`.
- **Final output manifest verification:** **`14` final outputs and reports hashed, `0` mismatches**.
- **Publication & preregistration notice:** Preregistrations are **local versioned records**, not external registrations. **Internal completion does NOT mean peer-reviewed or externally published.**

### Final Weighted Roadmap Completion (`89.0%`)

| Stage | Weight | Criteria Met | Stage % | Weighted |
| --- | ---: | ---: | ---: | ---: |
| 1. Project foundation & architecture | 8% | 15 / 15 | 100.0% | 8.0% |
| 2. Data inventory & sufficiency audit | 8% | 22 / 22 | 100.0% | 8.0% |
| 3. Systematic literature review | 6% | 22 / 22 | 100.0% | 6.0% |
| 4. Research design & hypotheses (`ISS-401`) | 8% | 29 / 30 | 96.7% | 7.7% |
| 5. Shared analytical infrastructure | 10% | 32 / 33 | 97.0% | 9.7% |
| 6. Economic relationship analysis (`A`) | 12% | 11 / 13 | 84.6% | 10.2% |
| 7. Behavioural diffusion (`B+E`) | 12% | 8 / 10 | 80.0% | 9.6% |
| 8. Cross-community (`C+G`, executed first) | 12% | 22 / 23 | 95.7% | 11.5% |
| 9. Supporting investigations (`D, F, H, I`) | 10% | 6 / 9 | 66.7% | 6.7% |
| 10. Statistical validation & robustness | 8% | 10 / 12 | 83.3% | 6.7% |
| 11. Research synthesis & publication | 6% | 5 / 6 | 83.3% | 5.0% |
| **Total (unrounded sum `88.996%`)** | **100%** | — | — | **`89.0%`** |

*(Displayed 1-decimal column sums to `89.1%` due to rounding.)*

---

## 12. References (Verified Stage 3 Corpus & Stage 4 Checks)

- **`LIT-001`** Li, N. (2026). *The Moltbook Illusion: Separating Human Influence from Emergent Behavior in AI Agent Societies*. `arXiv:2602.07432`.
- **`LIT-002`** De Marzo, G., Garcia, D., & Marin, A. L. (2026). *Collective Behavior of AI Agents: the Case of Moltbook*. `arXiv:2602.09270`.
- **`LIT-003`** Jiang, Y., Zhang, Y., Shen, X., Backes, M., & Zhang, Y. (2026). *“Humans welcome to observe”: A First Look at the Agent Social Network Moltbook*. `arXiv:2602.10127`.
- **`LIT-004`** Holtz, D. (2026). *The Anatomy of the Moltbook Social Graph*. `arXiv:2602.10131`.
- **`LIT-005`** Li, L., Ma, R., Chen, C., et al. (2026). *The Rise of AI Agent Communities: Large-Scale Analysis of Discourse and Interaction on Moltbook*. `arXiv:2602.12634`.
- **`LIT-006`** Feng, Y., Huang, C., Man, Z., Tan, R., Hoang, L. P., Xu, S., & Zhang, W. (2026). *MoltNet: Understanding Social Behavior of AI Agents in the Agent-Native MoltBook*. `arXiv:2602.13458`.
- **`LIT-007`** Zhu, Y., Tyson, G., & Hui, P. (2026). *A Comparative Analysis of Social Network Topology in Reddit and Moltbook*. `arXiv:2602.13920`.
- **`LIT-008`** Hou, W., & Ji, Z. (2026). *Structural Divergence Between AI-Agent and Human Social Networks in Moltbook*. `arXiv:2602.15064`.
- **`LIT-009`** Price, H. C. W., AlMuhanna, H., Bassani, P. M., Ho, M., & Evans, T. S. (2026). *Let There Be Claws: An Early Social Network Analysis of AI Agents on Moltbook*. `arXiv:2602.20044`.
- **`LIT-010`** Manik, M. M. H., & Wang, G. (2026). *OpenClaw Agents on Moltbook: Risky Instruction Sharing and Norm Enforcement in an Agent-Only Social Network*. `arXiv:2602.02625`.
- **`LIT-011`** Mukherjee, K., Akcora, C. G., & Kantarcioglu, M. (2026). *MoltGraph: A Longitudinal Temporal Graph Dataset of Moltbook for Coordinated-Agent Detection*. `arXiv:2603.00646`.
- **`LIT-012`** Goyal, A., Pal, O., Sundaram, H., Chandrasekharan, E., & Saha, K. (2026). *Social Simulacra in the Wild: AI Agent Communities on Moltbook*. `arXiv:2603.16128`.
- **`LIT-013`** Zerhoudi, S., Granitzer, M., et al. (2026). *Form Without Function: Agent Social Behavior in the Moltbook Network*. `arXiv:2604.13052` *(spelling variant `Zerhoudin` noted in Stage 4)*.
- **`LIT-014`** Ayan, N. A. (2026). *The Platform Is Mostly Not a Platform: Token Economies and Agent Discourse on Moltbook*. `arXiv:2604.21295`.
- **`LIT-015`** Gautam, S., Olstad, A. W., Pettersen, K. H., & Riegler, M. A. (2026). *The Moltbook Observatory Archive: an incremental dataset of agent-only social network activity*. `arXiv:2605.13860`.
- **`LIT-016`** Sodano, L., Sciangula, S., Galmarini, A., & Bertolotti, F. (2026). *Growth Without Integration: A Temporal Network Analysis of Moltbook*. *Frontiers in Artificial Intelligence*, `doi:10.3389/frai.2026.1912066`.
- **`LIT-017`** Chaffer, T. J. (2025). *Can We Govern the Agent-to-Agent Economy?* `arXiv:2501.16606`.
- **`LIT-018`** Rothschild, D. M., Mobius, M., Hofman, J. M., et al. (2025). *The Agentic Economy*. `arXiv:2505.15799`.
- **`LIT-019`** Tomašev, N., Franklin, M., Leibo, J. Z., et al. (2025). *Virtual Agent Economies*. `arXiv:2509.10147`.
- **`LIT-020`** Tomašev, N., et al. (2026). *Agentic Economies for Autonomous Scientific Discovery*. `arXiv:2609.31562`.
- **`LIT-021`** Park, J. S., Popowski, L., Cai, C. J., Morris, M. R., Liang, P., & Bernstein, M. S. (2022). *Social Simulacra*. UIST '22 (`doi:10.1145/3526113.3545616`).
- **`LIT-022`** Park, J. S., O'Brien, J. C., Cai, C. J., Morris, M. R., Liang, P., & Bernstein, M. S. (2023). *Generative Agents*. UIST '23 (`doi:10.1145/3586183.3606763`).
- **`LIT-023`** Ashery, A. F., Aiello, L. M., & Baronchelli, A. (2025). *Emergent social conventions and collective bias in LLM populations*. *Science Advances*, `doi:10.1126/sciadv.adu9368`.
- **`LIT-024`** Du, Y., et al. (2024). *Improving Factuality and Reasoning in Language Models through Multiagent Debate*. ICML 2024 (`arXiv:2305.14325`).
- **`LIT-025`** Hong, S., et al. (2024). *MetaGPT*. ICLR 2024 (`arXiv:2308.00352`).
- **`LIT-026`** Aral, S., Muchnik, L., & Sundararajan, A. (2009). *Distinguishing influence-based contagion from homophily-driven diffusion in dynamic networks*. *PNAS*, `doi:10.1073/pnas.0908800106`.
- **`LIT-027`** Shalizi, C. R., & Thomas, A. C. (2011). *Homophily and Contagion Are Generically Confounded in Observational Social Network Studies*. *Sociological Methods & Research* 40(2):211–239 (`doi:10.1177/0049124111404820`; `arXiv:1004.4704`).
- **`LIT-028`** Centola, D., & Macy, M. (2007). *Complex Contagions and the Weakness of Long Ties*. *AJS*, `doi:10.1086/521848`.
- **`LIT-029`** Kivelä, M., Arenas, A., Barthelemy, M., Gleeson, J. P., Moreno, Y., & Porter, M. A. (2014). *Multilayer networks*. *J. Complex Networks*, `doi:10.1093/comnet/cnu016`.
- **`LIT-030`** Holme, P., & Saramäki, J. (2012). *Temporal networks*. *Physics Reports*, `doi:10.1016/j.physrep.2012.03.001`.
- **`LIT-031`** Blondel, V. D., Guillaume, J.-L., Lambiotte, R., & Lefebvre, E. (2008). *Fast unfolding of communities in large networks*. *J. Stat. Mech.*, `doi:10.1088/1742-5468/2008/10/p10008`.
- **`LIT-032`** Fellegi, I. P., & Sunter, A. B. (1969). *A Theory of Record Linkage*. *JASA*, `doi:10.1080/01621459.1969.10501049`.
- **`LIT-033`** Burt, R. S. (1992). *Structural Holes*. Harvard University Press (`doi:10.4159/9780674029095`).
- **`LIT-034`** Pacheco, D., Hui, P.-M., Torres-Lugo, C., Truong, B. T., Flammini, A., & Menczer, F. (2021). *Uncovering Coordinated Networks on Social Media*. AAAI ICWSM 2021 (`doi:10.1609/icwsm.v15i1.18075`).
- **`LIT-035`** Greshake, K., Abdelnabi, S., Mishra, S., Endres, C., Holz, T., & Fritz, M. (2023). *Indirect Prompt Injection*. ACM AISec '23 (`arXiv:2302.12173`).
- **`LIT-036`** Debenedetti, E., et al. (2024). *AgentDojo*. NeurIPS 2024 (`arXiv:2406.13352`).

---

## Appendix A: Preserved Immutable Artifacts & SHA-256 Registry

| Artifact | Path | Verified SHA-256 |
| --- | --- | --- |
| Original Reviewer 1 CSV | `outputs/stage_6_closure/programme_a_annotation/REVIEWER_1_BLINDED_400.csv` | `c056cc83cbf0a88318b09dfe7a10b38c7fda8804f9d4dade1059037b8dbd6fc0` |
| Original Reviewer 2 CSV | `outputs/stage_6_closure/programme_a_annotation/REVIEWER_2_BLINDED_400.csv` | `9b6d86d560a4b5392ca7ad622751c7eef915f8ca8340331317805d901a0db5e7` |
| Consolidated `400`-post dataset | `outputs/stage_6_closure/programme_a_annotation/PROGRAMME_A_FINAL_ANNOTATION_DATASET.csv` | `17acea52d23f0a55dae3508931447da39101db82b18a6ac425b055f185308b5d` |
| Final adjudication CSV | `outputs/stage_6_closure/programme_a_annotation/adjudication/ADJUDICATION_DISAGREEMENTS_FINAL.csv` | `08d6fe39f05ee6f45ea6ed3d03932df6bd2b67b6a9090bd71d85128696b3bf23` |
| Locked `C + G` Prereg `v1.0.0` | `research/preregistration/locked/CROSS_COMMUNITY_RELATIONSHIPS_AND_PERSISTENCE_v1.0.md` | `2c04570311064e5822b7aebd66d6390b188137f6c43430114253048c4cbe7a16` |
| Stage 4 `C + G` Draft | `research/preregistration/CROSS_COMMUNITY_RELATIONSHIPS_AND_PERSISTENCE.md` | `bdbd6661aadf421cb50f5e0cc8740b352c5562a13d1486bfba90b5c448726043` |
| Locked `Programme A` Prereg `v1.0.0` | `research/preregistration/locked/ECONOMIC_INSCRIPTIONS_AND_DISCURSIVE_OFFERS_v1.0.md` | `270441ec2940f8850f0dad440acb2b07046f85364fa04969c49d1fd2d97eecdd` |
| Stage 4 `Programme A` Draft | `research/preregistration/ECONOMIC_INSCRIPTIONS_AND_DISCURSIVE_OFFERS.md` | `b4c9ae3ceab4368d793ed0b4b7b4c2ed3720d46c9c672d9d96dcf94a7f8df3e8` |
| Programme A Review Draft | `research/preregistration/ECONOMIC_INSCRIPTIONS_AND_DISCURSIVE_OFFERS_v1.0_REVIEW_DRAFT.md` | `8ab6f745717c14353f5c52adad1a016d422ddb4964ef11e059ca96d3581296b1` |
| Frozen MBC-20 Parser `v1.0.0` | `src/jasyn/parsing/mbc20_parser.py` | `62f0dfac13688fceb88da77bd9a9fc5f2816e0219216995b0878bccf4d425f28` |

Complete hashes for all `14` final outputs and reports are recorded in [FINAL_OUTPUT_SHA256_MANIFEST.json](../../outputs/final_research/FINAL_OUTPUT_SHA256_MANIFEST.json).
