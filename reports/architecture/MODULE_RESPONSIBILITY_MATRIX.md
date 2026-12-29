# Module Responsibility Matrix

| Package / Module | Stage | Status | Primary Responsibility | Key Dependencies |
| --- | --- | --- | --- | --- |
| `jasyn.core.exceptions` | 1 | Implemented | Typed exception hierarchy (`JasynError` root) | stdlib |
| `jasyn.core.paths` | 1 | Implemented | CWD-independent root discovery, read-only vs. writable guards | `exceptions` |
| `jasyn.core.data_protection` | 1 | Implemented | Exact-path, dir, extension, token, and allowlist exclusion policy | `exceptions` |
| `jasyn.core.logging` | 1 | Implemented | Console/JSONL logging with recursive & inline sensitive-field redaction | stdlib |
| `jasyn.core.provenance` | 1 | Implemented | `InputDatasetRef`, `ProvenanceRecord`, append-only `ProvenanceRegistry` | `data_protection`, `paths`, `exceptions` |
| `jasyn.core.execution_context` | 1 | Implemented | Unified immutable runtime context per execution run | `core.*`, lazy `configuration.settings` |
| `jasyn.configuration.settings` | 1 | Implemented | Typed frozen dataclass config loader (defaults, JSON/TOML, env, overrides) | `core.paths`, `core.logging`, `validation` |
| `jasyn.configuration.validation` | 1 | Implemented | Config invariant validation (forbids writable dirs inside `data/`) | `core.exceptions` |
| `jasyn.storage.file_readers` | 1 | Implemented | Protection-gated streaming CSV, JSONL, compressed JSONL, JSON prefix reads | `core.data_protection`, `core.exceptions` |
| `jasyn.storage.sqlite` | 1 | Implemented | Read-only SQLite URI (`mode=ro&immutable=1`) and schema inspector | `core.data_protection`, `core.exceptions` |
| `jasyn.storage.dataset_registry` | 1 | Implemented | Metadata-only dataset discovery and role classification | `core.data_protection`, `core.exceptions` |
| `jasyn.ingestion` | 5 | Planned | Canonical loaders for posts, comments, agent profiles, communities, external sources | `storage`, `core` |
| `jasyn.data_quality` | 5 | Planned | Schema validation, completeness audits, deduplication, integrity checks | `storage`, `core` |
| `jasyn.identity_resolution` | 5 | Planned | Agent/account identifiers, cross-source resolution, confidence scoring | `ingestion`, `core` |
| `jasyn.economic_analysis` | 6 | Planned | Marketplace discovery, transaction evidence, economic relationships, reputation | `network_analysis`, `identity_resolution` |
| `jasyn.behavioural_diffusion` | 7 | Planned | Concept extraction, exposure, adoption, temporal diffusion | `ingestion`, `statistics` |
| `jasyn.network_analysis` | 5, 8 | Planned | Graph construction, community detection, relationship & cross-community linkage | `storage`, `identity_resolution` |
| `jasyn.intelligence` | 9 | Planned | Human influence, manipulation detection, collaboration, security analysis | `network_analysis`, `ingestion` |
| `jasyn.statistics` | 10 | Planned | Hypothesis testing, null models, robustness and sensitivity checks | `core`, optional `scipy`/`numpy` |
| `jasyn.validation` | 10 | Planned | Evidence validation, blinded human review workflows, reproducibility audits | `core.provenance`, `core.data_protection` |
| `jasyn.reporting` | 11 | Planned | Structured research reports and analytical output serialization | `core`, `validation` |
