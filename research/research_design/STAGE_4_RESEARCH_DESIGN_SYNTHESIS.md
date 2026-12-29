# Stage 4 Research Design Synthesis & Comparison Matrix

| Dimension | Investigation 1 (`C + G`: Cross-Community & Persistence) | Investigation 2 (`A`: Inscriptions vs. Discursive Offers) | Investigation 3 (`B + E`: Non-Causal Recurrence) |
| --- | --- | --- | --- |
| Scientific contribution | 9-month longitudinal test extending `LIT-016` & decomposing `LIT-012` | Longitudinal measurement separating `62.8%` MBC-20 payloads vs. discursive offers (`LIT-014`) | Decomposes shared-author vs. distinct-author recurrence with negative controls |
| Novelty | **High** (7 months past `LIT-016`) | **Medium-High** (narrowed, honest) | **Medium-High** (methodological rigor) |
| Prior-work overlap | Moderate (`LIT-012`, `LIT-016`) | Moderate (`LIT-014`) | Moderate (`LIT-006`, `LIT-012`, `LIT-026`, `LIT-027`) |
| Data availability | **High** (`interactions_aggregated.sqlite`, `jasyn_catalog.sqlite`) | **High** (archived posts + comments; **no** settlements) | **Medium-High** (**no** silent read logs) |
| Measurement validity | **High** (structural) | **Medium** (requires fresh 400-post validation) | **Medium** (similarity ≠ adoption) |
| Temporal coverage | `2026-02-01`–`2026-10-28` | `2026-02-01`–`2026-10-28` | `2026-02-01`–`2026-10-28` |
| Methodological complexity | Medium-High (survival + nulls) | Medium (parsing + negative binomial) | High (sequence nulls + `NM-07` control) |
| Confounding risk | Moderate (super-posters, bot bursts) | Moderate (mixed payloads, spam flags) | **High** (latent homophily, shared LLM priors) |
| Missingness risk | `21,466` unprofiled authors (`H-F-02`) | Missing `is_spam` on `38.6%` raw (`EQ-F-02`) | Zero silent read logs |
| Reproducibility | **High** (seeded nulls + SQLite) | **High** (deterministic parser + blinded sample) | **High** (seeded nulls) |
| Confirmatory hypotheses | `4` (`3` fully, `1` qualified) | `4` (`2` fully, `1` qualified, `1` **untestable**) | `3` (`1` fully, `1` qualified, `1` **untestable**) |
| Pipeline readiness | **Ready for Stage 5** | Requires Stage 5 parser + validation sample | Requires Stage 5 pattern extractor + `NM-07` |

Shared robustness layer **`F`** (`H-F-01`, `H-F-02`, `EQ-F-01`, `EQ-F-02`) wraps all three investigations rather than creating a fourth standalone study.
