"""Typed, environment-aware settings for JASYN Research 2.0.

Uses Python standard-library dataclasses with optional TOML config file support
(via ``tomllib`` on Python 3.11+ or ``tomli`` on Python 3.10) and JSON support.
No secrets are stored in code or default configuration.
"""

from __future__ import annotations

import json
import os
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from jasyn.configuration.validation import validate_settings
from jasyn.core.exceptions import ConfigurationError, DependencyUnavailableError
from jasyn.core.logging import DEFAULT_SENSITIVE_FIELDS
from jasyn.core.paths import discover_project_root

DEFAULT_ENVIRONMENT = "development"
VALID_ENVIRONMENTS: frozenset[str] = frozenset({"development", "testing", "research", "production"})
CONFIG_FILE_ENV_VAR = "JASYN_CONFIG_FILE"
ENV_PREFIX = "JASYN_"


@dataclass(frozen=True)
class PathSettings:
    """Configurable top-level project path overrides."""

    project_root: Path
    data_dir: Path
    outputs_dir: Path
    reports_dir: Path
    research_dir: Path


@dataclass(frozen=True)
class LoggingSettings:
    """Logging behavior settings."""

    level: str = "INFO"
    json_format: bool = False
    sensitive_fields: frozenset[str] = field(default_factory=lambda: DEFAULT_SENSITIVE_FIELDS)


@dataclass(frozen=True)
class StorageSettings:
    """Safe read-only storage defaults."""

    csv_encoding: str = "utf-8-sig"
    jsonl_encoding: str = "utf-8"
    jsonl_chunk_size_bytes: int = 1024 * 1024
    sqlite_immutable: bool = True
    allow_malformed_jsonl: bool = False


@dataclass(frozen=True)
class JasynSettings:
    """Top-level immutable configuration container."""

    environment: str
    paths: PathSettings
    logging: LoggingSettings = field(default_factory=LoggingSettings)
    storage: StorageSettings = field(default_factory=StorageSettings)


def _parse_bool(value: Any, *, field_name: str) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        normalized = value.strip().lower()
        if normalized in {"1", "true", "yes", "on"}:
            return True
        if normalized in {"0", "false", "no", "off"}:
            return False
    raise ConfigurationError(f"Invalid boolean value for {field_name!r}: {value!r}")


def _parse_int(value: Any, *, field_name: str) -> int:
    if isinstance(value, bool):
        raise ConfigurationError(f"Invalid integer value for {field_name!r}: {value!r}")
    try:
        return int(value)
    except (TypeError, ValueError) as exc:
        raise ConfigurationError(f"Invalid integer value for {field_name!r}: {value!r}") from exc


def _load_config_file(config_path: Path) -> dict[str, Any]:
    if not config_path.exists():
        raise ConfigurationError(f"Configuration file does not exist: {config_path}")
    if not config_path.is_file():
        raise ConfigurationError(f"Configuration path is not a file: {config_path}")

    suffix = config_path.suffix.lower()
    if suffix == ".json":
        try:
            data = json.loads(config_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise ConfigurationError(f"Failed to parse JSON config {config_path}: {exc}") from exc
    elif suffix == ".toml":
        try:
            import tomllib  # type: ignore[import-not-found]
        except ImportError:
            try:
                import tomli as tomllib
            except ImportError as exc:
                raise DependencyUnavailableError(
                    "Reading TOML configuration files on Python < 3.11 requires 'tomli'."
                ) from exc
        try:
            with config_path.open("rb") as fh:
                data = tomllib.load(fh)
        except Exception as exc:
            raise ConfigurationError(f"Failed to parse TOML config {config_path}: {exc}") from exc
    else:
        raise ConfigurationError(
            f"Unsupported configuration file format {suffix!r} for {config_path}. Use .json or .toml."
        )

    if not isinstance(data, dict):
        raise ConfigurationError(f"Configuration root in {config_path} must be a mapping/object.")
    return data


def _resolve_dir(raw: str | Path, base_root: Path) -> Path:
    candidate = Path(raw).expanduser()
    if not candidate.is_absolute():
        candidate = base_root / candidate
    return candidate.resolve()


def _merge_mapping(base: dict[str, Any], override: Mapping[str, Any]) -> dict[str, Any]:
    merged = dict(base)
    for key, value in override.items():
        if isinstance(value, Mapping) and isinstance(merged.get(key), Mapping):
            merged[key] = _merge_mapping(dict(merged[key]), value)
        else:
            merged[key] = value
    return merged


def _read_env_overrides(environ: Mapping[str, str]) -> dict[str, Any]:
    overrides: dict[str, Any] = {}
    if f"{ENV_PREFIX}ENVIRONMENT" in environ:
        overrides["environment"] = environ[f"{ENV_PREFIX}ENVIRONMENT"]

    path_overrides: dict[str, str] = {}
    for env_key, cfg_key in (
        (f"{ENV_PREFIX}DATA_DIR", "data_dir"),
        (f"{ENV_PREFIX}OUTPUTS_DIR", "outputs_dir"),
        (f"{ENV_PREFIX}REPORTS_DIR", "reports_dir"),
        (f"{ENV_PREFIX}RESEARCH_DIR", "research_dir"),
    ):
        if env_key in environ:
            path_overrides[cfg_key] = environ[env_key]
    if path_overrides:
        overrides["paths"] = path_overrides

    logging_overrides: dict[str, str] = {}
    if f"{ENV_PREFIX}LOG_LEVEL" in environ:
        logging_overrides["level"] = environ[f"{ENV_PREFIX}LOG_LEVEL"]
    if f"{ENV_PREFIX}LOG_JSON" in environ:
        logging_overrides["json_format"] = environ[f"{ENV_PREFIX}LOG_JSON"]
    if logging_overrides:
        overrides["logging"] = logging_overrides

    storage_overrides: dict[str, str] = {}
    if f"{ENV_PREFIX}SQLITE_IMMUTABLE" in environ:
        storage_overrides["sqlite_immutable"] = environ[f"{ENV_PREFIX}SQLITE_IMMUTABLE"]
    if f"{ENV_PREFIX}ALLOW_MALFORMED_JSONL" in environ:
        storage_overrides["allow_malformed_jsonl"] = environ[f"{ENV_PREFIX}ALLOW_MALFORMED_JSONL"]
    if storage_overrides:
        overrides["storage"] = storage_overrides

    return overrides


def load_settings(
    *,
    config_file: Path | str | None = None,
    project_root: Path | str | None = None,
    environ: Mapping[str, str] | None = None,
    overrides: Mapping[str, Any] | None = None,
    validate: bool = True,
) -> JasynSettings:
    """Load, merge, and validate JASYN settings.

    Precedence (lowest to highest):
    1. Safe built-in defaults.
    2. Configuration file (explicit ``config_file`` or ``JASYN_CONFIG_FILE``).
    3. Environment variables (``JASYN_*``).
    4. Explicit ``overrides`` mapping.
    """
    active_env = environ if environ is not None else os.environ
    resolved_root = (
        Path(project_root).expanduser().resolve()
        if project_root is not None
        else discover_project_root()
    )

    merged: dict[str, Any] = {
        "environment": DEFAULT_ENVIRONMENT,
        "paths": {
            "data_dir": "data",
            "outputs_dir": "outputs",
            "reports_dir": "reports",
            "research_dir": "research",
        },
        "logging": {
            "level": "INFO",
            "json_format": False,
            "sensitive_fields": sorted(DEFAULT_SENSITIVE_FIELDS),
        },
        "storage": {
            "csv_encoding": "utf-8-sig",
            "jsonl_encoding": "utf-8",
            "jsonl_chunk_size_bytes": 1024 * 1024,
            "sqlite_immutable": True,
            "allow_malformed_jsonl": False,
        },
    }

    active_cfg_file = config_file or active_env.get(CONFIG_FILE_ENV_VAR)
    if active_cfg_file:
        merged = _merge_mapping(merged, _load_config_file(Path(active_cfg_file).expanduser().resolve()))

    merged = _merge_mapping(merged, _read_env_overrides(active_env))
    if overrides is not None:
        merged = _merge_mapping(merged, overrides)

    # Reject unknown top-level sections early.
    allowed_top = {"environment", "paths", "logging", "storage"}
    unknown_top = sorted(set(merged.keys()) - allowed_top)
    if unknown_top:
        raise ConfigurationError(f"Unknown configuration section(s): {unknown_top}")

    raw_paths = merged.get("paths", {})
    raw_logging = merged.get("logging", {})
    raw_storage = merged.get("storage", {})

    if not isinstance(raw_paths, Mapping):
        raise ConfigurationError("'paths' configuration section must be a mapping.")
    if not isinstance(raw_logging, Mapping):
        raise ConfigurationError("'logging' configuration section must be a mapping.")
    if not isinstance(raw_storage, Mapping):
        raise ConfigurationError("'storage' configuration section must be a mapping.")

    paths_settings = PathSettings(
        project_root=resolved_root,
        data_dir=_resolve_dir(raw_paths.get("data_dir", "data"), resolved_root),
        outputs_dir=_resolve_dir(raw_paths.get("outputs_dir", "outputs"), resolved_root),
        reports_dir=_resolve_dir(raw_paths.get("reports_dir", "reports"), resolved_root),
        research_dir=_resolve_dir(raw_paths.get("research_dir", "research"), resolved_root),
    )

    raw_sensitive = raw_logging.get("sensitive_fields", DEFAULT_SENSITIVE_FIELDS)
    if isinstance(raw_sensitive, (str, bytes)) or not hasattr(raw_sensitive, "__iter__"):
        raise ConfigurationError("'logging.sensitive_fields' must be a list or set of strings.")
    sensitive_fields = frozenset(str(item).lower() for item in raw_sensitive)

    logging_settings = LoggingSettings(
        level=str(raw_logging.get("level", "INFO")).upper(),
        json_format=_parse_bool(raw_logging.get("json_format", False), field_name="logging.json_format"),
        sensitive_fields=sensitive_fields,
    )

    storage_settings = StorageSettings(
        csv_encoding=str(raw_storage.get("csv_encoding", "utf-8-sig")),
        jsonl_encoding=str(raw_storage.get("jsonl_encoding", "utf-8")),
        jsonl_chunk_size_bytes=_parse_int(
            raw_storage.get("jsonl_chunk_size_bytes", 1024 * 1024),
            field_name="storage.jsonl_chunk_size_bytes",
        ),
        sqlite_immutable=_parse_bool(
            raw_storage.get("sqlite_immutable", True),
            field_name="storage.sqlite_immutable",
        ),
        allow_malformed_jsonl=_parse_bool(
            raw_storage.get("allow_malformed_jsonl", False),
            field_name="storage.allow_malformed_jsonl",
        ),
    )

    settings = JasynSettings(
        environment=str(merged.get("environment", DEFAULT_ENVIRONMENT)).lower(),
        paths=paths_settings,
        logging=logging_settings,
        storage=storage_settings,
    )
    if validate:
        validate_settings(settings)
    return settings
