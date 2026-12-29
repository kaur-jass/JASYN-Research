"""Read-only storage access and dataset registry for JASYN Research 2.0."""

from jasyn.storage.dataset_registry import DatasetEntry, DatasetRegistry, classify_dataset_role
from jasyn.storage.file_readers import (
    inspect_json_array_prefix,
    read_csv_header,
    stream_compressed_jsonl,
    stream_csv_rows,
    stream_jsonl,
)
from jasyn.storage.sqlite import (
    ColumnInfo,
    DatabaseSchema,
    TableSchema,
    inspect_sqlite_schema,
    open_sqlite_readonly,
)

__all__ = [
    "ColumnInfo",
    "DatabaseSchema",
    "DatasetEntry",
    "DatasetRegistry",
    "TableSchema",
    "classify_dataset_role",
    "inspect_json_array_prefix",
    "inspect_sqlite_schema",
    "open_sqlite_readonly",
    "read_csv_header",
    "stream_compressed_jsonl",
    "stream_csv_rows",
    "stream_jsonl",
]
