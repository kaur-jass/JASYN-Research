# Stage 4 Method & Pipeline Validation Report

## Automated QA Execution
- **Baseline before Stage 4**: `pytest -q` → `58 passed in 1.74s`.
- **Post-Stage-4 suite**: `C:\Desktop\Jasyn2\.venv\Scripts\python.exe -m pytest --cov=jasyn --cov-report=term-missing -q` → **`63 passed in 2.44s`**, total branch+statement coverage **`87%`** (`research_design`: `81%–100%`).
- **`mypy --strict src/jasyn`**: **`Success: no issues found in 37 source files`**.
- **`ruff` (`src/jasyn/research_design` + `tests/test_research_design.py`)**: `2` minor style items (line length).

## Non-Outcome-Bearing Design Validations
- `validate_variable_dictionary`: `28` unique variables, `valid=True`.
- `validate_hypothesis_register`: `18` unique IDs, all mandatory confirmatory fields present (`valid=True`).
- `validate_null_models`: `7` unique null models (`valid=True`).
- `validate_sampling_plan`: `4` investigation blocks validated (`valid=True`).
- `validate_analysis_plan`: `6` cross-referenced SAPs verified (`0` dangling hypothesis or null IDs).
- `validate_preregistration_markdown`: **`3 / 3` drafts passed** (`has_draft_banner=True`, `missing_sections=[]`).
- **Synthetic `NM-01` rewiring smoke test** (`40` directed edges, `200` swaps, seed `42`): `sum_out_eq_sum_in=True`, `degree_conservation_ok=True`, `degree_sequences_equal=True`, deterministic across runs.
