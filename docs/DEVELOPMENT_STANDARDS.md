# Development Standards

## Naming Conventions

| Entity | Convention | Examples |
| --- | --- | --- |
| Python modules | `snake_case.py`, responsibility-based | `data_protection.py`, `dataset_registry.py`, `file_readers.py` |
| Classes | `PascalCase` | `ProjectPaths`, `ProtectionPolicy`, `ProvenanceRegistry` |
| Functions / variables | `snake_case` | `discover_project_root`, `stream_jsonl` |
| Constants | `UPPER_SNAKE_CASE` | `DEFAULT_PROTECTED_EXACT_PATHS`, `VALID_ENVIRONMENTS` |
| Test files | `test_<responsibility>.py` | `test_sqlite_readonly.py`, `test_data_protection.py` |
| Documentation | Uppercase descriptive Markdown | `DATA_PROTECTION_POLICY.md`, `PROJECT_ROADMAP.md` |

Avoid generic or phase-stamped names such as `phase1.py`, `final_analysis.py`,
`new_script.py`, `misc.py`, or `temp.py`. Do not rename historical source files.

## Coding Standards

- Target **Python 3.10+** with `from __future__ import annotations`.
- Use explicit type annotations on all public functions, methods, and dataclasses.
- Prefer immutable (`frozen=True`) dataclasses for configuration, paths, schemas,
  policy decisions, and provenance records.
- Use focused functions with clear single responsibilities and concise docstrings.
- Raise typed subclasses of `jasyn.core.exceptions.JasynError` (never swallow
  protection or read-only errors).
- Embed no machine-specific absolute paths or secrets in library code.
- Use streaming I/O for large files; never load multi-gigabyte datasets into RAM.
- Keep `src/jasyn/` free of circular imports and external runtime dependencies
  unless justified in `pyproject.toml` and `DEPENDENCY_AUDIT.md`.

## Formatting & Static Checks (Configured in `pyproject.toml`)

- Line length: `100`
- Double quotes, space indentation
- Ruff rule sets: `E`, `F`, `I`, `N`, `W`, `UP`, `B`, `SIM`, `RUF`
- Mypy: `strict = true`, `python_version = "3.10"`
- Note: `ruff` and `mypy` are configured but not yet installed in the current
  Python environment.
