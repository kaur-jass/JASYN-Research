"""Safe, read-only, streaming file readers for CSV, JSONL, and compressed JSONL.

Every public reader enforces ``ProtectionPolicy`` before opening a file so
protected keys, checkpoint directories, and restricted reviewer files cannot
be read inadvertently.
"""

from __future__ import annotations

import bz2
import csv
import gzip
import io
import json
import lzma
from collections.abc import Callable, Iterator, Sequence
from pathlib import Path
from typing import Any

from jasyn.core.data_protection import ProtectionPolicy, default_protection_policy
from jasyn.core.exceptions import DataFormatError, DependencyUnavailableError, StorageError


def _require_allowed_file(
    path: Path | str,
    *,
    policy: ProtectionPolicy | None,
    project_root: Path | None,
) -> Path:
    active_policy = policy if policy is not None else default_protection_policy()
    resolved = active_policy.assert_allowed(path, root=project_root)
    if not resolved.exists():
        raise FileNotFoundError(f"Input file not found: {resolved}")
    if not resolved.is_file():
        raise StorageError(f"Input path is not a regular file: {resolved}")
    return resolved


def read_csv_header(
    path: Path | str,
    *,
    encoding: str = "utf-8-sig",
    delimiter: str = ",",
    policy: ProtectionPolicy | None = None,
    project_root: Path | None = None,
) -> list[str]:
    """Return the header column names of a CSV file without loading rows."""
    resolved = _require_allowed_file(path, policy=policy, project_root=project_root)
    with resolved.open("r", encoding=encoding, newline="") as fh:
        reader = csv.reader(fh, delimiter=delimiter)
        return next(reader, [])


def stream_csv_rows(
    path: Path | str,
    *,
    required_columns: Sequence[str] | None = None,
    encoding: str = "utf-8-sig",
    delimiter: str = ",",
    policy: ProtectionPolicy | None = None,
    project_root: Path | None = None,
) -> Iterator[dict[str, str]]:
    """Stream CSV rows as dictionaries, validating required columns up front."""
    resolved = _require_allowed_file(path, policy=policy, project_root=project_root)
    with resolved.open("r", encoding=encoding, newline="") as fh:
        reader = csv.DictReader(fh, delimiter=delimiter)
        fieldnames = reader.fieldnames
        if not fieldnames:
            # Empty file yields zero rows unless required columns were declared.
            if required_columns:
                raise DataFormatError(
                    f"CSV file {resolved} is empty; missing required columns: {list(required_columns)}"
                )
            return

        if required_columns:
            missing = [col for col in required_columns if col not in fieldnames]
            if missing:
                raise DataFormatError(
                    f"CSV file {resolved} is missing required columns: {missing}"
                )

        for row in reader:
            yield dict(row)


def _iter_jsonl_from_stream(
    stream: io.TextIOBase,
    source: Path,
    *,
    skip_malformed: bool = False,
    on_malformed: Callable[[int, str, Exception], None] | None = None,
) -> Iterator[dict[str, Any]]:
    for line_number, raw_line in enumerate(stream, start=1):
        stripped = raw_line.strip()
        if not stripped:
            continue
        try:
            record = json.loads(stripped)
        except json.JSONDecodeError as exc:
            if skip_malformed:
                if on_malformed is not None:
                    on_malformed(line_number, stripped[:200], exc)
                continue
            raise DataFormatError(
                f"Malformed JSON in {source} at line {line_number}: {exc}"
            ) from exc

        if not isinstance(record, dict):
            exc_type = DataFormatError(
                f"Expected JSON object in {source} at line {line_number}, got {type(record).__name__}."
            )
            if skip_malformed:
                if on_malformed is not None:
                    on_malformed(line_number, stripped[:200], exc_type)
                continue
            raise exc_type

        yield record


def stream_jsonl(
    path: Path | str,
    *,
    encoding: str = "utf-8",
    skip_malformed: bool = False,
    on_malformed: Callable[[int, str, Exception], None] | None = None,
    policy: ProtectionPolicy | None = None,
    project_root: Path | None = None,
) -> Iterator[dict[str, Any]]:
    """Stream records from an uncompressed JSONL file one line at a time."""
    resolved = _require_allowed_file(path, policy=policy, project_root=project_root)
    with resolved.open("r", encoding=encoding) as fh:
        yield from _iter_jsonl_from_stream(
            fh,
            resolved,
            skip_malformed=skip_malformed,
            on_malformed=on_malformed,
        )


def _open_zstd_text_stream(path: Path, encoding: str) -> io.TextIOBase:
    """Open a ``.zst`` file for streaming text reads using optional ``zstandard``."""
    try:
        import zstandard
    except ImportError as exc:
        raise DependencyUnavailableError(
            "Streaming .jsonl.zst archives requires the optional 'zstandard' package, "
            "which is not currently installed in this Python environment."
        ) from exc

    raw_fh = path.open("rb")
    dctx = zstandard.ZstdDecompressor()
    try:
        reader = dctx.stream_reader(raw_fh, read_across_frames=True)
    except TypeError:
        reader = dctx.stream_reader(raw_fh)
    text_stream = io.TextIOWrapper(reader, encoding=encoding)

    # Wrap close() so underlying raw file handle is always closed reliably.
    original_close = text_stream.close

    def _safe_close() -> None:
        try:
            original_close()
        finally:
            raw_fh.close()

    text_stream.close = _safe_close  # type: ignore[method-assign]
    return text_stream


def stream_compressed_jsonl(
    path: Path | str,
    *,
    encoding: str = "utf-8",
    skip_malformed: bool = False,
    on_malformed: Callable[[int, str, Exception], None] | None = None,
    policy: ProtectionPolicy | None = None,
    project_root: Path | None = None,
) -> Iterator[dict[str, Any]]:
    """Stream records from a compressed JSONL archive (``.gz``, ``.bz2``, ``.xz``, ``.zst``)."""
    resolved = _require_allowed_file(path, policy=policy, project_root=project_root)
    suffix = resolved.suffix.lower()

    if suffix in {".gz", ".gzip"}:
        with gzip.open(resolved, "rt", encoding=encoding) as fh:
            yield from _iter_jsonl_from_stream(
                fh, resolved, skip_malformed=skip_malformed, on_malformed=on_malformed
            )
    elif suffix == ".bz2":
        with bz2.open(resolved, "rt", encoding=encoding) as fh:
            yield from _iter_jsonl_from_stream(
                fh, resolved, skip_malformed=skip_malformed, on_malformed=on_malformed
            )
    elif suffix in {".xz", ".lzma"}:
        with lzma.open(resolved, "rt", encoding=encoding) as fh:
            yield from _iter_jsonl_from_stream(
                fh, resolved, skip_malformed=skip_malformed, on_malformed=on_malformed
            )
    elif suffix == ".zst":
        with _open_zstd_text_stream(resolved, encoding=encoding) as fh:
            yield from _iter_jsonl_from_stream(
                fh, resolved, skip_malformed=skip_malformed, on_malformed=on_malformed
            )
    else:
        raise DataFormatError(
            f"Unsupported compressed JSONL extension {suffix!r} for {resolved}. "
            "Supported: .gz, .bz2, .xz, .zst."
        )


def inspect_json_array_prefix(
    path: Path | str,
    *,
    sample_bytes: int = 8192,
    encoding: str = "utf-8-sig",
    policy: ProtectionPolicy | None = None,
    project_root: Path | None = None,
) -> dict[str, Any]:
    """Safely inspect the first element of a large JSON array without loading the file."""
    resolved = _require_allowed_file(path, policy=policy, project_root=project_root)
    if sample_bytes <= 0:
        raise ValueError("sample_bytes must be positive.")

    with resolved.open("r", encoding=encoding) as fh:
        prefix = fh.read(sample_bytes)

    stripped = prefix.lstrip()
    if not stripped:
        return {"root_type": "empty", "size_bytes": resolved.stat().st_size}

    if stripped.startswith("["):
        body = stripped[1:].lstrip()
        if body.startswith("]"):
            return {"root_type": "array", "empty": True, "size_bytes": resolved.stat().st_size}
        decoder = json.JSONDecoder()
        try:
            first_item, _ = decoder.raw_decode(body)
        except json.JSONDecodeError as exc:
            return {
                "root_type": "array",
                "size_bytes": resolved.stat().st_size,
                "first_item_parsed": False,
                "error": str(exc),
            }
        result: dict[str, Any] = {
            "root_type": "array",
            "size_bytes": resolved.stat().st_size,
            "first_item_parsed": True,
            "first_item_type": type(first_item).__name__,
        }
        if isinstance(first_item, dict):
            result["first_item_keys"] = list(first_item.keys())
            result["first_item_types"] = {k: type(v).__name__ for k, v in first_item.items()}
        return result

    if stripped.startswith("{"):
        return {
            "root_type": "object",
            "size_bytes": resolved.stat().st_size,
            "preview": stripped[:500],
        }

    raise DataFormatError(f"Unrecognized JSON root token in {resolved}.")
