"""Reference and citation integrity checks across corpus and reports."""

from __future__ import annotations

import re
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from jasyn.literature_review.deduplication import find_duplicate_publications
from jasyn.literature_review.identifiers import is_valid_arxiv_id, is_valid_doi, is_valid_url
from jasyn.literature_review.records import PublicationRecord

_CITATION_ID_RE = re.compile(r"\bLIT-\d{3}\b")


def check_corpus_integrity(records: Sequence[PublicationRecord]) -> dict[str, Any]:
    """Validate identifiers, duplicates, and metadata completeness across records."""
    seen_ids: set[str] = set()
    duplicate_pub_ids: list[str] = []
    invalid_dois: list[str] = []
    invalid_arxiv: list[str] = []
    invalid_urls: list[str] = []
    missing_persistent_id: list[str] = []

    for rec in records:
        if rec.pub_id in seen_ids:
            duplicate_pub_ids.append(rec.pub_id)
        seen_ids.add(rec.pub_id)

        if rec.doi and not is_valid_doi(rec.doi):
            invalid_dois.append(rec.pub_id)
        if rec.arxiv_id and not is_valid_arxiv_id(rec.arxiv_id):
            invalid_arxiv.append(rec.pub_id)
        if rec.url and not is_valid_url(rec.url):
            invalid_urls.append(rec.pub_id)
        if not rec.doi and not rec.arxiv_id and not rec.url:
            missing_persistent_id.append(rec.pub_id)

    content_duplicates = find_duplicate_publications(records)
    return {
        "total_records": len(records),
        "duplicate_pub_ids": duplicate_pub_ids,
        "content_duplicates": [
            {"first": a, "duplicate": b, "reason": r} for a, b, r in content_duplicates
        ],
        "invalid_dois": invalid_dois,
        "invalid_arxiv_ids": invalid_arxiv,
        "invalid_urls": invalid_urls,
        "missing_any_identifier_or_url": missing_persistent_id,
        "passed": not (
            duplicate_pub_ids
            or content_duplicates
            or invalid_dois
            or invalid_arxiv
            or invalid_urls
            or missing_persistent_id
        ),
    }


def check_markdown_citations(
    markdown_paths: Sequence[Path],
    valid_pub_ids: set[str],
) -> dict[str, Any]:
    """Verify every ``LIT-XXX`` citation in Markdown files exists in the corpus."""
    cited_all: set[str] = set()
    missing_by_file: dict[str, list[str]] = {}
    for path in markdown_paths:
        text = path.read_text(encoding="utf-8")
        found = set(_CITATION_ID_RE.findall(text))
        cited_all |= found
        unknown = sorted(found - valid_pub_ids)
        if unknown:
            missing_by_file[path.as_posix()] = unknown

    return {
        "files_checked": len(markdown_paths),
        "unique_citations_found": len(cited_all),
        "unknown_citations_by_file": missing_by_file,
        "uncited_corpus_ids": sorted(valid_pub_ids - cited_all),
        "passed": not missing_by_file,
    }
