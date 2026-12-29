# Statistical Analysis Plan — Investigation 1 (`C + G`)

*Cross-Community Relationships and Longitudinal Persistence (`2026-02-01` → `2026-10-28T11:59:59Z`)*

- **Separate network layers maintained**: (A) author-community membership bipartite graph, (B) direct author-author interaction graph, (C) community-community interaction projection, (D) temporal persistence graph, (E) shared-author overlap projection.
- **Confirmatory analyses** (Holm-Bonferroni FWER `α = 0.05` across `H-CG-01..04`):
  - `SAP-CG-1` (`H-CG-01`): Compare monthly non-self edges/active account and largest-core share in `Feb–Mar` vs. `Apr–Oct 2026` using temporal block bootstrap + permutation test.
  - `SAP-CG-2` (`H-CG-02`): Compare observed cross-community interaction share against `NM-03` bipartite-preserving null (`1,000` iter) and `NM-04` temporal block permutation; repeat across `min_weight ∈ {1, 2, 5}` and multi-seed Louvain consensus (`LIT-031`).
  - `SAP-CG-3` (`H-CG-03`, `H-CG-04`): Kaplan-Meier + Cox proportional hazards model (right-censored at `2026-10-28`, controlling for `log(activity)`) for dual vs. single-layer bridges; directed degree-preserving rewiring (`NM-01`, `NM-02`) per month for consecutive-month dyad retention.
- **Dependence handling**: Never apply naive i.i.d. tests to network dyads; use permutation/block bootstrap CIs and report effect sizes alongside adjusted p-values.
- **Sensitivity checks**: Exclude Feb launch spike, self-loops (analyzed separately), `co_action_episode_flag=1` bursts (`H-F-01`), and stratify by `profile_present_flag` (`H-F-02`).
