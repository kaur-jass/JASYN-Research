"""Persistent identifier and bibliographic format validators."""

from __future__ import annotations

import re

_DOI_RE = re.compile(r"^10\.\d{4,9}/[-._;()/:A-Z0-9]+$", re.IGNORECASE)
_ARXIV_RE = re.compile(r"^(\d{4}\.\d{4,5}(?:v\d+)?|[a-z-]+(?:\.[A-Z]{2})?/\d{7}(?:v\d+)?)$", re.I)
_URL_RE = re.compile(r"^https?://[^\s]+$", re.IGNORECASE)


def normalize_doi(value: str | None) -> str | None:
    """Normalize a DOI string by stripping whitespace and resolver prefixes."""
    if not value:
        return None
    cleaned = value.strip()
    for prefix in ("https://doi.org/", "http://doi.org/", "doi:"):
        if cleaned.lower().startswith(prefix):
            cleaned = cleaned[len(prefix) :].strip()
    return cleaned.lower() or None


def is_valid_doi(value: str | None) -> bool:
    """Return True if ``value`` matches canonical Crossref/DataCite DOI syntax."""
    normalized = normalize_doi(value)
    return bool(normalized and _DOI_RE.match(normalized))


def normalize_arxiv_id(value: str | None) -> str | None:
    """Normalize an arXiv identifier by stripping ``arXiv:`` prefixes."""
    if not value:
        return None
    cleaned = value.strip()
    if cleaned.lower().startswith("arxiv:"):
        cleaned = cleaned[6:].strip()
    return cleaned or None


def is_valid_arxiv_id(value: str | None) -> bool:
    """Return True if ``value`` matches modern or legacy arXiv identifier syntax."""
    normalized = normalize_arxiv_id(value)
    return bool(normalized and _ARXIV_RE.match(normalized))


def is_valid_url(value: str | None) -> bool:
    """Return True if ``value`` is a syntactically valid HTTP(S) URL."""
    if not value:
        return False
    return bool(_URL_RE.match(value.strip()))


def normalize_title_for_dedup(title: str) -> str:
    """Lowercase and strip punctuation/whitespace for duplicate-title matching."""
    return re.sub(r"[^a-z0-9]+", " ", title.lower()).strip()
