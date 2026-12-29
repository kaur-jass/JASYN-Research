# Stage 2 Dependency Audit

Date: `2026-12-29`

## Environment Isolation
- **Global Python (`C:\Program Files\Python310\python.exe`, `3.10.0`)**: **0 packages installed, upgraded, or modified.**
- **Dedicated Project Venv (`C:\Desktop\Jasyn2\.venv\`, `Python 3.10.0`)**: Created cleanly and excluded from Git via `.gitignore`.

## Packages Installed in `.venv`

Command used:
```powershell
C:\Desktop\Jasyn2\.venv\Scripts\python.exe -m pip install --upgrade pip setuptools zstandard pytest pytest-cov ruff mypy
```

| Package | Installed Version (`.venv`) | Purpose |
| --- | --- | --- |
| `zstandard` | `0.25.0` | Streaming `.jsonl.zst` archive decompression (zero disk extraction) |
| `pytest` | `9.2.0` | Test runner (hit upstream `NodeId._str_cache` crash; see `ISS-202`) |
| `pytest-cov` | `7.1.0` | Coverage plugin |
| `coverage` | `7.16.2` | Used directly with `unittest` (`86%` total coverage) |
| `ruff` | `0.17.8` | Lint/format checks |
| `mypy` | `2.5.0` | Strict static type checking (`0` errors in `26` files) |
| `setuptools` | `84.2.1` | PEP 621 build backend (`>=61.0` satisfied in `.venv`) |
| `pip` | `26.3.1` | Upgraded from `21.2.3` inside `.venv` |
| `tomli` | `2.5.0` | TOML config parsing on Python 3.10 |
| `packaging` | `26.4` | Dependency of tooling |
| `exceptiongroup` | `1.3.2` | Dependency of pytest |
| `iniconfig` | `2.3.1` | Dependency of pytest |
| `pluggy` | `1.7.0` | Dependency of pytest |
| `colorama` | `0.4.6` | Dependency of pytest |
| `pygments` | `2.21.1` | Dependency of pytest |
| `pathspec` | `1.1.1` | Dependency of mypy |
| `librt` | `0.17.0` | Dependency of mypy |
| `typing-extensions` | `4.16.0` | Dependency of mypy |
| `ast-serialize` | `0.13.1` | Dependency of mypy |
| `mypy-extensions` | `1.2.0` | Dependency of mypy |

## Core Package Runtime Dependencies
`pyproject.toml` retains `dependencies = []` — all core, configuration, storage (non-`.zst`), and `data_quality` modules run on the Python standard library alone (`zstandard` is an optional extra for `.jsonl.zst`).

## Reproducibility
```powershell
python -m venv C:\Desktop\Jasyn2\.venv
C:\Desktop\Jasyn2\.venv\Scripts\python.exe -m pip install --upgrade pip setuptools zstandard pytest-cov ruff mypy
$env:PYTHONPATH = "C:\Desktop\Jasyn2\src"
C:\Desktop\Jasyn2\.venv\Scripts\coverage.exe run -m unittest discover -s C:\Desktop\Jasyn2\tests -v
```
