# Data Protection Verification — Stage 1

Verification date: `2026-12-29`

## Original Data Integrity Check

| Check | Pre-Stage-1 Baseline | Post-Stage-1 Verification | Result |
| --- | --- | --- | --- |
| Total files under `data/` | `179` | `179` | UNCHANGED |
| Total bytes under `data/` | `6,769,979,503` | `6,769,979,503` | UNCHANGED |
| Most recent `LastWriteTimeUtc` | `24-12-2026 21:21:51` (`phase9_candidates.sqlite-shm`) | `24-12-2026 21:21:51` (`phase9_candidates.sqlite-shm`) | UNCHANGED |
| Original files renamed / moved / deleted | — | `0` | PASS |
| Original SQLite sidecars created or altered | — | `0` | PASS |

## Restricted File Access Confirmation

- No restricted unblinding key file was opened, read, hashed, copied, or executed.
- No file inside `checkpoints/` or `backups/` was opened, read, or hashed.
- No individual reviewer sheet (`*_R1.csv`, `*_R2.csv`, `phase10_reviewer_R1.csv`, `phase10_reviewer_R2.csv`) was opened, read, or hashed.
- `PROJECT_FILE_INVENTORY.csv` recorded filesystem metadata only for all 18 excluded files.

## Exact List of 18 Excluded Files (Rule-Verified)

| Relative Path | Rule ID |
| --- | --- |
| `data/processed/annotation/pilot_20_key_DO_NOT_SHARE_WITH_REVIEWERS.csv` | `exact_excluded_path` |
| `data/processed/phase10_validation/checkpoints/phase10_unblinding_key_231.csv` | `exact_excluded_path` |
| `data/processed/phase9_prohibited_marketplace/checkpoints/phase9_human_review_unblinding_key.csv` | `exact_excluded_path` |
| `data/processed/phase10_validation/checkpoints/backups/phase10_final_adjudication_82.pre_esc_reconcile.bak.csv` | `protected_dir:backups` |
| `data/processed/phase10_validation/checkpoints/backups/phase10_final_adjudication_82.pre_finalisation.bak.csv` | `protected_dir:backups` |
| `data/processed/phase10_validation/checkpoints/backups/phase10_final_human_validated_231.pre_esc_reconcile.bak.csv` | `protected_dir:backups` |
| `data/processed/phase10_validation/checkpoints/backups/phase10_research_findings.pre_completion.bak.md` | `protected_dir:backups` |
| `data/processed/phase10_validation/checkpoints/backups/README.pre_phase10_completion.bak.md` | `protected_dir:backups` |
| `data/processed/phase9_prohibited_marketplace/checkpoints/phase9_candidates.sqlite` | `protected_dir:checkpoints` |
| `data/processed/phase9_prohibited_marketplace/checkpoints/phase9_candidates.sqlite-shm` | `protected_dir:checkpoints` |
| `data/processed/phase9_prohibited_marketplace/checkpoints/phase9_candidates.sqlite-wal` | `protected_dir:checkpoints` |
| `data/processed/phase9_prohibited_marketplace/checkpoints/stage_ab_checkpoint.json` | `protected_dir:checkpoints` |
| `data/processed/annotation/human_annotation_pilot_20_R1.csv` | `protected_token:_r1.csv` |
| `data/processed/annotation/human_annotation_pilot_20_R2.csv` | `protected_token:_r2.csv` |
| `data/processed/phase10_main_annotation/human_annotation_240_R1.csv` | `protected_token:_r1.csv` |
| `data/processed/phase10_main_annotation/human_annotation_240_R2.csv` | `protected_token:_r2.csv` |
| `data/processed/phase10_validation/phase10_reviewer_R1.csv` | `protected_token:reviewer_r1` |
| `data/processed/phase10_validation/phase10_reviewer_R2.csv` | `protected_token:reviewer_r2` |

## Live Discovery Leak Test

- `DatasetRegistry.discover_from_directory(data_dir)`: **161 allowed**, **18 excluded**, **0 leaked**.
- Synthetic unit tests (`test_data_protection.py`, `test_file_readers.py`, `test_sqlite_readonly.py`, `test_provenance.py`, `test_dataset_registry.py`): **ALL PASS**.
