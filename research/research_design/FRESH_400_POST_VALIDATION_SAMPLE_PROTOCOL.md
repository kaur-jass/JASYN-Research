# Fresh 400-Post Validation Sample Protocol

Implemented in `src/jasyn/validation/validation_sampler.py`.

- **Targets (`seed = 202605`)**: `100` `structured_inscription`, `100` `candidate_service_offer`, `100` `ambiguous_mixed`, `100` `random_background` (`400` total).
- **Sampling frame**: Deterministic read-only scan of the first `15,000` posts per archived month (`2026-02..10`, `135,000` total frame cap), deduplicated by `source_post_id`.
- **Independence**: Completely independent of restricted historical R1/R2 sheets, unblinding keys, checkpoints, and backups (zero overlap checks performed against restricted files).
- **Strict blinding**: `outputs/validation/ANNOTATION_TEMPLATE.csv` intentionally **omits** `sampling_stratum` and any parser predictions. Stratum labels and selection probabilities reside exclusively in `VALIDATION_SAMPLE_MANIFEST.json`.
- **Zero fabricated labels**: `annotation_status = "pending_human_annotation"` and `human_annotations_completed = 0` in `VALIDATION_SAMPLE_STATUS.json`.
