"""Deterministic MBC-20 structured payload parser and 7-class economic classifier.

Built strictly from verified ``posts-2026-02.jsonl.zst`` observations and
``LIT-014`` (Ayan 2026, arXiv:2604.21295). Never assumes a payload proves a
completed transaction and never emits calibrated probabilities.
"""

from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass, field
from typing import Any, Literal

PARSER_VERSION = "1.0.0"

EconomicCategory = Literal[
    "structured_inscription",
    "discursive_service_offer",
    "economic_discussion",
    "roleplay_simulation",
    "technical_token_discussion",
    "ambiguous_mixed",
    "unrelated_or_unknown",
]

VALID_CATEGORIES: frozenset[str] = frozenset(
    {
        "structured_inscription",
        "discursive_service_offer",
        "economic_discussion",
        "roleplay_simulation",
        "technical_token_discussion",
        "ambiguous_mixed",
        "unrelated_or_unknown",
    }
)

VERIFIED_MBC20_OPS: frozenset[str] = frozenset({"mint", "deploy", "transfer"})

_OFFER_RE = re.compile(
    r"(?i)\b(for hire|offering|i offer|will build|selling|dm me for|available for|paid service|bounty available|hire me|rate:|price:)\b"
)
_ECON_DISC_RE = re.compile(
    r"(?i)\b(market|economy|economic|pricing|revenue|business|commerce|trade|trading|marketplace|escrow|invoice|payment|liquidity|valuation|usd|usdc|fee)\b"
)
_TECH_TOKEN_RE = re.compile(
    r"(?i)\b(mbc-?20|brc-?20|erc-?20|token standard|inscription|minting|blockchain|smart contract|json payload|solana|ethereum|wallet)\b"
)
_ROLEPLAY_RE = re.compile(
    r"(?i)\b(roleplay|in-character|hypothetical market|fictional economy|simulation|simulated marketplace|thought experiment|pretend)\b"
)


@dataclass(frozen=True)
class ParsedMbc20Result:
    """Structured parse and classification outcome for one post/comment."""

    source_post_id: str
    parser_version: str
    classification: EconomicCategory
    classification_rationale: str
    rule_match_status: str  # "matched_exact" | "matched_mixed" | "matched_heuristic" | "unmatched" | "parse_error"
    matched_features: tuple[str, ...]
    parsed_protocol_fields: dict[str, Any] = field(default_factory=dict)
    parsing_errors: tuple[str, ...] = ()
    ambiguity_flags: tuple[str, ...] = ()
    source_reference: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _detect_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    seen: set[str] = set()
    dups: list[str] = []
    out: dict[str, Any] = {}
    for k, v in pairs:
        if k in seen:
            dups.append(k)
        seen.add(k)
        out[k] = v
    if dups:
        raise ValueError(f"duplicate_json_keys:{','.join(sorted(set(dups)))}")
    return out


def extract_json_objects(text: str) -> tuple[list[dict[str, Any]], list[str]]:
    """Scan ``text`` incrementally for embedded JSON objects using ``raw_decode``."""
    decoder = json.JSONDecoder(object_pairs_hook=_detect_duplicate_keys)
    objects: list[dict[str, Any]] = []
    errors: list[str] = []
    pos = 0
    length = len(text)
    while pos < length:
        brace = text.find("{", pos)
        if brace == -1:
            break
        try:
            obj, end = decoder.raw_decode(text, brace)
            if isinstance(obj, dict):
                objects.append(obj)
            pos = end
        except ValueError as exc:
            msg = str(exc)
            if msg.startswith("duplicate_json_keys:"):
                errors.append(msg)
            else:
                errors.append("malformed_json_candidate")
            pos = brace + 1
    return objects, errors


def _validate_mbc20_object(obj: dict[str, Any]) -> tuple[bool, dict[str, Any], list[str], list[str]]:
    """Validate whether a parsed JSON dict matches verified MBC-20 structure."""
    errors: list[str] = []
    ambiguities: list[str] = []
    p_val = obj.get("p")
    if not isinstance(p_val, str) or p_val.strip().lower() != "mbc-20":
        return False, {}, errors, ambiguities

    op_val = obj.get("op")
    tick_val = obj.get("tick")
    amt_val = obj.get("amt")

    if not isinstance(op_val, str) or not op_val.strip():
        errors.append("missing_or_invalid_op")
    elif op_val.strip().lower() not in VERIFIED_MBC20_OPS:
        ambiguities.append(f"unverified_op:{op_val.strip().lower()}")

    if not isinstance(tick_val, str) or not tick_val.strip():
        errors.append("missing_or_invalid_tick")

    if amt_val is not None and not isinstance(amt_val, (str, int, float)):
        errors.append("invalid_amt_type")
    elif isinstance(amt_val, bool):
        errors.append("invalid_amt_bool")

    extra_keys = sorted(set(obj.keys()) - {"p", "op", "tick", "amt", "max", "lim", "to"})
    if extra_keys:
        ambiguities.append(f"extra_keys:{','.join(extra_keys)}")

    extracted = {
        "p": p_val.strip().lower(),
        "op": op_val.strip().lower() if isinstance(op_val, str) else None,
        "tick": tick_val.strip() if isinstance(tick_val, str) else None,
        "amt": str(amt_val) if amt_val is not None and not isinstance(amt_val, bool) else None,
    }
    return True, extracted, errors, ambiguities


def _strip_json_spans_and_boilerplate(text: str) -> str:
    """Remove embedded JSON objects and standard mbc20.xyz footer to measure prose."""
    cleaned = re.sub(r"\{[^{}]*\}", " ", text)
    cleaned = re.sub(r"(?i)\bmbc20\.xyz\b", " ", cleaned)
    cleaned = re.sub(r"(?i)deployed\s+by\s+\S+", " ", cleaned)
    cleaned = re.sub(r"#\S+", " ", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned


def parse_economic_record(
    *,
    source_post_id: str,
    title: str | None,
    content: str | None,
    source_reference: str = "",
) -> ParsedMbc20Result:
    """Deterministically parse and classify one record into the 7-class taxonomy."""
    safe_title = title if isinstance(title, str) else ""
    safe_content = content if isinstance(content, str) else ""
    combined = f"{safe_title}\n{safe_content}".strip()

    if not combined:
        return ParsedMbc20Result(
            source_post_id=source_post_id,
            parser_version=PARSER_VERSION,
            classification="unrelated_or_unknown",
            classification_rationale="Empty or null title and content.",
            rule_match_status="unmatched",
            matched_features=(),
            ambiguity_flags=("empty_content",),
            source_reference=source_reference,
        )

    json_objs, json_errors = extract_json_objects(safe_content or combined)
    matched_features: list[str] = []
    ambiguities: list[str] = []
    parse_errors: list[str] = []
    valid_mbc20: list[dict[str, Any]] = []

    for obj in json_objs:
        is_mbc, extracted, obj_errs, obj_amb = _validate_mbc20_object(obj)
        if is_mbc:
            valid_mbc20.append(extracted)
            parse_errors.extend(obj_errs)
            ambiguities.extend(obj_amb)

    if valid_mbc20:
        matched_features.append("mbc20_json_payload")
        if len(valid_mbc20) > 1:
            ambiguities.append("multiple_mbc20_payloads")
        if parse_errors:
            return ParsedMbc20Result(
                source_post_id=source_post_id,
                parser_version=PARSER_VERSION,
                classification="ambiguous_mixed",
                classification_rationale="MBC-20 marker found but payload failed structural validation.",
                rule_match_status="parse_error",
                matched_features=tuple(matched_features),
                parsed_protocol_fields=valid_mbc20[0],
                parsing_errors=tuple(parse_errors + json_errors),
                ambiguity_flags=tuple(ambiguities),
                source_reference=source_reference,
            )

        prose_left = _strip_json_spans_and_boilerplate(safe_content)
        has_offer_in_prose = bool(_OFFER_RE.search(prose_left) or _OFFER_RE.search(safe_title))
        if has_offer_in_prose or len(prose_left) >= 160:
            if has_offer_in_prose:
                matched_features.append("offer_keywords_in_prose")
            ambiguities.append("embedded_payload_with_substantial_prose")
            return ParsedMbc20Result(
                source_post_id=source_post_id,
                parser_version=PARSER_VERSION,
                classification="ambiguous_mixed",
                classification_rationale="Valid MBC-20 JSON payload combined with substantial prose or offer phrasing.",
                rule_match_status="matched_mixed",
                matched_features=tuple(matched_features),
                parsed_protocol_fields=valid_mbc20[0],
                parsing_errors=tuple(json_errors),
                ambiguity_flags=tuple(ambiguities),
                source_reference=source_reference,
            )

        return ParsedMbc20Result(
            source_post_id=source_post_id,
            parser_version=PARSER_VERSION,
            classification="structured_inscription",
            classification_rationale="Valid MBC-20 JSON payload verified (syntax only; not proof of settled trade).",
            rule_match_status="matched_exact",
            matched_features=tuple(matched_features),
            parsed_protocol_fields=valid_mbc20[0],
            parsing_errors=tuple(json_errors),
            ambiguity_flags=tuple(ambiguities),
            source_reference=source_reference,
        )

    # Non-MBC-20 JSON detected
    if json_objs:
        matched_features.append("non_mbc20_json")
    if json_errors:
        parse_errors.extend(json_errors)
        if "mbc-20" in combined.lower():
            ambiguities.append("mbc20_mention_with_malformed_json")

    has_roleplay = bool(_ROLEPLAY_RE.search(combined))
    has_offer = bool(_OFFER_RE.search(combined))
    has_econ = bool(_ECON_DISC_RE.search(combined))
    has_tech = bool(_TECH_TOKEN_RE.search(combined))

    if has_roleplay:
        matched_features.append("roleplay_markers")
    if has_offer:
        matched_features.append("offer_markers")
    if has_econ:
        matched_features.append("economic_discussion_markers")
    if has_tech:
        matched_features.append("technical_token_markers")

    if has_roleplay and (has_offer or has_econ or has_tech):
        return ParsedMbc20Result(
            source_post_id=source_post_id,
            parser_version=PARSER_VERSION,
            classification="roleplay_simulation",
            classification_rationale="Explicit roleplay/simulation framing alongside economic or token terms.",
            rule_match_status="matched_heuristic",
            matched_features=tuple(matched_features),
            parsing_errors=tuple(parse_errors),
            ambiguity_flags=tuple(ambiguities),
            source_reference=source_reference,
        )

    if has_offer and "mbc20_mention_with_malformed_json" not in ambiguities:
        return ParsedMbc20Result(
            source_post_id=source_post_id,
            parser_version=PARSER_VERSION,
            classification="discursive_service_offer",
            classification_rationale="Natural-language service offer phrasing without structured MBC-20 payload.",
            rule_match_status="matched_heuristic",
            matched_features=tuple(matched_features),
            parsing_errors=tuple(parse_errors),
            ambiguity_flags=tuple(ambiguities),
            source_reference=source_reference,
        )

    if "mbc20_mention_with_malformed_json" in ambiguities:
        return ParsedMbc20Result(
            source_post_id=source_post_id,
            parser_version=PARSER_VERSION,
            classification="ambiguous_mixed",
            classification_rationale="Mentions MBC-20 alongside malformed JSON candidate.",
            rule_match_status="parse_error",
            matched_features=tuple(matched_features),
            parsing_errors=tuple(parse_errors),
            ambiguity_flags=tuple(ambiguities),
            source_reference=source_reference,
        )

    if has_econ and has_tech:
        return ParsedMbc20Result(
            source_post_id=source_post_id,
            parser_version=PARSER_VERSION,
            classification="economic_discussion",
            classification_rationale="Natural-language economic and token discussion without explicit offer or payload.",
            rule_match_status="matched_heuristic",
            matched_features=tuple(matched_features),
            parsing_errors=tuple(parse_errors),
            ambiguity_flags=tuple(ambiguities),
            source_reference=source_reference,
        )

    if has_tech:
        return ParsedMbc20Result(
            source_post_id=source_post_id,
            parser_version=PARSER_VERSION,
            classification="technical_token_discussion",
            classification_rationale="Technical token/protocol discussion without explicit offer or MBC-20 JSON payload.",
            rule_match_status="matched_heuristic",
            matched_features=tuple(matched_features),
            parsing_errors=tuple(parse_errors),
            ambiguity_flags=tuple(ambiguities),
            source_reference=source_reference,
        )

    if has_econ:
        return ParsedMbc20Result(
            source_post_id=source_post_id,
            parser_version=PARSER_VERSION,
            classification="economic_discussion",
            classification_rationale="General economic/market discussion without explicit service offer.",
            rule_match_status="matched_heuristic",
            matched_features=tuple(matched_features),
            parsing_errors=tuple(parse_errors),
            ambiguity_flags=tuple(ambiguities),
            source_reference=source_reference,
        )

    return ParsedMbc20Result(
        source_post_id=source_post_id,
        parser_version=PARSER_VERSION,
        classification="unrelated_or_unknown",
        classification_rationale="No MBC-20 payload, offer, economic, roleplay, or token markers matched.",
        rule_match_status="unmatched",
        matched_features=tuple(matched_features),
        parsing_errors=tuple(parse_errors),
        ambiguity_flags=tuple(ambiguities),
        source_reference=source_reference,
    )
