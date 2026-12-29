# Stage 2 Test Results

Date: `2026-12-29`
Environment: `C:\Desktop\Jasyn2\.venv\Scripts\python.exe` (`Python 3.10.0`)

## Standard-Library `unittest` + `coverage`

Command:
```powershell
$env:PYTHONPATH='C:\Desktop\Jasyn2\src'
C:\Desktop\Jasyn2\.venv\Scripts\coverage.exe run -m unittest discover -s C:\Desktop\Jasyn2\tests -v
C:\Desktop\Jasyn2\.venv\Scripts\coverage.exe report --show-missing
```

- **Stage 1 revalidation run**: `43 / 43` passed (`1.094s`).
- **Stage 2 full run (existing + 10 new `test_data_quality.py` tests, including live `zstandard` multi-frame `.zst` test)**:
  - **`53 / 53` passed, `0` failed, `0` errors (`1.204s`)**.
  - Total statement + branch coverage across `src/jasyn/`: **`86%`** (`1,829` statements, `200` missed; `514` branches, `103` partial).

| Module Group | Coverage |
| --- | ---: |
| `jasyn.core.*` | `84%` – `100%` |
| `jasyn.configuration.*` | `83%` – `100%` |
| `jasyn.storage.*` | `72%` – `100%` |
| `jasyn.data_quality.*` | `80%` – `100%` |
| **Overall** | **`86%`** |

## Static Typing (`mypy --strict`)

Command: `C:\Desktop\Jasyn2\.venv\Scripts\mypy.exe C:\Desktop\Jasyn2\src\jasyn`
- Initial run: `2` unused `# type: ignore` comments (`settings.py:107`, `file_readers.py:145`) — fixed.
- Final run: **`Success: no issues found in 26 source files`**.

## `pytest 9.2.0` (Upstream Tool Defect)

Command: `C:\Desktop\Jasyn2\.venv\Scripts\python.exe -m pytest --cov=jasyn --cov-report=term-missing -v`
- Result: **Internal error in `pytest 9.2.0` during session start** (`AttributeError: 'NodeId' object has no attribute '_str_cache'`). Zero project test failures — logged as `ISS-202` in [STAGE_2_UNRESOLVED_ISSUES.md](STAGE_2_UNRESOLVED_ISSUES.md). All 53 tests ran and passed via `unittest` + `coverage`.

## `ruff 0.17.8` Lint Check

- Initial run: `57` style items (`11` auto-fixable, fixed via `--fix`).
- Post-fix run: **`44` remaining style-only items** (primarily `E501` line length > 100 chars and `SIM117` nested `with` contexts). Zero correctness or undefined-name errors. Logged as `ISS-203`.
