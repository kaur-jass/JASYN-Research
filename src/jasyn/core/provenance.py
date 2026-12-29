"""Provenance tracking and reproducibility records for derived outputs.

Strict protection invariant:
    Provenance recording NEVER opens, reads, or hashes protected files.
    ``ProtectionPolicy`` is checked before inspecting metadata or computing
    optional checksums.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from jasyn import __version__
from jasyn.core.data_protection import ProtectionPolicy, default_protection_policy
from jasyn.core.exceptions import ProvenanceError, ReadOnlyViolationError
from jasyn.core.paths import ProjectPaths


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _compute_sha256_streaming(path: Path, chunk_size: int = 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        while True:
            chunk = fh.read(chunk_size)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


@dataclass(frozen=True)
class InputDatasetRef:
    """Reference to an input dataset used to produce a derived output."""

    dataset_id: str
    source_path: str
    role: str = "input"
    size_bytes: int | None = None
    sha256: str | None = None
    note: str | None = None

    @classmethod
    def from_path(
        cls,
        dataset_id: str,
        path: Path | str,
        *,
        project_root: Path | None = None,
        policy: ProtectionPolicy | None = None,
        role: str = "input",
        compute_hash: bool = False,
        note: str | None = None,
    ) -> InputDatasetRef:
        """Create an ``InputDatasetRef`` after verifying the resource is allowed.

        Raises:
            DataProtectionError: If the path violates ``policy``.
            ProvenanceError: If hashing is requested for a missing file.
        """
        active_policy = policy if policy is not None else default_protection_policy()
        resolved = active_policy.assert_allowed(path, root=project_root)

        if project_root is not None:
            try:
                stored_path = resolved.relative_to(project_root.resolve()).as_posix()
            except ValueError:
                stored_path = resolved.as_posix()
        else:
            stored_path = resolved.as_posix()

        size_bytes: int | None = None
        sha256: str | None = None
        if resolved.exists() and resolved.is_file():
            size_bytes = resolved.stat().st_size
            if compute_hash:
                sha256 = _compute_sha256_streaming(resolved)
        elif compute_hash:
            raise ProvenanceError(f"Cannot hash missing input file: {resolved}")

        return cls(
            dataset_id=dataset_id,
            source_path=stored_path,
            role=role,
            size_bytes=size_bytes,
            sha256=sha256,
            note=note,
        )


VALID_VALIDATION_STATUSES: frozenset[str] = frozenset(
    {"pending", "passed", "failed", "warning", "skipped"}
)


@dataclass(frozen=True)
class ProvenanceRecord:
    """Complete lineage record for a single derived dataset or analytical output."""

    record_id: str
    output_path: str
    transformation_description: str
    code_version: str = __version__
    executed_at_utc: str = field(default_factory=_utc_now_iso)
    inputs: tuple[InputDatasetRef, ...] = ()
    configuration: dict[str, Any] = field(default_factory=dict)
    validation_status: str = "pending"
    notes: str | None = None

    def __post_init__(self) -> None:
        if not self.record_id.strip():
            raise ProvenanceError("record_id must be a non-empty string.")
        if not self.output_path.strip():
            raise ProvenanceError("output_path must be a non-empty string.")
        if not self.transformation_description.strip():
            raise ProvenanceError("transformation_description must be a non-empty string.")
        if self.validation_status not in VALID_VALIDATION_STATUSES:
            raise ProvenanceError(
                f"Invalid validation_status {self.validation_status!r}; "
                f"expected one of {sorted(VALID_VALIDATION_STATUSES)}."
            )

    def to_dict(self) -> dict[str, Any]:
        """Serialize the provenance record into a JSON-compatible dictionary."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> ProvenanceRecord:
        """Deserialize a ``ProvenanceRecord`` from a mapping."""
        raw_inputs = data.get("inputs", ())
        inputs = tuple(InputDatasetRef(**item) for item in raw_inputs)
        return cls(
            record_id=str(data["record_id"]),
            output_path=str(data["output_path"]),
            transformation_description=str(data["transformation_description"]),
            code_version=str(data.get("code_version", __version__)),
            executed_at_utc=str(data.get("executed_at_utc", _utc_now_iso())),
            inputs=inputs,
            configuration=dict(data.get("configuration", {})),
            validation_status=str(data.get("validation_status", "pending")),
            notes=data.get("notes"),
        )


class ProvenanceRegistry:
    """Append-only JSONL registry for derived-output provenance records."""

    def __init__(
        self,
        registry_path: Path | str,
        *,
        paths: ProjectPaths | None = None,
    ) -> None:
        self._path = Path(registry_path).expanduser().resolve()
        self._paths = paths
        if self._paths is not None and self._paths.is_read_only_path(self._path):
            raise ReadOnlyViolationError(
                f"Provenance registry cannot be placed inside read-only source data: {self._path}"
            )

    @property
    def path(self) -> Path:
        return self._path

    def record(self, entry: ProvenanceRecord) -> None:
        """Append a single ``ProvenanceRecord`` as one JSON line."""
        if self._paths is not None:
            self._paths.assert_writable(self._path)
        self._path.parent.mkdir(parents=True, exist_ok=True)
        with self._path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry.to_dict(), ensure_ascii=False, sort_keys=True) + "\n")

    def create_and_record(
        self,
        *,
        record_id: str,
        output_path: Path | str,
        transformation_description: str,
        inputs: Sequence[InputDatasetRef] = (),
        configuration: Mapping[str, Any] | None = None,
        code_version: str = __version__,
        validation_status: str = "pending",
        notes: str | None = None,
    ) -> ProvenanceRecord:
        """Build, validate, persist, and return a ``ProvenanceRecord``."""
        stored_output = (
            self._paths.resolve_relative_to_root(output_path)
            if self._paths is not None
            else Path(output_path).as_posix()
        )
        entry = ProvenanceRecord(
            record_id=record_id,
            output_path=stored_output,
            transformation_description=transformation_description,
            code_version=code_version,
            inputs=tuple(inputs),
            configuration=dict(configuration) if configuration is not None else {},
            validation_status=validation_status,
            notes=notes,
        )
        self.record(entry)
        return entry

    def load_all(self) -> list[ProvenanceRecord]:
        """Load all persisted records from the registry."""
        if not self._path.exists():
            return []
        records: list[ProvenanceRecord] = []
        with self._path.open("r", encoding="utf-8") as fh:
            for line_num, line in enumerate(fh, start=1):
                stripped = line.strip()
                if not stripped:
                    continue
                try:
                    payload = json.loads(stripped)
                except json.JSONDecodeError as exc:
                    raise ProvenanceError(
                        f"Malformed JSON in provenance registry {self._path} line {line_num}: {exc}"
                    ) from exc
                records.append(ProvenanceRecord.from_dict(payload))
        return records
