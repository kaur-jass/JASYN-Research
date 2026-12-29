# Provenance and Reproducibility Specification

Built directly on `jasyn.core.provenance` (`InputDatasetRef`, `ProvenanceRecord`, `ProvenanceRegistry`) — zero duplicate provenance framework introduced.

## Mandatory Metadata Recorded Per Derived Output
- `record_id`, `run_id`, `executed_at_utc`, `code_version` (`jasyn.__version__`).
- Version stamps: `CANONICAL_POST_SCHEMA_VERSION = "1.0.0"`, `PARSER_VERSION = "1.0.0"`, `NULL_MODELS_VERSION = "1.0.0"`, `ROBUSTNESS_VERSION = "1.0.0"`, `SAMPLER_VERSION = "1.0.0"`.
- Source dataset refs (`InputDatasetRef`, protection-policy gated — never opens or hashes restricted inputs).
- Input window, random seed, output record count, rejected record count, validation status.
- Append-only JSONL storage strictly outside `data/` (`outputs/provenance/stage5_provenance.jsonl`).
