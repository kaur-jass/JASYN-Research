"""Reusable data-quality, archive inventory, integrity, and sufficiency auditing."""

from jasyn.data_quality.archive_inventory import ArchiveAuditResult, audit_jsonl_archive
from jasyn.data_quality.audit_metrics import (
    AuditCheckpointLog,
    AuditMetric,
    AuditRunRecord,
    MetricStatus,
    extract_year_month,
    parse_iso_timestamp,
    stream_json_array,
)
from jasyn.data_quality.dataset_completeness import (
    DatasetProfile,
    detect_csv_numeric_inconsistencies,
    profile_csv_file,
    profile_json_file,
    profile_sqlite_file,
)
from jasyn.data_quality.duplicate_detection import DuplicateTracker, compute_cross_period_overlap
from jasyn.data_quality.entity_linkage_readiness import (
    IdentifierReadinessProfile,
    assess_identifier_column,
    is_valid_uuid,
)
from jasyn.data_quality.interaction_coverage import audit_interactions_database
from jasyn.data_quality.referential_integrity import (
    ReconciliationResult,
    reconcile_id_sets,
    summarize_numeric_reconciliation,
)
from jasyn.data_quality.research_sufficiency import (
    InvestigationSufficiency,
    SufficiencyLevel,
    summarize_sufficiency_counts,
)
from jasyn.data_quality.schema_drift import (
    SchemaAccumulator,
    SchemaDriftEntry,
    compare_schemas,
    detect_drift_series,
    observe_value_type,
)
from jasyn.data_quality.temporal_coverage import (
    TemporalAccumulator,
    build_monthly_coverage_matrix,
    classify_month_coverage,
    find_missing_months,
    utc_cutoff_from_iso,
)

__all__ = [
    "ArchiveAuditResult",
    "AuditCheckpointLog",
    "AuditMetric",
    "AuditRunRecord",
    "DatasetProfile",
    "DuplicateTracker",
    "IdentifierReadinessProfile",
    "InvestigationSufficiency",
    "MetricStatus",
    "ReconciliationResult",
    "SchemaAccumulator",
    "SchemaDriftEntry",
    "SufficiencyLevel",
    "TemporalAccumulator",
    "assess_identifier_column",
    "audit_interactions_database",
    "audit_jsonl_archive",
    "build_monthly_coverage_matrix",
    "classify_month_coverage",
    "compare_schemas",
    "compute_cross_period_overlap",
    "detect_csv_numeric_inconsistencies",
    "detect_drift_series",
    "extract_year_month",
    "find_missing_months",
    "is_valid_uuid",
    "observe_value_type",
    "parse_iso_timestamp",
    "profile_csv_file",
    "profile_json_file",
    "profile_sqlite_file",
    "reconcile_id_sets",
    "stream_json_array",
    "summarize_numeric_reconciliation",
    "summarize_sufficiency_counts",
    "utc_cutoff_from_iso",
]
