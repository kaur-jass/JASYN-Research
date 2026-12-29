# Stage 1 Test Results

Execution date: `2026-12-29`
Python interpreter: `C:\Program Files\Python310\python.exe` (`Python 3.10.0`)

## Initial Run & Fixes

The first run (`43 tests`, `0.753s`) surfaced two test-harness bugs (zero bugs
in `src/jasyn/`):

1. `tests/test_paths.py`: `_create_mock_project()` omitted
   `root.mkdir(parents=True, exist_ok=True)` (4 errors).
2. `tests/test_package_imports.py`: passing a minimal `env={"PYTHONPATH": ...}`
   stripped Windows system variables required by Python initialization (5
   subprocess failures). Fixed by copying `os.environ.copy()`.

## Final Test Run

Command:

```powershell
$env:PYTHONPATH='C:\Desktop\Jasyn2\src'; python -m unittest discover -s C:\Desktop\Jasyn2\tests -v
```

Result: **Exit code 0 — `Ran 43 tests in 1.220s — OK`**

| Test Module | Tests | Status |
| --- | ---: | --- |
| `test_configuration.py` | 8 | PASS |
| `test_data_protection.py` | 5 | PASS |
| `test_dataset_registry.py` | 3 | PASS |
| `test_execution_context.py` | 1 | PASS |
| `test_file_readers.py` | 6 | PASS |
| `test_logging.py` | 4 | PASS |
| `test_package_imports.py` | 2 | PASS |
| `test_paths.py` | 7 | PASS |
| `test_provenance.py` | 4 | PASS |
| `test_sqlite_readonly.py` | 3 | PASS |
| **Total** | **43** | **43 passed, 0 failed, 0 errors** |

## Live Read-Only Verification Check

Executed via `jasyn.storage.DatasetRegistry`, `jasyn.storage.sqlite.inspect_sqlite_schema`,
and `jasyn.storage.file_readers` against `C:\Desktop\Jasyn2\data`:

- `Allowed datasets discovered: 161`
- `Protected key files leaked into registry: 0`
- `Protected checkpoint/R1/R2 leaked: 0`
- `jasyn_catalog.sqlite` tables: `['author_presence', 'posts']`, journal: `delete`
- `phase1_ids.sqlite` tables: `['comment_ids', 'post_ids', 'thread_post_ids']`, journal: `delete`
- `interactions_aggregated.sqlite` tables: `['global_edges', 'monthly_edges', 'node_degrees', 'weekly_edges']`, journal: `delete`
- `data/raw/posts.json` prefix-streamed keys verified (19 keys; file not loaded into memory).
- `data/processed/cleaned/agents_cleaned.csv` header verified (9 columns).

## Static Analysis Tools Status

`pytest`, `pytest-cov`, `ruff`, and `mypy` are configured in `pyproject.toml`
but not installed in this environment; they were therefore **not executed**
during Stage 1.
