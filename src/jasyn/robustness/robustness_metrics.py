"""Shared F robustness utilities: burstiness, co-action, duplication, spam bounds, concentration."""

from __future__ import annotations

import hashlib
import math
import re
from collections import Counter, defaultdict
from collections.abc import Sequence
from dataclasses import asdict, dataclass
from datetime import datetime
from typing import Any

ROBUSTNESS_VERSION = "1.0.0"

_WS_RE = re.compile(r"\s+")
_PUNCT_RE = re.compile(r"[^\w\s]+")


@dataclass(frozen=True)
class CoActionEpisode:
    """Temporal co-action episode detected within a sliding window."""

    group_key: str
    window_seconds: float
    start_utc: str
    end_utc: str
    distinct_actors: int
    event_count: int
    event_ids: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def compute_goh_barabasi_burstiness(timestamps: Sequence[datetime]) -> float | None:
    """Compute Goh-Barabási burstiness ``B = (sigma - mu) / (sigma + mu)``.

    Requires ``>= 3`` valid timestamps (``>= 2`` inter-event intervals).
    Returns ``None`` when insufficient events or zero mean interval.
    """
    if len(timestamps) < 3:
        return None
    ordered = sorted(timestamps)
    intervals = [
        (ordered[i] - ordered[i - 1]).total_seconds()
        for i in range(1, len(ordered))
    ]
    mu = sum(intervals) / len(intervals)
    if mu <= 0.0:
        return None
    var = sum((x - mu) ** 2 for x in intervals) / len(intervals)
    sigma = math.sqrt(var)
    denom = sigma + mu
    if denom == 0.0:
        return None
    return round((sigma - mu) / denom, 6)


def detect_co_action_episodes(
    events: Sequence[tuple[str, str, str, datetime | None]],
    *,
    window_seconds: float = 60.0,
    min_distinct_actors: int = 3,
) -> list[CoActionEpisode]:
    """Detect events where ``>= min_distinct_actors`` share ``group_key`` within ``window_seconds``.

    Each input tuple is ``(event_id, actor_id, group_key, timestamp_utc)``.
    Missing timestamps (``None``) are ignored cleanly. Boundary is inclusive
    (``delta <= window_seconds``). Descriptive burst indicator only — never
    interpreted as malicious coordination.
    """
    if window_seconds < 0:
        raise ValueError("window_seconds must be non-negative.")
    if min_distinct_actors < 2:
        raise ValueError("min_distinct_actors must be >= 2.")

    grouped: dict[str, list[tuple[str, str, datetime]]] = defaultdict(list)
    for eid, actor, gkey, ts in events:
        if ts is None or not actor or not gkey:
            continue
        grouped[gkey].append((eid, actor, ts))

    episodes: list[CoActionEpisode] = []
    for gkey, items in sorted(grouped.items()):
        items.sort(key=lambda x: (x[2], x[0]))
        left = 0
        # Sliding window to capture maximal distinct-actor episodes deterministically.
        active_indices: list[tuple[int, int]] = []
        for right in range(len(items)):
            while (items[right][2] - items[left][2]).total_seconds() > window_seconds:
                left += 1
            actors_in_win = {items[k][1] for k in range(left, right + 1)}
            if len(actors_in_win) >= min_distinct_actors:
                if active_indices and left <= active_indices[-1][1]:
                    prev_l, prev_r = active_indices[-1]
                    if (items[right][2] - items[prev_l][2]).total_seconds() <= window_seconds:
                        active_indices[-1] = (prev_l, right)
                    else:
                        active_indices.append((left, right))
                else:
                    active_indices.append((left, right))

        for s_idx, e_idx in active_indices:
            slice_items = items[s_idx : e_idx + 1]
            episodes.append(
                CoActionEpisode(
                    group_key=gkey,
                    window_seconds=window_seconds,
                    start_utc=slice_items[0][2].isoformat(),
                    end_utc=slice_items[-1][2].isoformat(),
                    distinct_actors=len({x[1] for x in slice_items}),
                    event_count=len(slice_items),
                    event_ids=tuple(x[0] for x in slice_items),
                )
            )
    return episodes


def normalize_text(text: str) -> str:
    """Lowercase, strip punctuation, and collapse whitespace for duplication checks."""
    cleaned = _PUNCT_RE.sub(" ", text.lower())
    return _WS_RE.sub(" ", cleaned).strip()


def compute_duplication_summary(texts: Sequence[str]) -> dict[str, Any]:
    """Separate exact duplicates, normalized duplicates, and repeated template counts."""
    total = len(texts)
    if total == 0:
        return {
            "total_texts": 0,
            "unique_exact": 0,
            "unique_normalized": 0,
            "exact_duplication_ratio": None,
            "normalized_duplication_ratio": None,
            "repeated_templates_ge3": 0,
        }
    exact_hashes = [hashlib.blake2b(t.encode("utf-8", errors="replace"), digest_size=8).digest() for t in texts]
    norm_counts = Counter(normalize_text(t) for t in texts if t.strip())
    unique_exact = len(set(exact_hashes))
    unique_norm = len(norm_counts)
    return {
        "total_texts": total,
        "unique_exact": unique_exact,
        "unique_normalized": unique_norm,
        "exact_duplication_ratio": round(1.0 - (unique_exact / total), 6),
        "normalized_duplication_ratio": round(1.0 - (unique_norm / total), 6),
        "repeated_templates_ge3": sum(1 for c in norm_counts.values() if c >= 3),
    }


def find_near_duplicate_pairs(
    items: Sequence[tuple[str, str]],
    *,
    min_jaccard: float = 0.8,
) -> list[tuple[str, str, float]]:
    """Return ``(id_a, id_b, token_jaccard)`` candidates without merging records."""
    if not (0.0 < min_jaccard <= 1.0):
        raise ValueError("min_jaccard must be in (0, 1].")
    token_sets = [(rid, set(normalize_text(txt).split())) for rid, txt in items if txt.strip()]
    pairs: list[tuple[str, str, float]] = []
    for i in range(len(token_sets)):
        id_a, set_a = token_sets[i]
        if not set_a:
            continue
        for j in range(i + 1, len(token_sets)):
            id_b, set_b = token_sets[j]
            if not set_b:
                continue
            union = len(set_a | set_b)
            if union == 0:
                continue
            score = len(set_a & set_b) / union
            if score >= min_jaccard:
                pairs.append((id_a, id_b, round(score, 6)))
    return pairs


def compute_tristate_spam_bounds(flags: Sequence[bool | None]) -> dict[str, Any]:
    """Summarize tri-state spam flags and compute Manski worst-case bounds.

    Never converts ``None`` (unknown/absent) into ``False``.
    """
    n = len(flags)
    if n == 0:
        return {
            "total": 0,
            "spam_true": 0,
            "spam_false": 0,
            "spam_unknown": 0,
            "missingness_rate": None,
            "observed_rate_known_only": None,
            "manski_lower_bound": None,
            "manski_upper_bound": None,
        }
    t_cnt = sum(1 for f in flags if f is True)
    f_cnt = sum(1 for f in flags if f is False)
    u_cnt = n - t_cnt - f_cnt
    known = t_cnt + f_cnt
    return {
        "total": n,
        "spam_true": t_cnt,
        "spam_false": f_cnt,
        "spam_unknown": u_cnt,
        "missingness_rate": round(u_cnt / n, 6),
        "observed_rate_known_only": round(t_cnt / known, 6) if known > 0 else None,
        "manski_lower_bound": round(t_cnt / n, 6),
        "manski_upper_bound": round((t_cnt + u_cnt) / n, 6),
    }


def compute_gini_coefficient(values: Sequence[float]) -> float | None:
    """Compute exact population Gini coefficient over non-negative values."""
    if not values:
        return None
    if any(v < 0 for v in values):
        raise ValueError("Gini coefficient requires non-negative values.")
    total = sum(values)
    if total == 0.0:
        return 0.0
    n = len(values)
    ordered = sorted(values)
    weighted = sum((i + 1) * v for i, v in enumerate(ordered))
    return round((2.0 * weighted) / (n * total) - (n + 1.0) / n, 6)


def compute_top_k_share(values: Sequence[float], *, fraction: float = 0.01) -> float | None:
    """Compute share of total mass held by top ``fraction`` of contributors."""
    if not values:
        return None
    if not (0.0 < fraction <= 1.0):
        raise ValueError("fraction must be in (0, 1].")
    total = sum(values)
    if total == 0.0:
        return 0.0
    k = max(1, math.ceil(len(values) * fraction))
    top_sum = sum(sorted(values, reverse=True)[:k])
    return round(top_sum / total, 6)
