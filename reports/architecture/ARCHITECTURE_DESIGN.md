# Architecture Design — JASYN Research 2.0

## Design Principles

1. **Layered, acyclic package structure** (`src` layout under `src/jasyn/`).
2. **Read-only historical data preservation** via explicit path separation and SQLite engine locks.
3. **Fail-closed data protection** enforced lexically inside every storage and provenance entry point.
4. **Streaming-first I/O** to process gigabyte-scale JSON arrays, JSONL archives, and SQLite tables safely on constrained memory.
5. **Reproducible lineage** through append-only JSONL provenance records outside `data/`.
6. **Clean boundary between reusable software (`src/jasyn/`) and study workflows (`research/`)**.

## Stage 1 Runtime Flow

```mermaid
sequenceDiagram
    participant Caller as Study / Pipeline
    participant Ctx as ExecutionContext
    participant Cfg as configuration.settings
    participant Pol as core.data_protection
    participant St as storage (CSV/JSONL/SQLite)
    participant Prov as core.provenance

    Caller->>Ctx: ExecutionContext.create()
    Ctx->>Cfg: load_settings() + validate_settings()
    Ctx->>Ctx: configure_logging(redaction_filter)
    Caller->>St: stream_jsonl / open_sqlite_readonly(path)
    St->>Pol: assert_allowed(path)
    Pol-->>St: resolved Path (or raises DataProtectionError)
    St-->>Caller: streaming records / read-only connection
    Caller->>Prov: InputDatasetRef.from_path(path, policy=Pol)
    Prov->>Pol: assert_allowed(path)
    Caller->>Prov: create_and_record(output_path in outputs/)
```

## Extension Strategy for Stages 5–10

Future packages will consume `ExecutionContext` and `jasyn.storage` without
modifying `jasyn.core` invariants:

- **Stage 5** introduces `ingestion`, `data_quality`, `identity_resolution`, and shared `network_analysis` primitives.
- **Stage 6** introduces `economic_analysis` modules for Programme A.
- **Stage 7** introduces `behavioural_diffusion` modules for Programme B.
- **Stage 8** extends `network_analysis` with `cross_community_linkage` for Programme C.
- **Stage 9** introduces `intelligence` modules for supporting investigations.
- **Stage 10** introduces `statistics` and `validation` frameworks.
- **Stage 11** introduces `reporting` synthesis pipelines.

Detailed package responsibilities appear in [MODULE_RESPONSIBILITY_MATRIX.md](MODULE_RESPONSIBILITY_MATRIX.md).
