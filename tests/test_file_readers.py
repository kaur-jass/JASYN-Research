"""Tests for safe streaming CSV, JSONL, compressed JSONL, and JSON array readers."""

from __future__ import annotations

import bz2
import gzip
import json
import lzma
import tempfile
import unittest
from pathlib import Path

from jasyn.core.exceptions import (
    DataFormatError,
    DataProtectionError,
    DependencyUnavailableError,
)
from jasyn.storage.file_readers import (
    inspect_json_array_prefix,
    read_csv_header,
    stream_compressed_jsonl,
    stream_csv_rows,
    stream_jsonl,
)


class TestFileReaders(unittest.TestCase):
    def test_csv_header_and_row_streaming_with_duplicates_and_missing_columns(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            csv_path = Path(tmp) / "synthetic.csv"
            csv_path.write_text(
                "id,timestamp,value\n"
                "1,2026-02-01T00:00:00Z,alpha\n"
                "1,invalid-ts,alpha\n",
                encoding="utf-8",
            )
            self.assertEqual(read_csv_header(csv_path), ["id", "timestamp", "value"])
            rows = list(stream_csv_rows(csv_path, required_columns=["id", "timestamp"]))
            self.assertEqual(len(rows), 2)
            self.assertEqual(rows[1]["timestamp"], "invalid-ts")

            with self.assertRaises(DataFormatError):
                list(stream_csv_rows(csv_path, required_columns=["nonexistent"]))

    def test_empty_and_missing_csv_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            empty_csv = Path(tmp) / "empty.csv"
            empty_csv.write_text("", encoding="utf-8")
            self.assertEqual(read_csv_header(empty_csv), [])
            self.assertEqual(list(stream_csv_rows(empty_csv)), [])
            with self.assertRaises(DataFormatError):
                list(stream_csv_rows(empty_csv, required_columns=["id"]))
            with self.assertRaises(FileNotFoundError):
                list(stream_csv_rows(Path(tmp) / "does_not_exist.csv"))

    def test_jsonl_streaming_and_malformed_lines(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            jsonl_path = Path(tmp) / "records.jsonl"
            jsonl_path.write_text(
                '{"id": 1, "ts": "2026-02-01"}\n'
                "\n"
                "{malformed json\n"
                '["not-an-object"]\n'
                '{"id": 2, "ts": "bad-ts"}\n',
                encoding="utf-8",
            )
            with self.assertRaises(DataFormatError):
                list(stream_jsonl(jsonl_path))

            malformed: list[tuple[int, str]] = []
            valid = list(
                stream_jsonl(
                    jsonl_path,
                    skip_malformed=True,
                    on_malformed=lambda line_no, _snippet, _exc: malformed.append((line_no, "err")),
                )
            )
            self.assertEqual(len(valid), 2)
            self.assertEqual([r["id"] for r in valid], [1, 2])
            self.assertEqual([m[0] for m in malformed], [3, 4])

    def test_compressed_jsonl_gzip_bz2_xz_and_zst_handling(self) -> None:
        records = [{"id": "a", "count": 1}, {"id": "b", "count": 2}]
        content = "\n".join(json.dumps(r) for r in records) + "\n"
        with tempfile.TemporaryDirectory() as tmp:
            for ext, opener in ((".gz", gzip.open), (".bz2", bz2.open), (".xz", lzma.open)):
                archive = Path(tmp) / f"sample.jsonl{ext}"
                with opener(archive, "wt", encoding="utf-8") as fh:
                    fh.write(content)
                loaded = list(stream_compressed_jsonl(archive))
                self.assertEqual(loaded, records)

            # Unsupported compression extension.
            bad_ext = Path(tmp) / "sample.jsonl.zip"
            bad_ext.write_bytes(b"placeholder")
            with self.assertRaises(DataFormatError):
                list(stream_compressed_jsonl(bad_ext))

            # .zst without zstandard installed raises clear DependencyUnavailableError.
            zst_file = Path(tmp) / "sample.jsonl.zst"
            zst_file.write_bytes(b"placeholder")
            try:
                import zstandard  # noqa: F401
            except ImportError:
                with self.assertRaises(DependencyUnavailableError):
                    list(stream_compressed_jsonl(zst_file))

    def test_inspect_json_array_prefix(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            arr_file = Path(tmp) / "items.json"
            arr_file.write_text(
                json.dumps([{"id": "p1", "score": 5}, {"id": "p2", "score": 9}]),
                encoding="utf-8",
            )
            info = inspect_json_array_prefix(arr_file)
            self.assertEqual(info["root_type"], "array")
            self.assertTrue(info["first_item_parsed"])
            self.assertEqual(info["first_item_keys"], ["id", "score"])

            empty_file = Path(tmp) / "empty.json"
            empty_file.write_text("[]", encoding="utf-8")
            self.assertTrue(inspect_json_array_prefix(empty_file)["empty"])

    def test_protected_file_blocked_before_opening(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            secret = root / "data" / "processed" / "checkpoints" / "synthetic_unblinding_key.csv"
            secret.parent.mkdir(parents=True)
            secret.write_text("k,v\n1,2\n", encoding="utf-8")
            with self.assertRaises(DataProtectionError):
                read_csv_header(secret, project_root=root)
            with self.assertRaises(DataProtectionError):
                list(stream_jsonl(secret, project_root=root))


if __name__ == "__main__":
    unittest.main()
