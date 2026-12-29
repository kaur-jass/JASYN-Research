"""Explicit protected-resource exclusion policy for JASYN Research 2.0.

Enforces defense in depth using:
1. Exact normalized relative paths for known restricted key files.
2. Protected directory segments (e.g., ``checkpoints``, ``backups``).
3. Filename token safeguards (e.g., unblinding keys, reviewer sheets).
4. Optional strict allowlist roots for controlled discovery passes.

No protected file is ever opened, read, hashed, copied, or executed by
policy evaluation — all checks operate strictly on path strings.
"""

from __future__ import annotations

import os
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path

from jasyn.core.exceptions import DataProtectionError

DEFAULT_PROTECTED_EXACT_PATHS: frozenset[str] = frozenset(
    {
        "data/processed/annotation/pilot_20_key_DO_NOT_SHARE_WITH_REVIEWERS.csv",
        "data/processed/phase10_validation/checkpoints/phase10_unblinding_key_231.csv",
        "data/processed/phase9_prohibited_marketplace/checkpoints/phase9_human_review_unblinding_key.csv",
    }
)

DEFAULT_PROTECTED_DIR_NAMES: frozenset[str] = frozenset(
    {
        "checkpoints",
        "backups",
    }
)

DEFAULT_PROTECTED_NAME_TOKENS: tuple[str, ...] = (
    "unblinding",
    "do_not_share",
    "_key_",
    "reviewer_key",
    "reviewer_r1",
    "reviewer_r2",
    "_r1.csv",
    "_r2.csv",
)

DEFAULT_PROTECTED_EXTENSIONS: frozenset[str] = frozenset(
    {
        ".sqlite-wal",
        ".sqlite-shm",
        ".sqlite-journal",
        ".key",
        ".pem",
    }
)


def normalize_relative_path(path: Path | str, root: Path | None = None) -> str:
    """Normalize a path into lowercase-safe POSIX format relative to ``root`` if given."""
    candidate = Path(path)
    if root is not None:
        try:
            rel = candidate.resolve().relative_to(root.resolve())
            return rel.as_posix().lstrip("/")
        except ValueError:
            pass
    return str(path).replace("\\", "/").lstrip("./")


@dataclass(frozen=True)
class ProtectionDecision:
    """Result of evaluating a path against a ``ProtectionPolicy``."""

    path: str
    allowed: bool
    reason: str
    rule_id: str | None = None


@dataclass(frozen=True)
class ProtectionPolicy:
    """Immutable access-control policy governing source dataset discovery and reads."""

    exact_excluded_paths: frozenset[str] = field(
        default_factory=lambda: DEFAULT_PROTECTED_EXACT_PATHS
    )
    excluded_dir_names: frozenset[str] = field(
        default_factory=lambda: DEFAULT_PROTECTED_DIR_NAMES
    )
    excluded_name_tokens: tuple[str, ...] = DEFAULT_PROTECTED_NAME_TOKENS
    excluded_extensions: frozenset[str] = field(
        default_factory=lambda: DEFAULT_PROTECTED_EXTENSIONS
    )
    allowed_prefixes: tuple[str, ...] = ()

    def evaluate(self, path: Path | str, *, root: Path | None = None) -> ProtectionDecision:
        """Evaluate whether ``path`` may be opened or included in ordinary processing.

        Never touches the filesystem beyond lexical/resolve normalization.
        """
        norm = normalize_relative_path(path, root=root)
        norm_lower = norm.lower()
        exact_lower = {p.lower().replace("\\", "/").lstrip("/") for p in self.exact_excluded_paths}

        if norm_lower in exact_lower:
            return ProtectionDecision(
                path=norm,
                allowed=False,
                reason="Exact path is designated restricted research material.",
                rule_id="exact_excluded_path",
            )

        parts = norm_lower.split("/")
        dir_parts = set(parts[:-1])
        name = parts[-1] if parts else ""

        matched_dirs = sorted(dir_parts & {d.lower() for d in self.excluded_dir_names})
        if matched_dirs:
            return ProtectionDecision(
                path=norm,
                allowed=False,
                reason=f"Path resides inside protected directory segment: {matched_dirs[0]!r}.",
                rule_id=f"protected_dir:{matched_dirs[0]}",
            )
        if name in {d.lower() for d in self.excluded_dir_names}:
            return ProtectionDecision(
                path=norm,
                allowed=False,
                reason=f"Directory itself is protected: {name!r}.",
                rule_id=f"protected_dir:{name}",
            )

        for ext in sorted(self.excluded_extensions):
            if name.endswith(ext.lower()):
                return ProtectionDecision(
                    path=norm,
                    allowed=False,
                    reason=f"File extension {ext!r} is excluded from ordinary processing.",
                    rule_id=f"protected_ext:{ext}",
                )

        for token in self.excluded_name_tokens:
            if token.lower() in name:
                return ProtectionDecision(
                    path=norm,
                    allowed=False,
                    reason=f"Filename matches restricted token: {token!r}.",
                    rule_id=f"protected_token:{token}",
                )

        if self.allowed_prefixes:
            prefixes = tuple(p.lower().replace("\\", "/").strip("/") + "/" for p in self.allowed_prefixes)
            if not any(norm_lower.startswith(prefix) or norm_lower == prefix.rstrip("/") for prefix in prefixes):
                return ProtectionDecision(
                    path=norm,
                    allowed=False,
                    reason="Path is outside the configured allowlist prefixes.",
                    rule_id="outside_allowlist",
                )

        return ProtectionDecision(path=norm, allowed=True, reason="Allowed by protection policy.")

    def is_protected(self, path: Path | str, *, root: Path | None = None) -> bool:
        """Return True if ``path`` is blocked by this policy."""
        return not self.evaluate(path, root=root).allowed

    def assert_allowed(self, path: Path | str, *, root: Path | None = None) -> Path:
        """Raise ``DataProtectionError`` if ``path`` is protected; otherwise return resolved Path."""
        decision = self.evaluate(path, root=root)
        if not decision.allowed:
            raise DataProtectionError(
                f"Access blocked for protected resource {decision.path!r} "
                f"[{decision.rule_id}]: {decision.reason}"
            )
        return Path(path).expanduser().resolve()

    def iter_allowed_files(
        self,
        base_dir: Path | str,
        *,
        root: Path | None = None,
    ) -> Iterator[Path]:
        """Yield files beneath ``base_dir`` while pruning protected directories before descent."""
        base = Path(base_dir).expanduser().resolve()
        if not base.exists() or not base.is_dir():
            return

        effective_root = root.resolve() if root is not None else None
        excluded_dirs_lower = {d.lower() for d in self.excluded_dir_names}

        for current_root, dirnames, filenames in os.walk(base):
            current_path = Path(current_root)
            # Prune protected directories in place so os.walk never enters them.
            dirnames[:] = sorted(
                d
                for d in dirnames
                if d.lower() not in excluded_dirs_lower
                and not self.is_protected(current_path / d, root=effective_root)
            )
            for filename in sorted(filenames):
                candidate = current_path / filename
                if not self.is_protected(candidate, root=effective_root):
                    yield candidate


def default_protection_policy(*, allowed_prefixes: tuple[str, ...] = ()) -> ProtectionPolicy:
    """Return the default JASYN Research 2.0 protection policy."""
    return ProtectionPolicy(allowed_prefixes=allowed_prefixes)
