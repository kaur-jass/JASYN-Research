"""Structured exception hierarchy for JASYN Research 2.0."""

from __future__ import annotations


class JasynError(Exception):
    """Base exception for all JASYN Research 2.0 errors."""


class PathResolutionError(JasynError):
    """Raised when the project root or a required path cannot be resolved safely."""


class ConfigurationError(JasynError):
    """Raised when configuration loading or validation fails."""


class DataProtectionError(JasynError):
    """Raised when an operation attempts to access a protected or restricted resource."""


class ReadOnlyViolationError(DataProtectionError):
    """Raised when code attempts to write to a read-only source location or database."""


class StorageError(JasynError):
    """Raised when reading or inspecting a storage resource fails."""


class DataFormatError(StorageError):
    """Raised when input data violates expected structure or encoding."""


class DependencyUnavailableError(JasynError):
    """Raised when an optional external dependency or CLI tool is not installed."""


class ProvenanceError(JasynError):
    """Raised when provenance recording or validation fails."""
