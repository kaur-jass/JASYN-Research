"""Reusable literature-review validation, database, and integrity tooling."""

from jasyn.literature_review.database import LiteratureDatabase
from jasyn.literature_review.deduplication import find_duplicate_publications
from jasyn.literature_review.identifiers import (
    is_valid_arxiv_id,
    is_valid_doi,
    is_valid_url,
    normalize_arxiv_id,
    normalize_doi,
    normalize_title_for_dedup,
)
from jasyn.literature_review.integrity import check_corpus_integrity, check_markdown_citations
from jasyn.literature_review.records import (
    BibliographicVerification,
    LiteratureValidationError,
    PublicationRecord,
    ScreeningDecision,
    SearchExecutionRecord,
)

__all__ = [
    "BibliographicVerification",
    "LiteratureDatabase",
    "LiteratureValidationError",
    "PublicationRecord",
    "ScreeningDecision",
    "SearchExecutionRecord",
    "check_corpus_integrity",
    "check_markdown_citations",
    "find_duplicate_publications",
    "is_valid_arxiv_id",
    "is_valid_doi",
    "is_valid_url",
    "normalize_arxiv_id",
    "normalize_doi",
    "normalize_title_for_dedup",
]
