# Testing and Quality Assurance

## Safety Rules

- All tests use synthetic temporary data created inside `tempfile.TemporaryDirectory()`.
- Never reference restricted annotation files or unblinding keys in tests.
- Never execute historical research scripts.
- Never write into `data/` during test runs.

## Test Execution

### Currently Available (Standard Library)

```powershell
$env:PYTHONPATH = "C:\Desktop\Jasyn2\src"
python -m unittest discover -s C:\Desktop\Jasyn2\tests -v
```

### Configured for Future Environments (`pyproject.toml`)

Once optional dev tools (`pytest`, `pytest-cov`, `ruff`, `mypy`) are approved and
installed:

```powershell
pytest
pytest --cov=jasyn --cov-report=term-missing
ruff check src tests
ruff format --check src tests
mypy src/jasyn
```

## Stage 1 Coverage Matrix

| Test Module | Areas & Edge Cases Covered |
| --- | --- |
| `test_package_imports.py` | Isolated subprocess imports across import orders; version exposure. |
| `test_paths.py` | Nested discovery, CWD independence, `JASYN_PROJECT_ROOT`, invalid markers, read-only guards, output dir creation without touching `data/`. |
| `test_configuration.py` | Defaults, JSON/TOML loading, precedence, invalid env/log level/bool/encoding/chunk size, missing file, unknown section, `outputs_dir` inside `data_dir`. |
| `test_logging.py` | Nested/inline sensitive-field redaction, JSONL file + console output, namespacing, invalid level. |
| `test_data_protection.py` | Exact restricted keys, protected dirs/tokens/extensions, allowlists, directory pruning during traversal. |
| `test_provenance.py` | Protected-input blocking prior to hashing, streaming SHA-256 on allowed synthetic files, round-trip persistence, read-only guard, invalid status, malformed JSONL. |
| `test_execution_context.py` | Full context creation, output directory setup, run metadata, handler cleanup. |
| `test_file_readers.py` | CSV header/streaming/duplicates/missing columns/empty/missing, JSONL malformed skipping & strict raising, `.gz`/`.bz2`/`.xz`/`.zst`/unsupported extensions, JSON array prefix inspection, protection blocking. |
| `test_sqlite_readonly.py` | Read-only SELECT, blocked INSERT/CREATE, schema inspection (tables/columns/indexes/views), missing & protected DB rejection. |
| `test_dataset_registry.py` | Metadata-only discovery excluding protected files, protected root rejection, role classification. |
