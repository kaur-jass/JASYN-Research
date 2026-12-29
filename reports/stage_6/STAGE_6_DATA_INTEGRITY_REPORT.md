# Stage 6 Data Integrity & Protection Verification Report

| Verification Check | Pre-Stage 6 Baseline | Post-Stage 6 Verified | Status |
| --- | --- | --- | --- |
| Files under `data/` | `179` | `179` | **UNCHANGED** |
| Total bytes under `data/` | `6,769,979,503` | `6,769,979,503` | **UNCHANGED** |
| Restricted files opened/read/hashed | `0` | `0` | **PASS** |
| SQLite sidecars created in `data/` | `0` | `0` | **PASS** |
| Prohibited `repeated_directed_edges_ge2.csv` used | No | No | **PASS** |
| Stage 4 `CROSS_COMMUNITY_RELATIONSHIPS_AND_PERSISTENCE.md` SHA-256 | `bdbd6661...48726043` | `bdbd6661...48726043` | **BYTE-IDENTICAL** |
| Stage 4 `ECONOMIC_INSCRIPTIONS_AND_DISCURSIVE_OFFERS.md` SHA-256 | `b4c9ae3c...f8df3e8` | `b4c9ae3c...f8df3e8` | **BYTE-IDENTICAL** |
| Stage 4 `OBSERVATIONAL_BEHAVIOURAL_RECURRENCE.md` SHA-256 | `1fc2669b...c27951e` | `1fc2669b...c27951e` | **BYTE-IDENTICAL** |
| Locked Stage 6 `CROSS_COMMUNITY_RELATIONSHIPS_AND_PERSISTENCE_v1.0.md` SHA-256 | `2c045703...c4cbe7a16` | `2c045703...c4cbe7a16` | **BYTE-IDENTICAL** |
| Stage 5 `outputs/validation/` overwritten | No | No | **PASS** |
| Stage 6 provenance log (`outputs/stage_6/provenance/stage6_cg_provenance.jsonl`) | — | `1,760` bytes | **PASS** |
| Unit tests (`pytest -q`) | `83` passed | **`91` passed in `2.15s`** | **PASS** |
| `mypy --strict src/jasyn/research` | — | **`0` errors (`4` files)** | **PASS** |

All Stage 6 outputs reside strictly under `outputs/stage_6/`, `outputs/preregistration/`, `research/preregistration/locked/`, `research/empirical/`, and `reports/stage_6/`.
