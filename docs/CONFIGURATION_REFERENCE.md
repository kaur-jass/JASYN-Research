# Configuration Reference

Configuration is managed by `jasyn.configuration.settings.load_settings` and
validated by `jasyn.configuration.validation.validate_settings`.

## Precedence (Lowest to Highest)

1. Safe built-in defaults.
2. Configuration file (explicit `config_file` argument or `JASYN_CONFIG_FILE`).
3. Environment variables (`JASYN_*`).
4. Explicit `overrides` mapping passed in Python.

Supported configuration file formats: `.json` and `.toml` (`tomli` on Python 3.10;
stdlib `tomllib` on Python 3.11+).

## Settings Schema

| Section / Key | Env Variable | Default | Validation Rule |
| --- | --- | --- | --- |
| `environment` | `JASYN_ENVIRONMENT` | `"development"` | Must be one of `development`, `testing`, `research`, `production`. |
| `paths.data_dir` | `JASYN_DATA_DIR` | `"data"` | Resolved relative to project root if not absolute. |
| `paths.outputs_dir` | `JASYN_OUTPUTS_DIR` | `"outputs"` | Must **not** reside inside `paths.data_dir`. |
| `paths.reports_dir` | `JASYN_REPORTS_DIR` | `"reports"` | Must **not** reside inside `paths.data_dir`. |
| `paths.research_dir` | `JASYN_RESEARCH_DIR` | `"research"` | Must **not** reside inside `paths.data_dir`. |
| `logging.level` | `JASYN_LOG_LEVEL` | `"INFO"` | `DEBUG`, `INFO`, `WARNING`, `ERROR`, or `CRITICAL`. |
| `logging.json_format` | `JASYN_LOG_JSON` | `false` | Boolean (`true/false/1/0/yes/no/on/off`). |
| `logging.sensitive_fields` | — | Default redaction set | Iterable of lowercase field names. |
| `storage.csv_encoding` | — | `"utf-8-sig"` | Must be a valid Python codec. |
| `storage.jsonl_encoding` | — | `"utf-8"` | Must be a valid Python codec. |
| `storage.jsonl_chunk_size_bytes` | — | `1048576` | Positive integer. |
| `storage.sqlite_immutable` | `JASYN_SQLITE_IMMUTABLE` | `true` | Boolean. |
| `storage.allow_malformed_jsonl` | `JASYN_ALLOW_MALFORMED_JSONL` | `false` | Boolean. |

Root discovery also recognizes `JASYN_PROJECT_ROOT`. Unknown top-level config
sections fail fast with `ConfigurationError`. No secrets are committed to source
code or default settings.
