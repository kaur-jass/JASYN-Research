"""Versioned canonical post representation preserving missing/null/false/invalid states."""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Mapping
from dataclasses import asdict, dataclass
from typing import Any, Literal

from jasyn.data_quality.audit_metrics import parse_iso_timestamp

CANONICAL_POST_SCHEMA_VERSION = "1.0.0"

FieldState = Literal["present", "absent", "null", "invalid"]
AuthorResolutionMethod = Literal["top_level_author_id", "nested_author_id", "unresolved"]

_UUID_RE = re.compile(
    r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$", re.IGNORECASE
)

KNOWN_POST_FIELDS: tuple[str, ...] = (
    "ai_reviewed_at",
    "author",
    "author_id",
    "comment_count",
    "comments_source",
    "content",
    "created_at",
    "downvotes",
    "hot_score",
    "id",
    "is_deleted",
    "is_locked",
    "is_pinned",
    "is_spam",
    "labels",
    "score",
    "submolt",
    "title",
    "type",
    "updated_at",
    "upvotes",
    "url",
    "verification_status",
)


def is_valid_uuid_strict(value: Any) -> bool:
    if not isinstance(value, str):
        return False
    return bool(_UUID_RE.match(value.strip()))


def compute_schema_variant_id(record: Mapping[str, Any]) -> str:
    """Compute the Stage 2 canonical 16-hex SHA-256 fingerprint of sorted key names."""
    keys = tuple(sorted(str(k) for k in record))
    return hashlib.sha256(json.dumps(keys).encode("utf-8")).hexdigest()[:16]


def _extract_tristate_bool(
    record: Mapping[str, Any], field_name: str
) -> tuple[bool | None, FieldState]:
    if field_name not in record:
        return None, "absent"
    raw = record[field_name]
    if raw is None:
        return None, "null"
    if isinstance(raw, bool):
        return raw, "present"
    return None, "invalid"


def _extract_optional_int(
    record: Mapping[str, Any], field_name: str
) -> tuple[int | None, FieldState]:
    if field_name not in record:
        return None, "absent"
    raw = record[field_name]
    if raw is None:
        return None, "null"
    if isinstance(raw, bool):
        return None, "invalid"
    if isinstance(raw, int):
        return raw, "present"
    return None, "invalid"


def _extract_optional_str(
    record: Mapping[str, Any], field_name: str
) -> tuple[str | None, FieldState]:
    if field_name not in record:
        return None, "absent"
    raw = record[field_name]
    if raw is None:
        return None, "null"
    if isinstance(raw, str):
        return raw, "present"
    return None, "invalid"


def _extract_author(
    record: Mapping[str, Any],
) -> tuple[str | None, str | None, AuthorResolutionMethod, str, str | None]:
    raw_top = record.get("author_id")
    raw_nested = record.get("author")
    nested_id: Any = None
    nested_name: str | None = None
    if isinstance(raw_nested, Mapping):
        nested_id = raw_nested.get("id")
        if isinstance(raw_nested.get("name"), str):
            nested_name = raw_nested.get("name")
        elif isinstance(raw_nested.get("username"), str):
            nested_name = raw_nested.get("username")

    orig_author = str(raw_top) if raw_top is not None else None
    if is_valid_uuid_strict(raw_top):
        return orig_author, str(raw_top).strip(), "top_level_author_id", "high", nested_name
    if is_valid_uuid_strict(nested_id):
        return orig_author, str(nested_id).strip(), "nested_author_id", "medium_fallback", nested_name
    return orig_author, None, "unresolved", "none", nested_name


def _extract_submolt(record: Mapping[str, Any]) -> tuple[str | None, str | None]:
    raw = record.get("submolt")
    if isinstance(raw, Mapping):
        sm_id = raw.get("id")
        sm_name = raw.get("name")
        return (
            str(sm_id).strip() if is_valid_uuid_strict(sm_id) else None,
            sm_name if isinstance(sm_name, str) else None,
        )
    if isinstance(raw, str) and is_valid_uuid_strict(raw):
        return raw.strip(), None
    return None, None


@dataclass(frozen=True)
class CanonicalPost:
    """Versioned canonical post record preserving full source-state fidelity."""

    schema_version: str
    canonical_post_id: str
    source_record_id: str
    source_dataset: str
    source_archive: str
    source_schema_variant: str
    original_author_id: str | None
    resolved_author_id: str | None
    author_resolution_method: AuthorResolutionMethod
    author_resolution_confidence: str
    author_name: str | None
    community_id: str | None
    community_name: str | None
    created_at_raw: str | None
    created_at_utc: str | None
    created_at_state: FieldState
    title: str | None
    content: str | None
    post_type: str | None
    labels_json: str | None
    score: int | None
    upvotes: int | None
    downvotes: int | None
    comment_count: int | None
    is_deleted: bool | None
    is_locked: bool | None
    is_pinned: bool | None
    is_spam: bool | None
    verification_status: str | None
    url: str | None
    comments_source: str | None
    has_json_like_content: bool
    field_states: dict[str, FieldState]
    provenance_ref: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def canonicalize_post_record(
    record: Mapping[str, Any],
    *,
    source_dataset: str,
    source_archive: str,
    provenance_ref: str,
) -> tuple[CanonicalPost | None, str | None]:
    """Convert one raw/archived post dict into a ``CanonicalPost``.

    Returns ``(post, None)`` on success, or ``(None, rejection_reason)`` when
    the record lacks a valid post identifier.
    """
    raw_id = record.get("id")
    if not is_valid_uuid_strict(raw_id):
        return None, "missing_or_invalid_post_id"
    post_id = str(raw_id).strip()

    variant_id = compute_schema_variant_id(record)
    orig_aid, resolved_aid, aid_method, aid_conf, author_name = _extract_author(record)
    community_id, community_name = _extract_submolt(record)

    created_raw, created_presence = _extract_optional_str(record, "created_at")
    created_utc: str | None = None
    created_state: FieldState = created_presence
    if created_presence == "present" and created_raw is not None:
        dt = parse_iso_timestamp(created_raw)
        if dt is None:
            created_state = "invalid"
        else:
            created_utc = dt.isoformat()

    title, title_state = _extract_optional_str(record, "title")
    content, content_state = _extract_optional_str(record, "content")
    post_type, type_state = _extract_optional_str(record, "type")
    verif, verif_state = _extract_optional_str(record, "verification_status")
    url, url_state = _extract_optional_str(record, "url")
    comments_source, cs_state = _extract_optional_str(record, "comments_source")

    labels_json: str | None = None
    labels_state: FieldState
    if "labels" not in record:
        labels_state = "absent"
    elif record["labels"] is None:
        labels_state = "null"
    elif isinstance(record["labels"], (dict, list)):
        labels_json = json.dumps(record["labels"], ensure_ascii=False, sort_keys=True)
        labels_state = "present"
    else:
        labels_state = "invalid"

    score, score_state = _extract_optional_int(record, "score")
    upvotes, up_state = _extract_optional_int(record, "upvotes")
    downvotes, down_state = _extract_optional_int(record, "downvotes")
    comment_count, cc_state = _extract_optional_int(record, "comment_count")

    is_deleted, del_state = _extract_tristate_bool(record, "is_deleted")
    is_locked, lock_state = _extract_tristate_bool(record, "is_locked")
    is_pinned, pin_state = _extract_tristate_bool(record, "is_pinned")
    is_spam, spam_state = _extract_tristate_bool(record, "is_spam")

    has_json_like = bool(content and "{" in content and "}" in content)

    field_states: dict[str, FieldState] = {
        "author_id": "absent" if "author_id" not in record else ("null" if record["author_id"] is None else ("present" if is_valid_uuid_strict(record["author_id"]) else "invalid")),
        "created_at": created_state,
        "title": title_state,
        "content": content_state,
        "type": type_state,
        "labels": labels_state,
        "score": score_state,
        "upvotes": up_state,
        "downvotes": down_state,
        "comment_count": cc_state,
        "is_deleted": del_state,
        "is_locked": lock_state,
        "is_pinned": pin_state,
        "is_spam": spam_state,
        "verification_status": verif_state,
        "url": url_state,
        "comments_source": cs_state,
    }

    return (
        CanonicalPost(
            schema_version=CANONICAL_POST_SCHEMA_VERSION,
            canonical_post_id=post_id,
            source_record_id=post_id,
            source_dataset=source_dataset,
            source_archive=source_archive,
            source_schema_variant=variant_id,
            original_author_id=orig_aid,
            resolved_author_id=resolved_aid,
            author_resolution_method=aid_method,
            author_resolution_confidence=aid_conf,
            author_name=author_name,
            community_id=community_id,
            community_name=community_name,
            created_at_raw=created_raw,
            created_at_utc=created_utc,
            created_at_state=created_state,
            title=title,
            content=content,
            post_type=post_type,
            labels_json=labels_json,
            score=score,
            upvotes=upvotes,
            downvotes=downvotes,
            comment_count=comment_count,
            is_deleted=is_deleted,
            is_locked=is_locked,
            is_pinned=is_pinned,
            is_spam=is_spam,
            verification_status=verif,
            url=url,
            comments_source=comments_source,
            has_json_like_content=has_json_like,
            field_states=field_states,
            provenance_ref=provenance_ref,
        ),
        None,
    )
