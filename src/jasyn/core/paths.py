"""Project-root discovery and read-only vs. writable path management.

Avoids assumptions about the current working directory and embeds no
machine-specific absolute paths. Historical source data locations are
explicitly separated from writable Stage 2+ output locations.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from jasyn.core.exceptions import PathResolutionError, ReadOnlyViolationError

PROJECT_ROOT_ENV_VAR = "JASYN_PROJECT_ROOT"
DEFAULT_MARKERS: tuple[str, ...] = ("pyproject.toml", "src/jasyn/__init__.py")


def _has_project_markers(candidate: Path, markers: tuple[str, ...]) -> bool:
    return all((candidate / marker).exists() for marker in markers)


def discover_project_root(
    start_path: Path | str | None = None,
    *,
    markers: tuple[str, ...] = DEFAULT_MARKERS,
) -> Path:
    """Locate the JASYN project root without relying on the working directory.

    Resolution order:
    1. Explicit ``start_path`` (searches upward from ``start_path``).
    2. ``JASYN_PROJECT_ROOT`` environment variable if set.
    3. Upward walk from this module's own location (``src/jasyn/core/paths.py``).
    4. Upward walk from the current working directory as a final fallback.

    Raises:
        PathResolutionError: If no directory matches the required markers.
    """
    candidates: list[Path] = []
    if start_path is not None:
        resolved = Path(start_path).expanduser().resolve()
        if resolved.is_file():
            resolved = resolved.parent
        candidates.extend([resolved, *resolved.parents])
    else:
        env_root = os.environ.get(PROJECT_ROOT_ENV_VAR)
        if env_root:
            env_path = Path(env_root).expanduser().resolve()
            if _has_project_markers(env_path, markers):
                return env_path
            raise PathResolutionError(
                f"{PROJECT_ROOT_ENV_VAR}={env_root!r} does not contain project markers {markers}."
            )

        module_dir = Path(__file__).resolve().parent
        candidates.extend([module_dir, *module_dir.parents])
        cwd = Path.cwd().resolve()
        candidates.extend([cwd, *cwd.parents])

    seen: set[Path] = set()
    for candidate in candidates:
        if candidate in seen:
            continue
        seen.add(candidate)
        if _has_project_markers(candidate, markers):
            return candidate

    raise PathResolutionError(
        f"Could not locate project root containing markers {markers}."
    )


def _is_within(path: Path, parent: Path) -> bool:
    try:
        path.resolve().relative_to(parent.resolve())
        return True
    except ValueError:
        return False


@dataclass(frozen=True)
class ProjectPaths:
    """Centralized, immutable path registry separating source data from outputs."""

    root: Path
    data_dir: Path
    history_dir: Path
    raw_dir: Path
    processed_dir: Path
    outputs_dir: Path
    derived_data_dir: Path
    logs_dir: Path
    provenance_dir: Path
    reports_dir: Path
    research_dir: Path

    @classmethod
    def from_root(
        cls,
        root: Path | str | None = None,
        *,
        data_dir: Path | str | None = None,
        outputs_dir: Path | str | None = None,
        reports_dir: Path | str | None = None,
        research_dir: Path | str | None = None,
    ) -> ProjectPaths:
        """Construct a ``ProjectPaths`` instance anchored at ``root``."""
        resolved_root = Path(root).expanduser().resolve() if root is not None else discover_project_root()

        def _resolve_sub(override: Path | str | None, default_rel: str) -> Path:
            if override is None:
                return (resolved_root / default_rel).resolve()
            candidate = Path(override).expanduser()
            if not candidate.is_absolute():
                candidate = resolved_root / candidate
            return candidate.resolve()

        resolved_data = _resolve_sub(data_dir, "data")
        resolved_outputs = _resolve_sub(outputs_dir, "outputs")
        resolved_reports = _resolve_sub(reports_dir, "reports")
        resolved_research = _resolve_sub(research_dir, "research")

        return cls(
            root=resolved_root,
            data_dir=resolved_data,
            history_dir=resolved_data / "history",
            raw_dir=resolved_data / "raw",
            processed_dir=resolved_data / "processed",
            outputs_dir=resolved_outputs,
            derived_data_dir=resolved_outputs / "derived",
            logs_dir=resolved_outputs / "logs",
            provenance_dir=resolved_outputs / "provenance",
            reports_dir=resolved_reports,
            research_dir=resolved_research,
        )

    @property
    def read_only_roots(self) -> tuple[Path, ...]:
        """Directories containing historical research data treated as strictly read-only."""
        return (self.data_dir,)

    @property
    def history_posts_dir(self) -> Path:
        return self.history_dir / "posts"

    @property
    def history_comments_dir(self) -> Path:
        return self.history_dir / "comments"

    @property
    def history_manifests_dir(self) -> Path:
        return self.history_dir / "manifest"

    @property
    def cleaned_dir(self) -> Path:
        return self.processed_dir / "cleaned"

    @property
    def indexes_dir(self) -> Path:
        return self.processed_dir / "indexes"

    @property
    def interactions_dir(self) -> Path:
        return self.processed_dir / "interactions"

    def is_read_only_path(self, path: Path | str) -> bool:
        """Return True if ``path`` resolves inside any read-only historical root."""
        target = Path(path).expanduser().resolve()
        return any(_is_within(target, ro_root) for ro_root in self.read_only_roots)

    def assert_writable(self, path: Path | str) -> Path:
        """Validate that ``path`` is not inside any read-only source directory.

        Returns the resolved target path if writable.
        Raises:
            ReadOnlyViolationError: If ``path`` points into read-only data.
        """
        target = Path(path).expanduser().resolve()
        if self.is_read_only_path(target):
            raise ReadOnlyViolationError(
                f"Write access denied for read-only historical path: {target}"
            )
        return target

    def resolve_relative_to_root(self, path: Path | str) -> str:
        """Return a POSIX path relative to ``root`` when possible, else POSIX absolute."""
        resolved = Path(path).expanduser().resolve()
        try:
            return resolved.relative_to(self.root).as_posix()
        except ValueError:
            return resolved.as_posix()

    def ensure_output_directories(self) -> None:
        """Create writable output subdirectories safely without touching ``data/``."""
        for directory in (
            self.outputs_dir,
            self.derived_data_dir,
            self.logs_dir,
            self.provenance_dir,
        ):
            self.assert_writable(directory)
            directory.mkdir(parents=True, exist_ok=True)
