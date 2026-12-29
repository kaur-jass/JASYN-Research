# Architecture & Engineering Decisions (Stage 1 ADRs)

## ADR-001: Standard-Library-First Core Package

- **Decision**: Implement all Stage 1 modules (`core`, `configuration`, `storage`) with zero mandatory external dependencies (`dependencies = []`).
- **Rationale**: Stage 1 prohibits installing or upgrading packages. Pure stdlib code ensures immediate execution, fast tests, and minimal dependency surface.
- **Consequences**: TOML config loading uses `tomli` (already installed) on Python 3.10 and stdlib `tomllib` on Python 3.11+. `.jsonl.zst` streaming requires optional `zstandard` and fails cleanly with `DependencyUnavailableError` until installed.

## ADR-002: Zero Premature Stubbing of Analytical Packages

- **Decision**: Do not create empty directories or placeholder `.py` files for `ingestion`, `economic_analysis`, `behavioural_diffusion`, `network_analysis`, `intelligence`, `statistics`, `validation`, or `reporting` in Stage 1.
- **Rationale**: Stage 1 explicitly forbids empty placeholder modules. Responsibility boundaries are fully documented in `SOFTWARE_ARCHITECTURE.md` and `MODULE_RESPONSIBILITY_MATRIX.md`, ready for incremental creation in Stages 5–11.

## ADR-003: Defense-in-Depth Lexical `ProtectionPolicy`

- **Decision**: Combine exact restricted file paths, protected directory pruning (`checkpoints`, `backups`), restricted extension exclusions (`.sqlite-wal`, `.sqlite-shm`, `.sqlite-journal`, `.key`, `.pem`), filename tokens (`unblinding`, `do_not_share`, `_key_`, reviewer R1/R2), and optional allowlist prefixes.
- **Rationale**: Filename heuristics alone can miss files; directory pruning guarantees `os.walk` never even enters sensitive directories. Lexical evaluation guarantees zero accidental reads or hashes.

## ADR-004: Acyclic Imports via Lazy Configuration Import in `ExecutionContext`

- **Decision**: Import `load_settings` inside `ExecutionContext.create()` (with `TYPE_CHECKING` at module scope) instead of importing `jasyn.configuration.settings` at module import time in `jasyn.core`.
- **Rationale**: Prevents circular imports whether callers import `jasyn.core`, `jasyn.configuration`, or `jasyn.storage` first.

## ADR-005: Read-Only SQLite via `mode=ro&immutable=1` + `PRAGMA query_only = ON`

- **Decision**: Default SQLite read-only connections to URI `mode=ro&immutable=1` and execute `PRAGMA query_only = ON`.
- **Rationale**: Guarantees historical SQLite databases and their sidecars are never created, locked, or modified. Verified against live databases outside protected directories and synthetic write-attempt tests.

## ADR-006: `unittest`-Compatible Test Suite Configured for `pytest`

- **Decision**: Write Stage 1 tests using stdlib `unittest.TestCase` while configuring `[tool.pytest.ini_options]`, `[tool.coverage.*]`, `[tool.ruff]`, and `[tool.mypy]` in `pyproject.toml`.
- **Rationale**: Enables immediate execution of all 43 tests without installing `pytest`, and seamless adoption once dev tools are approved.

## ADR-007: Strict Separation of Source Data, Code, Studies, Outputs, and Reports

- **Decision**: Maintain `data/` (read-only), `src/jasyn/` (reusable software), `research/` (study protocols & findings), `outputs/` (new derived datasets, logs, provenance), and `reports/` (audit/stage reports).
- **Rationale**: Enforced programmatically in `ProjectPaths.assert_writable()` and `configuration.validation.validate_settings()`.
