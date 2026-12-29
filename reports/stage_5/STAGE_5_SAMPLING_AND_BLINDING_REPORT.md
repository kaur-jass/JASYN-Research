# Stage 5 Sampling and Blinding Report

Artifacts: [VALIDATION_SAMPLE_MANIFEST.json](../../outputs/validation/VALIDATION_SAMPLE_MANIFEST.json), [ANNOTATION_TEMPLATE.csv](../../outputs/validation/ANNOTATION_TEMPLATE.csv), [VALIDATION_SAMPLE_STATUS.json](../../outputs/validation/VALIDATION_SAMPLE_STATUS.json).

## Sampling Frame & Shortfall
- **Deterministic frame**: First `15,000` posts per archived month (`2026-02..10`, `135,000` posts scanned read-only; `seed = 202605`).
- **Frame sizes observed**: `structured_inscription`: `2,852`, `candidate_service_offer`: `658`, `ambiguous_mixed`: **`61`**, `random_background`: `131,429`.
- **Selected**: **`361 / 400`** (`100` / `100` / **`61`** / `100`).
- **Honest shortfall (`ISS-501`)**: **`39` posts short in `ambiguous_mixed`** because only `61` eligible `ambiguous_mixed` posts appeared inside the `135,000`-post deterministic scan cap. Rather than altering the stratum definition or substituting records silently, the shortfall is reported honestly; expanding the monthly scan cap (e.g., to `50,000`/month or full frame) before human review will close the gap cleanly.

## Independence & Blinding Verification
- **Zero restricted files accessed**: Independent of all historical R1/R2 sheets, unblinding keys, checkpoints, and backups.
- **Blinding enforced**: `ANNOTATION_TEMPLATE.csv` contains **only** `sample_id`, `source_post_id`, `created_at_utc`, `title`, `content`, and blank reviewer columns (`reviewer_label`, `uncertainty_flag`, `mixed_content_flag`, `notes`). **Neither `sampling_stratum` nor parser predictions appear in the worksheet.**
- **Zero fabricated labels**: `human_annotations_completed = 0`; `inter_rater_agreement_available = false`.
