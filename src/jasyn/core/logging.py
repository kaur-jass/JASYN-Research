"""Structured logging configuration with sensitive-field redaction."""

from __future__ import annotations

import json
import logging
import re
import sys
from collections.abc import Iterable, Mapping
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DEFAULT_SENSITIVE_FIELDS: frozenset[str] = frozenset(
    {
        "reviewer",
        "reviewer_id",
        "reviewer_name",
        "reviewer_email",
        "annotator_id",
        "unblinding_key",
        "password",
        "secret",
        "token",
        "api_key",
        "authorization",
    }
)

_SENSITIVE_KV_PATTERN = re.compile(
    r"(?i)\b(reviewer_id|reviewer_name|reviewer_email|annotator_id|unblinding_key|api_key|password|secret|token)\s*[:=]\s*(['\"]?)[^'\"\s,;]+\2"
)
REDACTED_VALUE = "[REDACTED]"


def redact_value(value: Any, sensitive_fields: frozenset[str] = DEFAULT_SENSITIVE_FIELDS) -> Any:
    """Recursively redact sensitive mapping keys and inline key=value tokens."""
    if isinstance(value, Mapping):
        cleaned: dict[str, Any] = {}
        for key, item in value.items():
            key_str = str(key)
            if key_str.lower() in sensitive_fields:
                cleaned[key_str] = REDACTED_VALUE
            else:
                cleaned[key_str] = redact_value(item, sensitive_fields)
        return cleaned
    if isinstance(value, list):
        return [redact_value(item, sensitive_fields) for item in value]
    if isinstance(value, tuple):
        return tuple(redact_value(item, sensitive_fields) for item in value)
    if isinstance(value, str):
        return _SENSITIVE_KV_PATTERN.sub(lambda m: f"{m.group(1)}={REDACTED_VALUE}", value)
    return value


class SensitiveDataRedactionFilter(logging.Filter):
    """Logging filter that scrubs sensitive identifiers from messages and context."""

    def __init__(self, sensitive_fields: Iterable[str] | None = None) -> None:
        super().__init__()
        self._sensitive_fields = frozenset(
            f.lower() for f in (sensitive_fields if sensitive_fields is not None else DEFAULT_SENSITIVE_FIELDS)
        )

    def filter(self, record: logging.LogRecord) -> bool:
        try:
            rendered = record.getMessage()
            redacted = redact_value(rendered, self._sensitive_fields)
            if redacted != rendered:
                record.msg = redacted
                record.args = ()
        except Exception:
            # Never break logging if a custom object fails formatting.
            pass

        context = getattr(record, "context", None)
        if isinstance(context, Mapping):
            record.context = redact_value(context, self._sensitive_fields)
        return True


class StructuredJsonFormatter(logging.Formatter):
    """Formats log records as single-line JSON objects suitable for audit logs."""

    def __init__(self, *, run_id: str | None = None) -> None:
        super().__init__()
        self._run_id = run_id

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "timestamp": datetime.fromtimestamp(record.created, tz=timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        if self._run_id:
            payload["run_id"] = self._run_id
        context = getattr(record, "context", None)
        if isinstance(context, Mapping) and context:
            payload["context"] = dict(context)
        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)
        return json.dumps(payload, ensure_ascii=False, default=str)


def configure_logging(
    *,
    level: str | int = "INFO",
    log_file: Path | str | None = None,
    json_format: bool = False,
    run_id: str | None = None,
    logger_name: str = "jasyn",
    sensitive_fields: Iterable[str] | None = None,
    console_stream: Any | None = None,
) -> logging.Logger:
    """Configure the root ``jasyn`` logger with console and optional file handlers.

    Clears prior handlers on ``logger_name`` to keep configuration idempotent.
    """
    logger = logging.getLogger(logger_name)
    numeric_level = logging.getLevelName(level.upper()) if isinstance(level, str) else level
    if not isinstance(numeric_level, int):
        raise ValueError(f"Invalid logging level: {level!r}")

    logger.setLevel(numeric_level)
    logger.propagate = False

    # Close and remove existing handlers to avoid duplicate emissions or leaked handles.
    for handler in list(logger.handlers):
        logger.removeHandler(handler)
        handler.close()

    redaction_filter = SensitiveDataRedactionFilter(sensitive_fields=sensitive_fields)
    formatter: logging.Formatter
    if json_format:
        formatter = StructuredJsonFormatter(run_id=run_id)
    else:
        run_tag = f" [run={run_id}]" if run_id else ""
        formatter = logging.Formatter(
            fmt=f"%(asctime)s | %(levelname)-8s | %(name)s{run_tag} | %(message)s",
            datefmt="%Y-%m-%dT%H:%M:%SZ",
        )

    console_handler = logging.StreamHandler(stream=console_stream if console_stream is not None else sys.stderr)
    console_handler.setLevel(numeric_level)
    console_handler.setFormatter(formatter)
    console_handler.addFilter(redaction_filter)
    logger.addHandler(console_handler)

    if log_file is not None:
        log_path = Path(log_file).expanduser().resolve()
        log_path.parent.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(log_path, encoding="utf-8")
        file_handler.setLevel(numeric_level)
        file_handler.setFormatter(StructuredJsonFormatter(run_id=run_id))
        file_handler.addFilter(redaction_filter)
        logger.addHandler(file_handler)

    return logger


def get_logger(name: str) -> logging.Logger:
    """Return a child logger scoped under the ``jasyn`` namespace."""
    if name == "jasyn" or name.startswith("jasyn."):
        return logging.getLogger(name)
    return logging.getLogger(f"jasyn.{name}")
