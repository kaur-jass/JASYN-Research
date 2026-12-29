"""Canonical post ingestion and authoritative read-only interaction loaders."""

from jasyn.ingestion.canonical_ingestion import IngestionStats, run_canonical_post_ingestion
from jasyn.ingestion.canonical_post import (
    CANONICAL_POST_SCHEMA_VERSION,
    KNOWN_POST_FIELDS,
    CanonicalPost,
    canonicalize_post_record,
    compute_schema_variant_id,
)
from jasyn.ingestion.interactions_loader import (
    GlobalEdge,
    InteractionsLoader,
    MonthlyEdge,
    NodeDegree,
    WeeklyEdge,
)

__all__ = [
    "CANONICAL_POST_SCHEMA_VERSION",
    "KNOWN_POST_FIELDS",
    "CanonicalPost",
    "GlobalEdge",
    "InteractionsLoader",
    "MonthlyEdge",
    "NodeDegree",
    "WeeklyEdge",
    "canonicalize_post_record",
    "compute_schema_variant_id",
    "run_canonical_post_ingestion",
]
