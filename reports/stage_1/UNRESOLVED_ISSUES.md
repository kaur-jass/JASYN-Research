# Unresolved Issues — Stage 1

| ID | Severity | Issue | Impact | Recommended Resolution |
| --- | --- | --- | --- | --- |
| ISS-001 | High (for Stage 2) | `zstandard` package and `zstd` CLI are not installed. | Cannot decompress or stream the 18 `.jsonl.zst` files in `data/history/posts/` and `data/history/comments/` yet. | Approve a dedicated venv and install `zstandard` prior to Stage 2 archive inspection. |
| ISS-002 | Medium | `pytest`, `pytest-cov`, `ruff`, and `mypy` are not installed. | Quality gates are configured in `pyproject.toml` but only stdlib `unittest` ran in Stage 1 (43/43 pass). | Install dev extras (`[dev]`) in a dedicated venv when approved. |
| ISS-003 | Medium | `setuptools 57.4.0` is older than PEP 621 requirement `>=61.0`. | `pip install -e .` cannot build directly from the current global Python environment. | Use `PYTHONPATH=C:\Desktop\Jasyn2\src` now; upgrade `setuptools` inside a dedicated venv later. |
| ISS-004 | Low | No `.git` repository initialized in `C:\Desktop\Jasyn2`. | Provenance records reference `jasyn.__version__` (`0.1.0`) rather than immutable commit SHAs. | Initialize Git with a `.gitignore` excluding `data/` and `outputs/` once approved. |
| ISS-005 | Info | `phase9_candidates.sqlite` sits in a protected `checkpoints/` directory with `-shm`/`-wal` sidecars. | Schema not inspected in Stage 1 to avoid touching checkpoints or sidecars. | Keep excluded unless explicitly authorized for a controlled read-only audit in Stage 2+. |
| ISS-006 | Info (Domain) | `phase7_temporal_summary.json` notes zero historical posts for `2026-11`, and raw-only posts in `2026-01`, `2026-11`, `2026-12` lacking comment archives. | Relevant for temporal/diffusion analyses in later stages. | Investigate thoroughly in Stage 2 (Data Inventory and Sufficiency Audit). |
