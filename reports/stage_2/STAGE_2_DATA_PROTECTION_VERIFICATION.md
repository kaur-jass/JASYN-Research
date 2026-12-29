# Stage 2 Data Protection Verification

Verification date: `2026-12-29`

## Source-Data Immutability Check

| Check | Pre-Stage-2 Baseline | Post-Stage-2 Verification | Result |
| --- | --- | --- | --- |
| Total files under `data/` | `179` | `179` | **UNCHANGED** |
| Total bytes under `data/` | `6,769,979,503` | `6,769,979,503` | **UNCHANGED** |
| Newest `LastWriteTimeUtc` inside `data/` | `24-12-2026 21:21:51` (`phase9_candidates.sqlite-shm`) | `24-12-2026 21:21:51` (`phase9_candidates.sqlite-shm`) | **UNCHANGED** |
| SQLite sidecars created or altered | `0` | `0` | **PASS** |
| Audit files written inside `data/` | `0` | `0` | **PASS** |

## Restricted-Resource Exclusion Confirmation

- All **18 restricted/protected files** remained strictly blocked by `ProtectionPolicy`:
  - `3` exact unblinding/key files
  - `5` historical backup files in `checkpoints/backups/`
  - `4` checkpoint files in `phase9_prohibited_marketplace/checkpoints/` (`phase9_candidates.sqlite`, `-shm`, `-wal`, `stage_ab_checkpoint.json`)
  - `6` individual reviewer R1/R2 sheets
- Zero restricted files were opened, read, hashed, copied, executed, or extracted.
- `DatasetRegistry` confirmed `161` accessible / `18` excluded / `0` leaked both before and during Stage 2 audits.
- All audit scripts, checkpoints, logs, and provenance registries wrote strictly under `outputs/` and `reports/stage_2/`.

## SQLite Read-Only Enforcement Verification

All 3 accessible SQLite databases (`jasyn_catalog.sqlite`, `phase1_ids.sqlite`, `interactions_aggregated.sqlite`) were opened exclusively via `jasyn.storage.sqlite.open_sqlite_readonly` using URI `mode=ro&immutable=1` + `PRAGMA query_only = ON`. No mutating SQL statements were executed.
