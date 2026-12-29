# Statistical Analysis Plan — Investigation 3 (`B + E`)

*Observational Behavioural Recurrence and Knowledge-Related Patterns (Strictly Non-Causal)*

- **Operational separation**: Textual similarity ≠ semantic similarity ≠ behavioural recurrence ≠ exposure opportunity ≠ demonstrated adoption.
- **Confirmatory analyses** (Holm-Bonferroni FWER `α = 0.05` across `H-BE-01..02`; `H-BE-03` marked **untestable**):
  - `H-BE-01`: Compare observed post-exposure cross-author recurrence against **both** `NM-04` (temporal block permutation) and `NM-06` (author-label permutation, `1,000` iter) AND the **`NM-07` time-reversed negative control**. If observed recurrence fails to clearly exceed `NM-07`, directional interpretation is rejected!
  - `H-BE-02`: Exact decomposition of repeated non-MBC-20 pattern occurrences into same-author vs. distinct-author shares with author-clustered bootstrap 95% CIs (directly testing `LIT-012`).
- **Multiple testing**: Benjamini-Hochberg FDR (`q = 0.05`) across exploratory pattern classes and lag bins (`EQ-BE-01`).
- **Sensitivity checks**: Exclude boilerplate/exact-duplicate posts, sweep similarity/length thresholds, exclude top `1%` authors, exclude `<60s` co-action bursts (`H-F-01`).
