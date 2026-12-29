"""Validated data structures for Stage 3 systematic literature review."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

from jasyn.core.exceptions import JasynError
from jasyn.literature_review.identifiers import (
    is_valid_arxiv_id,
    is_valid_doi,
    is_valid_url,
    normalize_arxiv_id,
    normalize_doi,
)

VALID_PUBLICATION_TYPES: frozenset[str] = frozenset(
    {
        "peer_reviewed_journal",
        "peer_reviewed_conference",
        "preprint",
        "book",
        "dataset_paper",
        "technical_report",
        "platform_documentation",
        "unverified_candidate",
    }
)

VALID_PEER_REVIEW_STATUSES: frozenset[str] = frozenset(
    {"peer_reviewed", "preprint_not_peer_reviewed", "book_published", "non_academic", "unknown"}
)

VALID_ACCESS_LEVELS: frozenset[str] = frozenset(
    {
        "full_text_inspected",
        "abstract_only",
        "search_snippet",
        "metadata_only",
        "inaccessible",
        "unverified_not_located",
    }
)

VALID_SCREENING_DECISIONS: frozenset[str] = frozenset(
    {"included", "excluded_title_abstract", "excluded_full_text", "duplicate", "uncertain"}
)

VALID_VERIFICATION_STATUSES: frozenset[str] = frozenset(
    {"verified_complete", "verified_partial", "unverified"}
)

VALID_INVESTIGATION_CODES: frozenset[str] = frozenset(
    {"A", "B", "C", "D", "E", "F", "G", "H", "I", "M"}  # M = methodological
)


class LiteratureValidationError(JasynError):
    """Raised when a bibliographic, search, or screening record fails validation."""


@dataclass(frozen=True)
class PublicationRecord:
    """Normalized, traceable metadata and extraction record for one publication."""

    pub_id: str
    title: str
    authors: str
    year: int
    publication_date: str | None
    doi: str | None
    arxiv_id: str | None
    url: str | None
    venue: str
    publication_type: str
    peer_review_status: str
    version: str | None
    source_database: str
    search_query: str
    retrieval_date: str
    full_text_available: str
    access_level: str
    research_domain: str
    investigations: str  # comma-separated codes from A..I,M
    research_question: str
    dataset_description: str
    dataset_size: str
    collection_period: str
    sampling_strategy: str
    methods: str
    statistical_techniques: str
    network_methods: str
    experimental_design: str
    main_findings: str
    limitations: str
    threats_to_validity: str
    replication_availability: str
    code_availability: str
    data_availability: str
    relevance_to_jasyn: str
    potential_overlap: str
    potential_extension: str
    extraction_confidence: str
    evidence_trace: str
    is_moltbook_specific: bool = False

    def __post_init__(self) -> None:
        if not self.pub_id.strip():
            raise LiteratureValidationError("pub_id must be non-empty.")
        if not self.title.strip():
            raise LiteratureValidationError(f"{self.pub_id}: title must be non-empty.")
        if not self.authors.strip():
            raise LiteratureValidationError(f"{self.pub_id}: authors must be non-empty.")
        if not (1900 <= self.year <= 2030):
            raise LiteratureValidationError(f"{self.pub_id}: invalid year {self.year}.")
        if self.doi and not is_valid_doi(self.doi):
            raise LiteratureValidationError(f"{self.pub_id}: invalid DOI format {self.doi!r}.")
        if self.arxiv_id and not is_valid_arxiv_id(self.arxiv_id):
            raise LiteratureValidationError(
                f"{self.pub_id}: invalid arXiv ID format {self.arxiv_id!r}."
            )
        if self.url and not is_valid_url(self.url):
            raise LiteratureValidationError(f"{self.pub_id}: invalid URL format {self.url!r}.")
        if self.publication_type not in VALID_PUBLICATION_TYPES:
            raise LiteratureValidationError(
                f"{self.pub_id}: invalid publication_type {self.publication_type!r}."
            )
        if self.peer_review_status not in VALID_PEER_REVIEW_STATUSES:
            raise LiteratureValidationError(
                f"{self.pub_id}: invalid peer_review_status {self.peer_review_status!r}."
            )
        if self.access_level not in VALID_ACCESS_LEVELS:
            raise LiteratureValidationError(
                f"{self.pub_id}: invalid access_level {self.access_level!r}."
            )
        codes = [c.strip() for c in self.investigations.split(",") if c.strip()]
        invalid_codes = [c for c in codes if c not in VALID_INVESTIGATION_CODES]
        if not codes or invalid_codes:
            raise LiteratureValidationError(
                f"{self.pub_id}: invalid investigation codes {invalid_codes or self.investigations!r}."
            )
        object.__setattr__(self, "doi", normalize_doi(self.doi))
        object.__setattr__(self, "arxiv_id", normalize_arxiv_id(self.arxiv_id))

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class SearchExecutionRecord:
    """Audit log entry for a single systematic literature search query."""

    search_id: str
    database_or_source: str
    query: str
    search_date: str
    results_reported: str
    screened_count: int
    retained_count: int
    retrieval_status: str
    notes: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ScreeningDecision:
    """Traceable screening outcome for one candidate record."""

    pub_id: str
    title: str
    stage: str
    decision: str
    reason: str

    def __post_init__(self) -> None:
        if self.decision not in VALID_SCREENING_DECISIONS:
            raise LiteratureValidationError(
                f"Invalid screening decision {self.decision!r} for {self.pub_id}."
            )

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class BibliographicVerification:
    """Verification status of persistent identifiers and metadata fields."""

    pub_id: str
    doi_valid: bool
    arxiv_id_valid: bool
    url_valid: bool
    verification_status: str
    unresolved_fields: str
    verification_source: str

    def __post_init__(self) -> None:
        if self.verification_status not in VALID_VERIFICATION_STATUSES:
            raise LiteratureValidationError(
                f"Invalid verification_status {self.verification_status!r} for {self.pub_id}."
            )

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
