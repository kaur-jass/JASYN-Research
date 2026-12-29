# Null Models and Negative Controls

Machine-readable specification: [null_models_config.json](../../outputs/research_design/null_models_config.json)

| ID | Null Model / Control | Preserves | Destroys | Alternative Explanation Addressed | Iterations |
| --- | --- | --- | --- | --- | ---: |
| `NM-01` | Directed degree-preserving rewiring (Maslov-Sneppen) | Monthly in/out degrees per author | Specific dyadic partnerships | Hub activity driving dyad retention | `1,000` |
| `NM-02` | Strength-preserving edge-weight shuffle | Degree & weight distributions | Heavy weights on specific dyads | Skewed weights inflating persistence | `500` |
| `NM-03` | Bipartite author-community preserving null | Author post counts & community sizes | Alignment between overlap & interaction | Pure shared-author overlap (`LIT-012`) | `1,000` |
| `NM-04` | Temporal block permutation | Within-block bursts & author counts | Cross-week chronological order | Co-timed volume spikes mimicking spread | `1,000` |
| `NM-05` | Activity-conditioned layer label permutation | Post counts & layer totals | Author-level specialization | Chance overlap of low-volume authors | `1,000` |
| `NM-06` | Author-label permutation on patterns | Exact timestamps & pattern totals | Same vs. distinct author grouping | Chance cross-author repetition | `1,000` |
| `NM-07` | **Time-reversed negative-control lag test** | Graph & temporal structure | Causal arrow of time | Latent homophily, shared prompts, external news | `1,000` |

Surviving any null model does **not** prove social influence or causation (`LIT-027`). Failing `NM-07` immediately blocks directional recurrence claims.
