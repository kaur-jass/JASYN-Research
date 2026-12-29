# Engineering Decisions (Index)

Canonical architecture decision records (ADRs) are maintained in
[reports/architecture/ENGINEERING_DECISIONS.md](../reports/architecture/ENGINEERING_DECISIONS.md).

Summary of Stage 1 decisions:

- **ADR-001**: Standard-library-first core package (`dependencies = []`) to honor the no-install constraint and maximize portability.
- **ADR-002**: Zero premature stubbing — do not create empty analytical packages/modules before their corresponding implementation stages.
- **ADR-003**: Defense-in-depth lexical `ProtectionPolicy` combining exact paths, directory pruning, extension blocks, token guards, and optional allowlists.
- **ADR-004**: Lazy configuration import inside `ExecutionContext.create()` to eliminate circular imports regardless of import order.
- **ADR-005**: Read-only SQLite access via URI `mode=ro&immutable=1` plus `PRAGMA query_only = ON` so historical databases and WAL/SHM sidecars are never touched.
- **ADR-006**: `unittest`-compatible test suite configured for future `pytest` adoption without requiring package installation.
- **ADR-007**: Strict directory separation of `data/` (read-only), `src/jasyn/` (reusable software), `research/` (studies), `outputs/` (new derived data/logs/provenance), and `reports/` (formal audit outputs).
