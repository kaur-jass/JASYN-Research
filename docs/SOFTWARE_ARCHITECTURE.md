# Software Architecture

## Architectural Goals

1. **Research-Infrastructure Decoupling**: Reusable data access, provenance,
   logging, configuration, and protection infrastructure must remain independent
   of individual research questions across all nine investigation areas.
2. **Read-Only Corpus Integrity**: Historical data under `data/` is immutable.
   Derived outputs, logs, and provenance records are isolated under `outputs/`.
3. **Defense-in-Depth Protection**: Restricted unblinding keys, checkpoint
   directories, backup snapshots, and individual reviewer sheets are excluded
   before filesystem descent or file opens occur.
4. **Zero Premature Stubbing**: Only Stage 1 responsibilities are implemented in
   `src/jasyn/` right now. Future domain packages are specified here and in the
   responsibility matrix, and will be created when their corresponding stage
   begins.

## Implemented Stage 1 Layers

```mermaid
flowchart TD
    ctx["jasyn.core.execution_context"] --> cfg["jasyn.configuration (settings, validation)"]
    ctx --> paths["jasyn.core.paths"]
    ctx --> pol["jasyn.core.data_protection"]
    ctx --> log["jasyn.core.logging"]
    ctx --> prov["jasyn.core.provenance"]
    cfg --> paths
    cfg --> exc["jasyn.core.exceptions"]
    prov --> pol
    prov --> paths
    storage["jasyn.storage (file_readers, sqlite, dataset_registry)"] --> pol
    storage --> exc
```

No circular imports exist across any import ordering; isolated subprocess tests
verify `jasyn`, `jasyn.core`, `jasyn.core.execution_context`,
`jasyn.configuration`, and `jasyn.storage` independently.

## Implemented Modules (Stage 1)

| Package | Module | Responsibility |
| --- | --- | --- |
| `jasyn` | `__init__.py` | Package marker and version (`0.1.0`). |
| `jasyn.core` | `exceptions.py` | Structured exception hierarchy rooted at `JasynError`. |
| `jasyn.core` | `paths.py` | Working-directory-independent root discovery and read-only vs. writable guards. |
| `jasyn.core` | `data_protection.py` | Exact-path, directory-segment, extension, token, and allowlist exclusion policy. |
| `jasyn.core` | `logging.py` | Console/JSONL logging with recursive and inline sensitive-field redaction. |
| `jasyn.core` | `provenance.py` | Immutable `InputDatasetRef`, `ProvenanceRecord`, and append-only `ProvenanceRegistry`. |
| `jasyn.core` | `execution_context.py` | Unified runtime context assembling settings, paths, policy, logger, and registry. |
| `jasyn.configuration` | `settings.py` | Frozen dataclass settings loaded with explicit precedence (defaults → file → env → overrides). |
| `jasyn.configuration` | `validation.py` | Invariant checks (environment, log level, codecs, chunk size, non-overlap with `data/`). |
| `jasyn.storage` | `file_readers.py` | Protection-gated streaming CSV, JSONL, compressed JSONL, and JSON array prefix readers. |
| `jasyn.storage` | `sqlite.py` | Read-only SQLite URI (`mode=ro&immutable=1`) connection manager and schema inspector. |
| `jasyn.storage` | `dataset_registry.py` | Metadata-only dataset discovery, role classification, and exclusion pruning. |

## Planned Future Package Boundaries (Not Yet Implemented)

The following domain packages are planned for Stages 5–10 and intentionally have
**no placeholder directories or empty `.py` files** in Stage 1:

- `jasyn.ingestion` (posts, comments, agent profiles, communities, external sources)
- `jasyn.data_quality` (schema validation, completeness, deduplication, integrity)
- `jasyn.identity_resolution` (identifiers, resolution, confidence)
- `jasyn.economic_analysis` (marketplace discovery, transaction evidence, economic relationships, reputation)
- `jasyn.behavioural_diffusion` (concept extraction, exposure analysis, adoption analysis, temporal diffusion)
- `jasyn.network_analysis` (graph construction, community detection, relationship analysis, cross-community linkage)
- `jasyn.intelligence` (human influence, manipulation detection, collaborative behaviour, security analysis)
- `jasyn.statistics` (hypothesis testing, null models, robustness)
- `jasyn.validation` (evidence validation, human review, reproducibility)
- `jasyn.reporting` (research reports, analytical outputs)

## Adding a New Analytical Module

1. Confirm the module belongs to reusable software (`src/jasyn/`) rather than a
   single study protocol (`research/`).
2. Accept an `ExecutionContext` (or explicit `ProjectPaths`, `ProtectionPolicy`,
   and `ProvenanceRegistry`) instead of discovering globals or hardcoding paths.
3. Read source inputs exclusively through `jasyn.storage` interfaces.
4. Validate output destinations with `paths.assert_writable(...)` and write only
   under `outputs/derived/` (or `reports/` for final reports).
5. Record a `ProvenanceRecord` for every derived output.
6. Add synthetic unit tests under `tests/test_<responsibility>.py`.
