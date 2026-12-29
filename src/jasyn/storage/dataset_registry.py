"""Metadata-only dataset registry enforcing ``ProtectionPolicy``."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from jasyn.core.data_protection import ProtectionPolicy, default_protection_policy
from jasyn.core.exceptions import DataProtectionError


def classify_dataset_role(relative_path: str) -> str:
    """Classify a dataset's high-level role from its repository-relative path."""
    norm = relative_path.replace("\\", "/").lower()
    if norm.startswith("data/history/manifest/"):
        return "historical_manifest"
    if norm.startswith("data/history/"):
        return "historical_source_archive"
    if norm.startswith("data/raw/"):
        return "raw_snapshot_source"
    if "/indexes/" in norm:
        return "derived_index"
    if "/interactions/" in norm:
        return "derived_interactions"
    if "/cleaned/" in norm:
        return "derived_cleaned"
    if "/networks/" in norm or "/temporal/" in norm:
        return "analytical_output"
    if "/final_completion/" in norm or "/phase11_" in norm:
        return "historical_analytical_output"
    if "/annotation/" in norm or "main_annotation" in norm or "guidelines" in norm:
        return "annotation_or_protocol"
    if "validation" in norm or "evaluation" in norm or "marketplace" in norm:
        return "historical_validation_or_output"
    return "other"


@dataclass(frozen=True)
class DatasetEntry:
    """Metadata record for an accessible, non-protected dataset file."""

    dataset_id: str
    relative_path: str
    role: str
    extension: str
    size_bytes: int
    modified_utc: str
    read_only: bool = True


class DatasetRegistry:
    """In-memory catalog of allowed datasets discovered purely via filesystem metadata."""

    def __init__(self, entries: list[DatasetEntry] | None = None) -> None:
        self._entries: dict[str, DatasetEntry] = {}
        if entries:
            for entry in entries:
                self.register(entry)

    def register(self, entry: DatasetEntry) -> None:
        """Register or replace a ``DatasetEntry`` by its ``dataset_id``."""
        self._entries[entry.dataset_id] = entry

    def get(self, dataset_id: str) -> DatasetEntry:
        """Return the entry matching ``dataset_id`` or raise ``KeyError``."""
        return self._entries[dataset_id]

    def list_entries(self, *, role: str | None = None) -> list[DatasetEntry]:
        """Return registered entries sorted by relative path, optionally filtered by role."""
        items = list(self._entries.values())
        if role is not None:
            items = [item for item in items if item.role == role]
        return sorted(items, key=lambda item: item.relative_path)

    def __len__(self) -> int:
        return len(self._entries)

    @classmethod
    def discover_from_directory(
        cls,
        source_dir: Path | str,
        *,
        project_root: Path | None = None,
        policy: ProtectionPolicy | None = None,
    ) -> DatasetRegistry:
        """Scan ``source_dir`` using metadata only while pruning protected resources."""
        base = Path(source_dir).expanduser().resolve()
        root = project_root.resolve() if project_root is not None else base.parent
        active_policy = policy if policy is not None else default_protection_policy()

        if active_policy.is_protected(base, root=root):
            raise DataProtectionError(f"Cannot scan protected directory: {base}")

        registry = cls()
        for file_path in active_policy.iter_allowed_files(base, root=root):
            try:
                rel = file_path.relative_to(root).as_posix()
            except ValueError:
                rel = file_path.as_posix()

            stat = file_path.stat()
            modified = datetime.fromtimestamp(stat.st_mtime, tz=timezone.utc).isoformat()
            dataset_id = rel.replace("/", "::")
            entry = DatasetEntry(
                dataset_id=dataset_id,
                relative_path=rel,
                role=classify_dataset_role(rel),
                extension="".join(file_path.suffixes).lower() or file_path.suffix.lower(),
                size_bytes=stat.st_size,
                modified_utc=modified,
                read_only=True,
            )
            registry.register(entry)
        return registry
