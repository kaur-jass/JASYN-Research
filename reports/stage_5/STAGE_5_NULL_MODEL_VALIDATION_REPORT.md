# Stage 5 Null-Model Validation Report

All **7** null models (`NM-01`–`NM-07`, `v1.0.0`) were implemented in `src/jasyn/null_models/models.py`, verified by `tests/test_null_models.py` (including failure/degenerate/missing-label tests), and recorded in [NULL_MODEL_TEST_RESULTS.json](../../outputs/null_models/NULL_MODEL_TEST_RESULTS.json).

- **Scope**: Synthetic validation graphs **only** (zero empirical hypothesis testing performed).
- **Results**: **`7 / 7` passed all mathematical invariants**, deterministic across fixed seeds (`42`–`48`), and verified to raise `NullModelError` on empty, duplicate, constant-weight, missing-bin, unswappable, or out-of-window inputs.
- **Caveat**: Swap-count completion does **not** guarantee full Markov-chain mixing on massive real-world graphs; Stage 6–8 runs should monitor `changed_fraction` and accepted/rejected ratios alongside multi-seed ensembles.
