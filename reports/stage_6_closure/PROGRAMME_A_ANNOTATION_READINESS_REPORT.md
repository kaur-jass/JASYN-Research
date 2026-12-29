# Programme A Annotation Readiness Report

**Programme A Confirmatory Status:** **`BLOCKED` — `0 / 400` human annotations completed.**
**Machine-readable manifest:** [ANNOTATION_READINESS_MANIFEST.json](../../outputs/stage_6_closure/programme_a_annotation/ANNOTATION_READINESS_MANIFEST.json).
**Standalone protocol:** [PROGRAMME_A_BLINDED_ANNOTATION_PROTOCOL.md](../../research/agent_economies/PROGRAMME_A_BLINDED_ANNOTATION_PROTOCOL.md).

## 1. Blinded Sample Verification (`400 / 400` Validated)

| Check | Result | Status |
| --- | --- | --- |
| Source template (`ANNOTATION_TEMPLATE_EXPANDED_400.csv`) | `400` rows, `400` unique `sample_id`s, `400` unique `source_post_id`s | **PASS** |
| SHA-256 of source template | `6438d2fc1f558ce57908777f1d293be10f3bff33e10c62c9870cb6a9072d114e` | Verified |
| Forbidden leak columns (`sampling_stratum`, parser labels) | **`0` present** | **PASS** |
| Pre-filled reviewer fields | **`0` non-empty rows** | **PASS** |
| Protected Stage 1–2 R1/R2/unblinding keys accessed | **`0`** | **PASS** |

*(Internal sampling strata composition kept strictly in manifest, NOT exposed in reviewer sheets: `100` `structured_inscription`, `100` `candidate_service_offer`, `100` `ambiguous_mixed` [`61` Stage 5 + `39` Stage 6], `100` `random_background`.)*

## 2. Independent Dual-Reviewer Copies Prepared

- `REVIEWER_1_BLINDED_400.csv` — SHA-256: `6438d2fc1f558ce57908777f1d293be10f3bff33e10c62c9870cb6a9072d114e` (`0 / 400` labeled)
- `REVIEWER_2_BLINDED_400.csv` — SHA-256: `6438d2fc1f558ce57908777f1d293be10f3bff33e10c62c9870cb6a9072d114e` (`0 / 400` labeled)
- Byte-identical blank copies confirmed (`copies_byte_identical = true`).
- **Inter-rater agreement:** **NOT computed** (zero fake labels generated; blocked until both independent human reviewers return completed sheets).

## 3. Automated Validation Readiness

`jasyn.research.annotation_workflow` (`validate_annotation_sheet`, `validate_dual_reviewer_agreement`) is implemented and unit-tested (`test_annotation_validator_rejects_leaks_duplicates_and_copies`) to check:
- Missing/duplicate `sample_id`s, invalid labels outside the 7-class taxonomy, missing mandatory fields, forbidden leak columns, SHA-256 non-identity (independence guard), unweighted Cohen's κ, category-specific positive agreement, and adjudication queue export.

## 4. Go / No-Go Decision for Programme A Confirmatory Analysis

**NO-GO (BLOCKED).** Programme A confirmatory testing cannot start until:
1. Two independent human reviewers complete `REVIEWER_1_BLINDED_400.csv` and `REVIEWER_2_BLINDED_400.csv`.
2. Automated validation and disagreement adjudication complete.
3. `ISS-502` (`mbc20.xyz/skill.md` official `op:"link"` spec) is verified directly outside the offline sandbox.
4. Programme A's draft preregistration is locked with SHA-256.
