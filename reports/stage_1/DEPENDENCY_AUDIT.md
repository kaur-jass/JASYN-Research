# Dependency Audit — Stage 1

Audit date: `2026-12-29`
Interpreter: `C:\Program Files\Python310\python.exe` (`Python 3.10.0`)
SQLite runtime (`sqlite3.sqlite_version`): `3.35.5`
Git CLI: `C:\Program Files\Git\cmd\git.exe`
`zstd` CLI: **Not found**

## Changes Made During Stage 1

- Packages installed: **0**
- Packages upgraded: **0**
- Packages downgraded: **0**
- Packages removed: **0**

## Core Package Runtime Dependencies

`pyproject.toml` declares `dependencies = []`. The Stage 1 foundation
(`jasyn.core`, `jasyn.configuration`, `jasyn.storage`) runs strictly on the
Python standard library.

## Relevant Installed Packages (Verified via `python -m pip list`)

| Package | Installed Version | Future / Optional Role |
| --- | --- | --- |
| `tomli` | `2.3.0` | TOML config loading on Python `<3.11` |
| `pydantic` | `2.11.3` | Optional schema validation in Stage 5+ |
| `jsonschema` | `4.25.1` | Optional JSON schema validation in Stage 5+ |
| `PyYAML` | `6.0.2` | Optional YAML protocol configs |
| `python-json-logger` | `4.0.0` | Installed; Stage 1 uses stdlib JSON formatter instead |
| `numpy` | `1.26.4` | Optional analytics (`[analytics]`) |
| `pandas` | `2.3.3` | Optional analytics (`[analytics]`) |
| `scipy` | `1.15.2` | Optional statistical tests (`[analytics]`) |
| `scikit-learn` | `1.6.1` | Optional modelling (`[analytics]`) |
| `SQLAlchemy` | `2.0.40` | Optional ORM/querying (`[analytics]`) |
| `matplotlib` | `3.10.1` | Optional visualization (`[visualization]`) |
| `seaborn` | `0.13.2` | Optional visualization (`[visualization]`) |
| `nltk` | `3.10.3` | Potential future NLP/text tooling |
| `setuptools` | `57.4.0` | **Older than `>=61.0` needed for PEP 621 `pyproject.toml` builds** |

## Missing Optional / QA Dependencies

| Dependency | Impact | Recommended Stage to Address |
| --- | --- | --- |
| `zstandard` | Required to stream 18 `.jsonl.zst` historical archives (~2.50 GiB compressed) | Stage 2 (before archive audit) |
| `pytest`, `pytest-cov` | Configured in `pyproject.toml`; `unittest` used as fallback in Stage 1 | Stage 2 or Stage 5 (inside a dedicated venv) |
| `ruff` | Configured in `pyproject.toml` for linting/formatting; not executed in Stage 1 | Stage 2 or Stage 5 |
| `mypy` | Configured in `pyproject.toml` for strict typing; not executed in Stage 1 | Stage 2 or Stage 5 |
| `setuptools>=61.0` | Needed before `pip install -e .` using PEP 621 `[project]` metadata | Dedicated venv setup |
