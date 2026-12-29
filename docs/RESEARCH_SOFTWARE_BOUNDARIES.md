# Research–Software Boundaries

JASYN Research 2.0 strictly separates reusable infrastructure from research
studies and historical source data.

| Location | Contents | Rules |
| --- | --- | --- |
| `src/jasyn/` | Reusable, tested Python infrastructure and (later) shared analytical modules. | No hardcoded research conclusions, no single-study ad-hoc scripts, no absolute paths. |
| `research/` | Programme protocols, hypotheses, study configs, analysis notebooks, and research findings. | May import `jasyn`; must never mutate `data/`; organized into `agent_economies/`, `behavioural_diffusion/`, `cross_community_relationships/`, `supporting_investigations/`. |
| `data/` | Original historical source archives, raw snapshots, and completed JASYN v1 processed outputs. | **Strictly read-only.** Never modify, rename, move, or write here. |
| `outputs/` | Newly computed derived datasets, execution logs, and provenance registries. | Writable, reproducible, linked to `ProvenanceRecord` entries. |
| `reports/` | Formal discovery, architecture, and stage-gate audit reports. | Reflect verified evidence only. |

## Supporting All Nine Research Areas

All three primary programmes and six supporting investigations share the same
core foundation (`ExecutionContext`, `ProjectPaths`, `ProtectionPolicy`,
`ProvenanceRegistry`, and `jasyn.storage`) without coupling core modules to any
specific research hypothesis.
