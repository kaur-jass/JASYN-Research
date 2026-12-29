"""Execution context tying paths, settings, protection, logging, and provenance."""

from __future__ import annotations

import logging
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import TYPE_CHECKING, Any

from jasyn import __version__
from jasyn.core.data_protection import ProtectionPolicy, default_protection_policy
from jasyn.core.logging import configure_logging
from jasyn.core.paths import ProjectPaths
from jasyn.core.provenance import ProvenanceRegistry

if TYPE_CHECKING:
    from jasyn.configuration.settings import JasynSettings


def _generate_run_id() -> str:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    return f"{stamp}-{uuid.uuid4().hex[:8]}"


@dataclass(frozen=True)
class ExecutionContext:
    """Immutable runtime context passed through JASYN pipelines and tools."""

    run_id: str
    started_at_utc: str
    code_version: str
    settings: JasynSettings
    paths: ProjectPaths
    protection_policy: ProtectionPolicy
    logger: logging.Logger
    provenance: ProvenanceRegistry

    @classmethod
    def create(
        cls,
        *,
        settings: JasynSettings | None = None,
        project_root: Path | str | None = None,
        protection_policy: ProtectionPolicy | None = None,
        run_id: str | None = None,
        enable_file_logging: bool = False,
        ensure_outputs: bool = False,
        provenance_filename: str = "provenance_registry.jsonl",
    ) -> ExecutionContext:
        """Assemble a validated ``ExecutionContext`` with safe defaults."""
        from jasyn.configuration.settings import load_settings

        active_settings = settings if settings is not None else load_settings(project_root=project_root)
        paths = ProjectPaths.from_root(
            root=active_settings.paths.project_root,
            data_dir=active_settings.paths.data_dir,
            outputs_dir=active_settings.paths.outputs_dir,
            reports_dir=active_settings.paths.reports_dir,
            research_dir=active_settings.paths.research_dir,
        )
        if ensure_outputs:
            paths.ensure_output_directories()

        policy = protection_policy if protection_policy is not None else default_protection_policy()
        active_run_id = run_id or _generate_run_id()
        log_file: Path | None = None
        if enable_file_logging:
            paths.assert_writable(paths.logs_dir)
            paths.logs_dir.mkdir(parents=True, exist_ok=True)
            log_file = paths.logs_dir / f"jasyn_{active_run_id}.jsonl"

        logger = configure_logging(
            level=active_settings.logging.level,
            log_file=log_file,
            json_format=active_settings.logging.json_format,
            run_id=active_run_id,
            sensitive_fields=active_settings.logging.sensitive_fields,
        )
        provenance_path = paths.provenance_dir / provenance_filename
        provenance = ProvenanceRegistry(provenance_path, paths=paths)

        return cls(
            run_id=active_run_id,
            started_at_utc=datetime.now(timezone.utc).isoformat(),
            code_version=__version__,
            settings=active_settings,
            paths=paths,
            protection_policy=policy,
            logger=logger,
            provenance=provenance,
        )

    def metadata(self) -> dict[str, Any]:
        """Return safe, non-sensitive summary metadata describing this run."""
        return {
            "run_id": self.run_id,
            "started_at_utc": self.started_at_utc,
            "code_version": self.code_version,
            "environment": self.settings.environment,
            "log_level": self.settings.logging.level,
            "project_root": self.paths.root.as_posix(),
            "outputs_dir": self.paths.resolve_relative_to_root(self.paths.outputs_dir),
        }
