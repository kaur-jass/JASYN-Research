"""Explicit validation rules for ``JasynSettings``."""

from __future__ import annotations

import codecs
import logging
from pathlib import Path
from typing import TYPE_CHECKING

from jasyn.core.exceptions import ConfigurationError

if TYPE_CHECKING:
    from jasyn.configuration.settings import JasynSettings

VALID_ENVIRONMENTS: frozenset[str] = frozenset({"development", "testing", "research", "production"})
VALID_LOG_LEVELS: frozenset[str] = frozenset({"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"})


def _is_within(child: Path, parent: Path) -> bool:
    try:
        child.resolve().relative_to(parent.resolve())
        return True
    except ValueError:
        return False


def _validate_encoding(encoding: str, field_name: str) -> None:
    try:
        codecs.lookup(encoding)
    except LookupError as exc:
        raise ConfigurationError(f"Unsupported encoding for {field_name}: {encoding!r}") from exc


def validate_settings(settings: JasynSettings) -> None:
    """Validate configuration invariants and raise ``ConfigurationError`` on failure."""
    errors: list[str] = []

    if settings.environment not in VALID_ENVIRONMENTS:
        errors.append(
            f"Invalid environment {settings.environment!r}; "
            f"expected one of {sorted(VALID_ENVIRONMENTS)}."
        )

    if settings.logging.level not in VALID_LOG_LEVELS:
        errors.append(
            f"Invalid logging level {settings.logging.level!r}; "
            f"expected one of {sorted(VALID_LOG_LEVELS)}."
        )
    elif not isinstance(logging.getLevelName(settings.logging.level), int):
        errors.append(f"Unrecognized logging level: {settings.logging.level!r}.")

    try:
        _validate_encoding(settings.storage.csv_encoding, "storage.csv_encoding")
    except ConfigurationError as exc:
        errors.append(str(exc))

    try:
        _validate_encoding(settings.storage.jsonl_encoding, "storage.jsonl_encoding")
    except ConfigurationError as exc:
        errors.append(str(exc))

    if settings.storage.jsonl_chunk_size_bytes <= 0:
        errors.append("storage.jsonl_chunk_size_bytes must be a positive integer.")

    # Critical safety invariant: writable outputs MUST NOT live inside read-only data_dir.
    if _is_within(settings.paths.outputs_dir, settings.paths.data_dir):
        errors.append(
            f"outputs_dir ({settings.paths.outputs_dir}) must not be inside read-only "
            f"data_dir ({settings.paths.data_dir})."
        )
    if _is_within(settings.paths.reports_dir, settings.paths.data_dir):
        errors.append(
            f"reports_dir ({settings.paths.reports_dir}) must not be inside read-only "
            f"data_dir ({settings.paths.data_dir})."
        )
    if _is_within(settings.paths.research_dir, settings.paths.data_dir):
        errors.append(
            f"research_dir ({settings.paths.research_dir}) must not be inside read-only "
            f"data_dir ({settings.paths.data_dir})."
        )

    if not settings.paths.project_root.exists():
        errors.append(f"project_root does not exist: {settings.paths.project_root}")

    if errors:
        raise ConfigurationError("Configuration validation failed: " + " | ".join(errors))
