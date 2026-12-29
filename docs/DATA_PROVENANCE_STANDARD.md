# Data Provenance Standard

Every newly generated derived dataset or analytical artifact must be traceable via
an append-only JSONL provenance registry stored outside `data/` (default:
`outputs/provenance/provenance_registry.jsonl`).

## Required Fields (`jasyn.core.provenance.ProvenanceRecord`)

| Field | Type | Description |
| --- | --- | --- |
| `record_id` | `str` | Unique identifier for the provenance event. |
| `output_path` | `str` | POSIX path to the derived artifact (relative to project root where possible). |
| `transformation_description` | `str` | Human-readable summary of the processing step. |
| `code_version` | `str` | `jasyn.__version__` (or explicit pipeline version). |
| `executed_at_utc` | `str` | ISO-8601 UTC execution timestamp. |
| `inputs` | `tuple[InputDatasetRef, ...]` | Input references (`dataset_id`, `source_path`, `role`, optional `size_bytes`, optional `sha256`, optional `note`). |
| `configuration` | `dict[str, Any]` | Non-sensitive parameters governing the run. |
| `validation_status` | `str` | One of `pending`, `passed`, `failed`, `warning`, `skipped`. |
| `notes` | `str \| None` | Optional caveats or context. |

## Protection Invariant

`InputDatasetRef.from_path(...)` enforces `ProtectionPolicy.assert_allowed(...)`
**before** reading file metadata or computing SHA-256 digests. Restricted files
cannot be hashed or read to populate provenance records.

## Read-Only Enforcement

`ProvenanceRegistry` checks `ProjectPaths.is_read_only_path(...)` on construction
and before every write, preventing registries from ever being created inside `data/`.
