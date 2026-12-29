# Data Protection Policy

## Core Mandate

All historical research material under `data/` is **strictly read-only**.
Protected files must never be opened, read, hashed, copied, executed, logged, or
included in ordinary dataset discovery or tests.

## Exclusion Layers (`jasyn.core.data_protection.ProtectionPolicy`)

Every policy decision runs lexically on normalized POSIX paths without opening
the target file.

| Layer | Rule ID | Current Policy |
| --- | --- | --- |
| 1. Exact path exclusions | `exact_excluded_path` | 3 known unblinding/key files (see below). |
| 2. Protected directory segments | `protected_dir:<name>` | `checkpoints`, `backups` (pruned before `os.walk` descent). |
| 3. Excluded extensions | `protected_ext:<ext>` | `.sqlite-wal`, `.sqlite-shm`, `.sqlite-journal`, `.key`, `.pem`. |
| 4. Restricted filename tokens | `protected_token:<tok>` | `unblinding`, `do_not_share`, `_key_`, `reviewer_key`, `reviewer_r1`, `reviewer_r2`, `_r1.csv`, `_r2.csv`. |
| 5. Optional allowlist prefixes | `outside_allowlist` | Restricts discovery strictly to explicitly permitted directory prefixes when supplied. |

### Exact Restricted Key Files (Metadata Only Recorded)

1. `data/processed/annotation/pilot_20_key_DO_NOT_SHARE_WITH_REVIEWERS.csv`
2. `data/processed/phase10_validation/checkpoints/phase10_unblinding_key_231.csv`
3. `data/processed/phase9_prohibited_marketplace/checkpoints/phase9_human_review_unblinding_key.csv`

### Additional Protected Files Excluded in Stage 1 (15 files)

- 5 historical backup files inside `data/processed/phase10_validation/checkpoints/backups/`
- 4 checkpoint files inside `data/processed/phase9_prohibited_marketplace/checkpoints/`
  (including `phase9_candidates.sqlite` and its active `-shm`/`-wal` sidecars)
- 6 individual reviewer annotation sheets (`*_R1.csv`, `*_R2.csv`, `phase10_reviewer_R1.csv`, `phase10_reviewer_R2.csv`)

Total: **18 excluded files** (30,518,376 bytes); **161 accessible read-only files** (6,739,461,127 bytes).

## Enforcement Points

- `jasyn.storage.file_readers` calls `policy.assert_allowed(...)` before opening any file.
- `jasyn.storage.sqlite` calls `policy.assert_allowed(...)`, opens with URI `mode=ro&immutable=1`, and executes `PRAGMA query_only = ON`.
- `jasyn.storage.dataset_registry.DatasetRegistry.discover_from_directory` prunes protected directories during traversal.
- `jasyn.core.provenance.InputDatasetRef.from_path` blocks protected files before `stat()` or hashing.
- `jasyn.core.logging.SensitiveDataRedactionFilter` redacts reviewer/key/token fields from log messages and JSON context payloads.
- `jasyn.configuration.validation.validate_settings` forbids placing `outputs_dir`, `reports_dir`, or `research_dir` inside `data_dir`.
- `jasyn.core.paths.ProjectPaths.assert_writable` raises `ReadOnlyViolationError` for any path resolving inside `data_dir`.
- `jasyn.data_quality.audit_metrics.AuditCheckpointLog` rejects checkpoint paths inside `data_dir` and stores execution metadata only (never restricted contents).
- `jasyn.data_quality.archive_inventory`, `dataset_completeness`, and `interaction_coverage` route all reads through `ProtectionPolicy.assert_allowed(...)` and read-only SQLite connections.

Stage 2 revalidation confirmed `179` files (`6,769,979,503` bytes) unchanged and `18 / 18` protected files excluded with `0` leaks. See [STAGE_2_DATA_PROTECTION_VERIFICATION.md](../reports/stage_2/STAGE_2_DATA_PROTECTION_VERIFICATION.md).
