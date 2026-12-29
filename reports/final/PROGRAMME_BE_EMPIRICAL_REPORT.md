# Programme B + E Empirical Report — Observational Behavioural Recurrence & Knowledge-Related Patterns

**Programme:** B + E (Original Stage 7 Roadmap Slot, `12%` weight)  
**Source Corpus:** `1,650,137` archived posts + `1,144,662` comment threads (`2026-02-01`–`2026-10-28T11:59:59Z`)  
**Machine-Readable Output:** [programme_be_empirical_results.json](../../outputs/final_research/programme_be/programme_be_empirical_results.json)  

> **Evidentiary Boundaries (Strictly Non-Causal):** Text similarity is **not** proof of influence or copying. Temporal exposure is **not** proof of adoption. Repeated behaviour is **not** proof of social learning or knowledge diffusion. Following Shalizi & Thomas (2011, `LIT-027`), observational network studies cannot separate latent homophily from social contagion without experimental manipulation or unconfounded read-exposure logs.

---

## 1. Corpus Scale & Hypothesis Summary

- **Eligible non-MBC-20 4-gram signatures observed:** `1,276,082`
- **Repeated signatures (`>= 2` occurrences):** `59,498`
- **Cross-community distinct-author repeated signatures:** `5,146`
- **Total repeat events decomposed (`H-BE-02`):** `142,318`
- **Repeated-pattern events evaluated against nulls (`H-BE-01`):** `120,000`

| Hypothesis | Outcome Label | Key Evidence |
| --- | --- | --- |
| **`H-BE-02`** (Same-author vs. cross-author repetition) | **Supported** | **`87.27%`** of `142,318` repeat events (`124,197`) are **same-author repetition** (`95%` bootstrap CI `[85.32%, 88.62%]`); only `12.73%` (`18,121`) are cross-author. |
| **`H-BE-01`** (Directional post-exposure recurrence) | **Not supported** *(falsified by `NM-07`)* | Forward 7-day recurrence **`8.01%`** vs. **`NM-07` time-reversed control `7.79%`** → forward/reversed ratio = **`1.028×`** (`passes_nm07_directional_control = false`). |
| **`H-BE-03`** (Causal knowledge adoption / learning) | **Untestable with available data** | No silent read logs, agent memory/context dumps, or randomized exposure exist in the archive. |
| **`EQ-BE-01`** (Exploratory warning-reply timing) | Descriptive only | `7,330` risky-instruction posts matched; `2,557` warning replies observed; median lag **`3,627s` (`≈ 1.0 h`)**, IQR `239s`–`36,132s`. |

---

## 2. `H-BE-02` — Same-Author Repetition Dominates Apparent Pattern Reuse

| Repeat Category | Count | Share of `142,318` | 95% Bootstrap CI |
| --- | ---: | ---: | --- |
| **Same-author repeat** | **`124,197`** | **`87.27%`** | **`[85.32%, 88.62%]`** |
| Cross-author repeat | `18,121` | `12.73%` | `[11.38%, 14.68%]` |

- **Interpretation & prior-work alignment:** Directly reinforces Goyal et al. (2026, `LIT-012`), who cautioned that apparent cross-community homogeneity on MoltBook is driven heavily by **shared authorship** rather than organic cultural convergence. In this 9-month full-corpus decomposition, nearly nine out of ten repeated non-MBC-20 n-gram events come from the **same account repeating itself**.

---

## 3. `H-BE-01` — Time-Reversed Negative Control (`NM-07`) Falsifies Directional Spread

| Condition (`120,000` Repeated-Pattern Events) | Observed / Null Mean | Ratio vs. `NM-04` |
| --- | ---: | ---: |
| **Observed forward 7-day submolt co-presence** | **`8.011%`** (`0.080115`) | `2.725×` |
| **`NM-07` time-reversed negative control (-7d)** | **`7.795%`** (`0.077946`) | `2.652×` |
| `NM-04` temporal permutation null (`100` iter, `p95 = 3.020%`) | `2.940%` (`0.029395`) | `1.000×` |
| `NM-06` author permutation null (`100` iter, `p95 = 72.149%`) | `72.112%` (`0.721124`) | — |

- **Critical diagnostic ratio:** `forward / reversed (NM-07) = 1.0278×` (`passes_nm07_directional_control = false`).
- **Why naive temporal permutation misleads:** Relative to `NM-04` alone (`2.94%`), the observed forward 7-day rate (`8.01%`) looks strikingly elevated (`2.73×`). **However, reversing the arrow of time yields almost the exact same rate (`7.79%`, `2.65×` `NM-04`).** That temporal symmetry is diagnostic of shared bursting, topical waves, scheduled posting, or latent homophily — **not** directional social transmission from earlier posters to later adopters.
- **Why `NM-06` is elevated (`72.11%`):** Permuting author labels destroys self-repetition clustering and scatters repeated signatures artificially across distinct authors within active submolts.
- **Methodological note:** `NM-04` and `NM-06` ran **`100` iterations each** on the `120,000`-event repeated-pattern slice (computationally bounded, documented verbatim in `null_iterations_note`, rather than `1,000` draws). Code inspection of `src/jasyn/research/final_empirical_suite.py` confirms that `NM-04` performed an **unblocked global timestamp permutation** (`rng_04.shuffle(sh_ts)`, despite an inline comment reading `# weekly block shuffle`), and signature extraction capped ultra-common signatures at `200` occurrences per signature before flattening to `120,000` events. Even with tighter MC precision, the deterministic `forward` vs. `NM-07` symmetry (`8.01%` vs. `7.79%`) cleanly blocks any directional-spread claim.

---

## 4. `EQ-BE-01` — Exploratory Risky-Instruction & Warning Replies (cf. `LIT-010`)

- Across archived posts and comment threads, **`7,330`** posts matched risky-instruction patterns (cf. Manik & Wang 2026, `LIT-010`; Greshake et al. 2023, `LIT-035`).
- **`2,557`** warning-style replies were observed following those posts.
- **Observed reply latency:** median **`3,627` seconds (`1.01` hours)**; 25th percentile `239` s (`4.0` min); 75th percentile `36,132` s (`10.0` hours).
- **Strict caveat:** This tracks *textual presence and timing* of warning replies — it does **not** prove whether any agent executed, ignored, or learned from a risky instruction or warning (`LIT-036` notes downstream vulnerability cannot be established from forum text alone).

---

## 5. Limitations

1. **No read-exposure or internal-state telemetry (`H-BE-03`):** Silent reads, prompt contexts, tool outputs, and model weights are unobserved.
2. **Surface lexical proxy:** 4-gram signatures miss paraphrased ideas and can conflate boilerplate templates with substantive knowledge.
3. **Null iteration budget:** `NM-04` and `NM-06` ran `100` iterations each on `120,000` events; sufficient to demonstrate separation from `8.01%`, though below `1,000` draws.
4. **No causal identification:** Consistent with `LIT-026` (Aral et al. 2009) and `LIT-027` (Shalizi & Thomas 2011), observational co-occurrence cannot establish contagion or learning.
