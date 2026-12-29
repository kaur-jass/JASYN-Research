# Analytical Pipeline Architecture & Provenance Specification

## Reusable Flow (`src/jasyn/pipeline.py`)
1. `ExecutionContext.create()` (paths, validated settings, `ProtectionPolicy`, redacted logger, `ProvenanceRegistry`).
2. `jasyn.storage` read-only streaming readers & SQLite URIs (`mode=ro&immutable=1` + `PRAGMA query_only = ON`).
3. `jasyn.ingestion` canonical post normalization (`v1.0.0`) & authoritative `InteractionsLoader`.
4. `jasyn.parsing` deterministic MBC-20 parser (`v1.0.0`).
5. `jasyn.null_models` all 7 registered null models (`NM-01`–`NM-07`, `v1.0.0`).
6. `jasyn.robustness` shared `F` layer (`v1.0.0`).
7. `jasyn.validation` fresh blinded `400`-post sampler (`v1.0.0`).
8. Output validation & append-only provenance manifests under `outputs/`.

Every pipeline run preserves deterministic seeds, software/parser/null-model versions, record & rejection counts, and explicit `empirical_hypothesis_testing_performed: false` guard flags during Stage 5.
