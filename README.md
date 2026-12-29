# JASYN Research 2.0

Reproducible, modular Python research platform supporting autonomous-agent
investigations across three primary programmes and six supporting investigations.

## Stage 1 Status

**Stage 1 (Project Foundation and Architecture) is complete.**

Implemented foundation packages live under `src/jasyn/`:

- `jasyn.core` — structured exceptions, working-directory-independent path discovery,
  read-only vs. writable path separation, explicit protected-resource exclusion policy,
  structured logging with sensitive-field redaction, append-only provenance tracking,
  and execution contexts.
- `jasyn.configuration` — typed, immutable settings loaded from built-in defaults,
  JSON/TOML files, environment variables, and explicit overrides with validation.
- `jasyn.storage` — protection-policy-gated streaming CSV, JSONL, compressed JSONL
  (`.gz`, `.bz2`, `.xz`; `.zst` interface awaiting optional `zstandard`),
  streaming JSON array prefix inspection, read-only SQLite access and schema
  inspection, and metadata-only dataset discovery.

Substantive analytical engines (economic relationship discovery, behavioural
diffusion, cross-community linkage, and supporting investigations) are **not yet
implemented** and are scheduled for Stages 5–9.

## Repository Layout

| Directory / File | Purpose |
| --- | --- |
| `src/jasyn/` | Reusable production Python package (`src` layout). |
| `data/` | Original historical research corpus (179 files, ~6.31 GiB). **Strictly read-only.** |
| `outputs/` | Separate writable output root (`derived/`, `logs/`, `provenance/`). |
| `research/` | Research-specific protocols, hypotheses, and findings (separate from `src/jasyn/`). |
| `tests/` | Safe synthetic unit test suite (`unittest`-compatible and `pytest`-configured). |
| `docs/` | Architecture, standards, governance, roadmap, and progress documentation. |
| `reports/` | Discovery inventories, architecture design records, and stage completion reports. |
| `pyproject.toml` | PEP 621 project metadata and `pytest`, `ruff`, `mypy`, and `coverage` settings. |

## Running the Safe Test Suite

No external packages are required to run the Stage 1 foundation or tests.

```powershell
$env:PYTHONPATH = "C:\Desktop\Jasyn2\src"
python -m unittest discover -s C:\Desktop\Jasyn2\tests -v
```

Note: `pytest`, `ruff`, `mypy`, `coverage`, and `zstandard` are not installed in
the current environment (`Python 3.10.0`). See
[DEPENDENCY_AUDIT.md](reports/stage_1/DEPENDENCY_AUDIT.md) and
[KNOWN_LIMITATIONS.md](docs/KNOWN_LIMITATIONS.md).

## Key Documentation

- [SOFTWARE_ARCHITECTURE.md](docs/SOFTWARE_ARCHITECTURE.md)
- [PROJECT_STRUCTURE.md](docs/PROJECT_STRUCTURE.md)
- [DATA_PROTECTION_POLICY.md](docs/DATA_PROTECTION_POLICY.md)
- [DATA_PROVENANCE_STANDARD.md](docs/DATA_PROVENANCE_STANDARD.md)
- [CONFIGURATION_REFERENCE.md](docs/CONFIGURATION_REFERENCE.md)
- [DEVELOPMENT_STANDARDS.md](docs/DEVELOPMENT_STANDARDS.md)
- [TESTING_AND_QUALITY_ASSURANCE.md](docs/TESTING_AND_QUALITY_ASSURANCE.md)
- [RESEARCH_SOFTWARE_BOUNDARIES.md](docs/RESEARCH_SOFTWARE_BOUNDARIES.md)
- [PROJECT_ROADMAP.md](docs/PROJECT_ROADMAP.md)
- [PROJECT_PROGRESS.md](docs/PROJECT_PROGRESS.md)
- [STAGE_1_COMPLETION_REPORT.md](reports/stage_1/STAGE_1_COMPLETION_REPORT.md)
