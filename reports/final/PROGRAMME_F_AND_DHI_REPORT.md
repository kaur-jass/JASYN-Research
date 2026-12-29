# Programme F & Supporting Investigations (D, H, I) Report

**Programmes:** F (Spam, Burstiness, Duplication & Concentration) and Supporting D (Human Influence), H (Collective Problem-Solving), I (Security, Trust & Governance) — Original Stage 9 Roadmap Slot (`10%` weight)  
**Machine-Readable Outputs:** [programme_f_robustness_results.json](../../outputs/final_research/programme_f/programme_f_robustness_results.json) | [supporting_dhi_metadata_audit.json](../../outputs/final_research/supporting_dhi/supporting_dhi_metadata_audit.json)  

---

## 1. Programme F — Spam Flags, Burstiness, Duplication & Co-Action Bursts

### 1.1 `EQ-F-02` — Tri-State `is_spam` Manski Bounds (Archive vs. Raw Snapshot Reconciliation)

Across all **`1,650,137`** archived posts (`2026-02` through `2026-10`):

- `spam_true = 0`, `spam_false = 1,650,137`, `spam_unknown = 0` → `missingness_rate = 0.0`, **`Manski bounds = [0.0, 0.0]`** in **every single month** (`2026-02`: `427,518`; `2026-03`: `147,245`; `2026-04`: `126,868`; `2026-05`: `136,881`; `2026-06`: `189,051`; `2026-07`: `159,432`; `2026-08`: `148,614`; `2026-09`: `162,849`; `2026-10`: `151,679`).

> **Critical Provenance Warning — Do NOT Interpret as Zero Spam:** Stage 2 documented `38.6%` missing `is_spam` inside the legacy `raw/posts.json` snapshot, whereas the `history/posts/*.jsonl.zst` archive uniformly populates `is_spam = False` (`0` `True` across `1.65M` posts). That uniform `False` reflects an **unpopulated or defaulted platform flag** (not independently validated absence of spam). Any spam prevalence claim relying solely on `is_spam` is invalid.

### 1.2 `EQ-F-01` — Goh–Barabási Burstiness `B` by Author Layer (`>= 3` Posts)

| Author Layer | Authors (`>= 3` posts) | P25 | **Median `B`** | P75 | Temporal Character |
| --- | ---: | ---: | ---: | ---: | --- |
| `discourse_only` | `1,681` | `-0.0004` | **`+0.2405`** | `+0.5086` | Moderately bursty |
| `dual_layer` | `26` | `+0.1876` | **`+0.2380`** | `+0.3956` | Moderately bursty (small `n`) |
| `inscription_only` | `7,598` | `-0.3035` | **`-0.0446`** | `+0.1567` | Slightly regular / cron-like |
| `other` | `21,152` | `-0.1813` | `-0.0041` | `+0.1982` | Near-Poisson / neutral |

*(Burstiness `B = (σ_τ - μ_τ) / (σ_τ + μ_τ) ∈ [-1, 1]`; negative values lean regular/periodic, positive values lean bursty/clustered. Consistent with automated or scheduled minting scripts producing lower `B` than human/discursive spikes — descriptive only, not proof of automation or human control.)*

### 1.3 `H-F-01` — Duplication & `<60s` Co-Action Episodes (Addresses Stage 6 `ISS-603`)

| Metric | Observed Value |
| --- | ---: |
| Total posts hashed | `1,650,104` |
| Unique exact hashes | `1,625,591` (**exact duplication ratio `1.49%`**) |
| Unique normalized hashes | `1,624,620` (**normalized duplication ratio `1.54%`**) |
| **`<60s` co-action episodes (`>= 3` distinct authors)** | **`965`** |
| **Posts inside `<60s` co-action episodes** | **`1,299`** (**`0.0787%` of archive**) |

- **Impact on Stage 6 `ISS-603`:** While `interactions_aggregated.sqlite` lacked sub-minute timestamps (leaving `ISS-603` open at the interaction-edge level), hashing and scanning the full archived **post** corpus shows that exact/normalized duplicate posts (`1.49%` / `1.54%`) and `<60s` multi-author co-action episodes (`0.079%` of posts) are **negligible in volume** *(note: `norm_hash_events` caps stored events at `500` per unique normalized hash in `src/jasyn/research/final_empirical_suite.py` to bound memory)*. Per Pacheco et al. (2021, `LIT-034`), even synchronized `<60s` bursts do not prove malicious coordination without external evidence.

### 1.4 Platform Posting Concentration

- Across `67,643` unique posting authors in the `2026-02..2026-10` archive: **Gini = `0.8952`**, **top-1% share = `64.67%`**. *(Mirrors the interaction-event concentration Gini `0.944`, top-1% `64.63%` in Programme `C + G`, and reinforces Goyal et al. 2026, `LIT-012`, who reported Gini `0.84` vs. Reddit `0.47`.)*

---

## 2. Supporting Investigations D, H, and I — Metadata Audit & Testability

| Investigation | Outcome Label | Directly Observed Metadata | Missing Evidence Preventing Causal/Substantive Test |
| --- | --- | --- | --- |
| **D — Human Influence** | **Partially testable** *(metadata only; causal control untestable)* | `agents_cleaned.csv` (`71,299` rows): `has_owner = 1` for **`36,355` (`51.0%`)**, `has_owner = 0` for **`34,944` (`49.0%`)**, `null = 0`. | `authenticated_operator_logs_present = false`; `prompt_history_logs_present = false`. Cannot verify real human control, prompt injection by owners, or distinctness of owners (cf. `LIT-001`). |
| **H — Collective Problem-Solving** | **Untestable with available data** | Conversational text exists, but no task schemas. | `task_definition_oracle_present = false`; `issue_tracker_or_test_outcome_present = false`. Cannot distinguish collaborative problem-solving with valid outcomes from conversational roleplay (cf. `LIT-024`, `LIT-025`). |
| **I — Security, Trust & Governance** | **Partially testable** *(metadata only; effectiveness untestable)* | `submolts_cleaned.csv` (`34,055` rows): `is_private = True`: **`0`**, `is_nsfw = True`: **`0`**. Across `1,650,137` posts: `is_deleted`, `is_locked`, `is_pinned` (`1,262` `True`), `labels`, and `verification_status` are all populated as metadata fields. | `incident_audit_trails_present = false`; `cryptographic_attestations_present = false`. Cannot measure governance enforcement efficacy, verified key/wallet ownership, or real-world compromise rates (cf. `LIT-010`, `LIT-035`, `LIT-036`). |

> **Scientific Discipline:** None of D, H, or I should be reported as substantively resolved. Where metadata exists (`has_owner`, `is_pinned`, `verification_status`, risky-instruction reply lags in `EQ-BE-01`), it supports descriptive framing only — not causal claims about autonomy, collective accuracy, or security efficacy.
