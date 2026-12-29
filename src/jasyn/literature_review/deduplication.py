"""Duplicate detection for candidate bibliographic records."""

from __future__ import annotations

from collections.abc import Sequence

from jasyn.literature_review.identifiers import (
    normalize_arxiv_id,
    normalize_doi,
    normalize_title_for_dedup,
)
from jasyn.literature_review.records import PublicationRecord


def find_duplicate_publications(records: Sequence[PublicationRecord]) -> list[tuple[str, str, str]]:
    """Return ``(first_pub_id, dup_pub_id, match_reason)`` for duplicate records."""
    seen_doi: dict[str, str] = {}
    seen_arxiv: dict[str, str] = {}
    seen_title: dict[str, str] = {}
    duplicates: list[tuple[str, str, str]] = []

    for rec in records:
        matched: tuple[str, str] | None = None
        doi = normalize_doi(rec.doi)
        if doi:
            if doi in seen_doi:
                matched = (seen_doi[doi], f"doi:{doi}")
            else:
                seen_doi[doi] = rec.pub_id

        arxiv = normalize_arxiv_id(rec.arxiv_id)
        if matched is None and arxiv:
            base_arxiv = arxiv.split("v", 1)[0].lower()
            if base_arxiv in seen_arxiv:
                matched = (seen_arxiv[base_arxiv], f"arxiv_id:{base_arxiv}")
            else:
                seen_arxiv[base_arxiv] = rec.pub_id

        norm_title = normalize_title_for_dedup(rec.title)
        if matched is None and norm_title:
            if norm_title in seen_title:
                matched = (seen_title[norm_title], "normalized_title")
            else:
                seen_title[norm_title] = rec.pub_id

        if matched is not None:
            duplicates.append((matched[0], rec.pub_id, matched[1]))

    return duplicates
