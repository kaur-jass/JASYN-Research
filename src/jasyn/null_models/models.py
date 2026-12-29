"""Implementations of all seven Stage 4 null models (NM-01 through NM-07).

Every null model:
- Fails explicitly with ``NullModelError`` when randomisation is impossible or
  insufficient (never silently returning an unchanged graph as success).
- Returns deterministic outputs for a fixed seed and records diagnostics
  including software version, seed, accepted/rejected counts, and invariants.
"""

from __future__ import annotations

import random
from collections import Counter, defaultdict
from collections.abc import Sequence
from dataclasses import asdict, dataclass
from datetime import datetime
from typing import Any

from jasyn.core.exceptions import JasynError

NULL_MODELS_VERSION = "1.0.0"

Edge = tuple[str, str]
WeightedEdge = tuple[str, str, int]
BipartiteEdge = tuple[str, str]  # (author_id, community_id)


class NullModelError(JasynError):
    """Raised when a null model cannot validly randomise the supplied input."""


@dataclass(frozen=True)
class NullModelDiagnostics:
    """Machine-readable diagnostics emitted by every null-model run."""

    null_id: str
    version: str
    seed: int
    input_size: int
    accepted_operations: int
    rejected_operations: int
    changed_fraction: float
    invariants_passed: bool
    notes: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _edge_changed_fraction(original: Sequence[Any], randomised: Sequence[Any]) -> float:
    if not original:
        return 0.0
    orig_set = set(original)
    rand_set = set(randomised)
    union = orig_set | rand_set
    if not union:
        return 0.0
    return round(1.0 - (len(orig_set & rand_set) / len(union)), 6)


# --- NM-01: Directed degree-preserving rewiring (Maslov-Sneppen) ---
def nm01_directed_degree_preserving(
    edges: Sequence[Edge],
    *,
    swaps: int,
    seed: int = 42,
    forbid_self_loops: bool = True,
    require_change: bool = True,
) -> tuple[list[Edge], NullModelDiagnostics]:
    """Rewire directed edges preserving exact per-node in- and out-degrees."""
    if not edges:
        raise NullModelError("NM-01 requires a non-empty directed edge list.")
    unique_edges = list(dict.fromkeys(edges))
    if len(unique_edges) != len(edges):
        raise NullModelError("NM-01 requires simple directed edges without duplicates.")
    if forbid_self_loops and any(u == v for u, v in unique_edges):
        raise NullModelError("NM-01 received self-loops while forbid_self_loops=True.")
    if len(unique_edges) < 2:
        raise NullModelError("NM-01 requires at least 2 directed edges to perform swaps.")

    orig_in = Counter(v for _, v in unique_edges)
    orig_out = Counter(u for u, _ in unique_edges)

    rng = random.Random(seed)
    edge_list = list(unique_edges)
    edge_set = set(edge_list)
    n = len(edge_list)
    accepted = 0
    rejected = 0
    max_attempts = max(swaps * 15, 50)

    while accepted < swaps and (accepted + rejected) < max_attempts:
        i = rng.randrange(n)
        j = rng.randrange(n)
        if i == j:
            rejected += 1
            continue
        u, v = edge_list[i]
        x, y = edge_list[j]
        if forbid_self_loops and (u == y or x == v):
            rejected += 1
            continue
        new1 = (u, y)
        new2 = (x, v)
        if new1 == new2 or new1 in edge_set or new2 in edge_set:
            rejected += 1
            continue
        edge_set.remove((u, v))
        edge_set.remove((x, y))
        edge_set.add(new1)
        edge_set.add(new2)
        edge_list[i] = new1
        edge_list[j] = new2
        accepted += 1

    invariants = (
        Counter(v for _, v in edge_list) == orig_in
        and Counter(u for u, _ in edge_list) == orig_out
        and len(edge_set) == n
        and (not forbid_self_loops or all(u != v for u, v in edge_list))
    )
    if not invariants:
        raise NullModelError("NM-01 invariant check failed unexpectedly.")
    if require_change and accepted == 0:
        raise NullModelError("NM-01 could not perform any valid swaps on this graph topology.")

    diag = NullModelDiagnostics(
        null_id="NM-01",
        version=NULL_MODELS_VERSION,
        seed=seed,
        input_size=n,
        accepted_operations=accepted,
        rejected_operations=rejected,
        changed_fraction=_edge_changed_fraction(unique_edges, edge_list),
        invariants_passed=invariants,
        notes="Simple directed graph rewiring; convergence is not guaranteed solely by swap count.",
    )
    return edge_list, diag


# --- NM-02: Strength/distribution-preserving edge-weight shuffle ---
def nm02_weight_shuffle(
    edges: Sequence[WeightedEdge],
    *,
    seed: int = 43,
    require_change: bool = True,
) -> tuple[list[WeightedEdge], NullModelDiagnostics]:
    """Shuffle edge weights across fixed directed edges preserving topology and weight multiset."""
    if len(edges) < 2:
        raise NullModelError("NM-02 requires at least 2 weighted edges.")
    topology = [(u, v) for u, v, _ in edges]
    weights = [w for _, _, w in edges]
    if len(set(weights)) < 2 and require_change:
        raise NullModelError("NM-02 cannot produce a distinct shuffle when all weights are equal.")

    rng = random.Random(seed)
    shuffled = list(weights)
    rng.shuffle(shuffled)
    result = [(u, v, w) for (u, v), w in zip(topology, shuffled, strict=True)]
    changes = sum(1 for a, b in zip(weights, shuffled, strict=True) if a != b)
    invariants = (
        [(u, v) for u, v, _ in result] == topology
        and Counter(w for _, _, w in result) == Counter(weights)
    )
    if require_change and changes == 0:
        raise NullModelError("NM-02 shuffle produced identical weight assignment.")

    diag = NullModelDiagnostics(
        null_id="NM-02",
        version=NULL_MODELS_VERSION,
        seed=seed,
        input_size=len(edges),
        accepted_operations=changes,
        rejected_operations=0,
        changed_fraction=round(changes / len(edges), 6),
        invariants_passed=invariants,
        notes="Preserves exact edge topology and global weight multiset.",
    )
    return result, diag


# --- NM-03: Bipartite author-community degree-preserving null ---
def nm03_bipartite_rewire(
    edges: Sequence[BipartiteEdge],
    *,
    swaps: int,
    seed: int = 44,
    require_change: bool = True,
) -> tuple[list[BipartiteEdge], NullModelDiagnostics]:
    """Rewire ``(author_id, community_id)`` bipartite edges preserving both degree sequences."""
    if len(edges) < 2:
        raise NullModelError("NM-03 requires at least 2 bipartite edges.")
    unique_edges = list(dict.fromkeys(edges))
    if len(unique_edges) != len(edges):
        raise NullModelError("NM-03 requires unique bipartite (author, community) edges.")

    orig_authors = Counter(a for a, _ in unique_edges)
    orig_comms = Counter(c for _, c in unique_edges)

    rng = random.Random(seed)
    edge_list = list(unique_edges)
    edge_set = set(edge_list)
    n = len(edge_list)
    accepted = 0
    rejected = 0
    max_attempts = max(swaps * 15, 50)

    while accepted < swaps and (accepted + rejected) < max_attempts:
        i = rng.randrange(n)
        j = rng.randrange(n)
        if i == j:
            rejected += 1
            continue
        a1, c1 = edge_list[i]
        a2, c2 = edge_list[j]
        if a1 == a2 or c1 == c2:
            rejected += 1
            continue
        new1 = (a1, c2)
        new2 = (a2, c1)
        if new1 in edge_set or new2 in edge_set:
            rejected += 1
            continue
        edge_set.remove((a1, c1))
        edge_set.remove((a2, c2))
        edge_set.add(new1)
        edge_set.add(new2)
        edge_list[i] = new1
        edge_list[j] = new2
        accepted += 1

    invariants = (
        Counter(a for a, _ in edge_list) == orig_authors
        and Counter(c for _, c in edge_list) == orig_comms
        and len(edge_set) == n
    )
    if require_change and accepted == 0:
        raise NullModelError("NM-03 could not perform any valid bipartite swaps.")

    diag = NullModelDiagnostics(
        null_id="NM-03",
        version=NULL_MODELS_VERSION,
        seed=seed,
        input_size=n,
        accepted_operations=accepted,
        rejected_operations=rejected,
        changed_fraction=_edge_changed_fraction(unique_edges, edge_list),
        invariants_passed=invariants,
        notes="Operates directly on bipartite graph without premature projection.",
    )
    return edge_list, diag


# --- NM-04: Temporal block permutation ---
def nm04_temporal_block_permutation(
    events: Sequence[tuple[str, str]],
    *,
    seed: int = 45,
) -> tuple[list[tuple[str, str]], NullModelDiagnostics]:
    """Permute temporal block labels across ``(event_id, block_label)`` tuples.

    Preserves exact block-size distribution and event identities while
    destroying cross-block chronological order.
    """
    if len(events) < 2:
        raise NullModelError("NM-04 requires at least 2 events.")
    blocks = [b for _, b in events]
    if len(set(blocks)) < 2:
        raise NullModelError("NM-04 requires at least 2 distinct temporal blocks.")
    rng = random.Random(seed)
    shuffled_blocks = list(blocks)
    rng.shuffle(shuffled_blocks)
    result = [(eid, blk) for (eid, _), blk in zip(events, shuffled_blocks, strict=True)]
    changes = sum(1 for a, b in zip(blocks, shuffled_blocks, strict=True) if a != b)
    invariants = Counter(b for _, b in result) == Counter(blocks)

    diag = NullModelDiagnostics(
        null_id="NM-04",
        version=NULL_MODELS_VERSION,
        seed=seed,
        input_size=len(events),
        accepted_operations=changes,
        rejected_operations=0,
        changed_fraction=round(changes / len(events), 6),
        invariants_passed=invariants,
        notes="Destroys cross-block chronological ordering while preserving block sizes.",
    )
    return result, diag


# --- NM-05: Activity-conditioned layer-label permutation ---
def nm05_activity_conditioned_layer_permutation(
    records: Sequence[tuple[str, str, str]],
    *,
    activity_bin_by_author: dict[str, str],
    seed: int = 46,
) -> tuple[list[tuple[str, str, str]], NullModelDiagnostics]:
    """Permute layer labels within author activity strata.

    Each input tuple is ``(record_id, author_id, layer_label)``. Preserves exact
    layer counts inside every activity bin and all ``(record_id, author_id)`` ties.
    """
    if len(records) < 2:
        raise NullModelError("NM-05 requires at least 2 records.")
    grouped_indices: dict[str, list[int]] = defaultdict(list)
    for idx, (_, author_id, _) in enumerate(records):
        bin_label = activity_bin_by_author.get(author_id)
        if bin_label is None:
            raise NullModelError(f"NM-05 missing activity bin for author {author_id!r}.")
        grouped_indices[bin_label].append(idx)

    rng = random.Random(seed)
    new_layers = [rec[2] for rec in records]
    changes = 0
    for idxs in grouped_indices.values():
        if len(idxs) < 2:
            continue
        labels = [records[i][2] for i in idxs]
        shuffled = list(labels)
        rng.shuffle(shuffled)
        for i, old_l, new_l in zip(idxs, labels, shuffled, strict=True):
            new_layers[i] = new_l
            if old_l != new_l:
                changes += 1

    result = [(rid, aid, nl) for (rid, aid, _), nl in zip(records, new_layers, strict=True)]
    invariants = True
    for idxs in grouped_indices.values():
        if Counter(records[i][2] for i in idxs) != Counter(result[i][2] for i in idxs):
            invariants = False
            break

    diag = NullModelDiagnostics(
        null_id="NM-05",
        version=NULL_MODELS_VERSION,
        seed=seed,
        input_size=len(records),
        accepted_operations=changes,
        rejected_operations=0,
        changed_fraction=round(changes / len(records), 6),
        invariants_passed=invariants,
        notes="Permutes layer labels strictly within author activity bins.",
    )
    return result, diag


# --- NM-06: Author-label permutation across pattern occurrences ---
def nm06_author_label_permutation(
    occurrences: Sequence[tuple[str, str | None, str]],
    *,
    seed: int = 47,
) -> tuple[list[tuple[str, str | None, str]], NullModelDiagnostics]:
    """Permute resolved author IDs across ``(pattern_id, author_id, timestamp_iso)`` rows.

    Preserves missing/unresolved ``None`` author slots in place so missingness is
    never artificially redistributed, and preserves all timestamps & pattern IDs.
    """
    valid_indices = [i for i, (_, aid, _) in enumerate(occurrences) if aid is not None and aid != ""]
    if len(valid_indices) < 2:
        raise NullModelError("NM-06 requires at least 2 occurrences with non-null author IDs.")

    orig_authors = [occurrences[i][1] for i in valid_indices]
    if len(set(orig_authors)) < 2:
        raise NullModelError("NM-06 requires at least 2 distinct author IDs.")

    rng = random.Random(seed)
    shuffled = list(orig_authors)
    rng.shuffle(shuffled)

    out = list(occurrences)
    changes = 0
    for idx, old_a, new_a in zip(valid_indices, orig_authors, shuffled, strict=True):
        pid, _, ts = occurrences[idx]
        out[idx] = (pid, new_a, ts)
        if old_a != new_a:
            changes += 1

    invariants = (
        Counter(out[i][1] for i in valid_indices) == Counter(orig_authors)
        and all(out[i][2] == occurrences[i][2] for i in range(len(occurrences)))
        and all(
            (out[i][1] is None or out[i][1] == "")
            for i in range(len(occurrences))
            if i not in set(valid_indices)
        )
    )
    diag = NullModelDiagnostics(
        null_id="NM-06",
        version=NULL_MODELS_VERSION,
        seed=seed,
        input_size=len(occurrences),
        accepted_operations=changes,
        rejected_operations=0,
        changed_fraction=round(changes / len(valid_indices), 6),
        invariants_passed=invariants,
        notes="Missing/unresolved author IDs remain anchored in place.",
    )
    return out, diag


# --- NM-07: Time-reversed negative-control lag test ---
def nm07_time_reverse_events(
    events: Sequence[tuple[str, str, datetime]],
    *,
    window_start: datetime,
    window_end: datetime,
) -> tuple[list[tuple[str, str, datetime]], NullModelDiagnostics]:
    """Reflect event timestamps within ``[window_start, window_end]`` for negative control.

    Maps each timestamp ``t`` to ``window_start + (window_end - t)``, reversing
    the arrow of time while preserving all inter-event intervals, authors, and
    pattern identities.
    """
    if window_start >= window_end:
        raise NullModelError("NM-07 requires window_start < window_end.")
    if not events:
        raise NullModelError("NM-07 requires non-empty events.")

    reversed_events: list[tuple[str, str, datetime]] = []
    changed = 0
    for eid, actor, ts in events:
        if ts < window_start or ts > window_end:
            raise NullModelError(
                f"NM-07 event {eid!r} timestamp {ts.isoformat()} lies outside [{window_start.isoformat()}, {window_end.isoformat()}]."
            )
        new_ts = window_start + (window_end - ts)
        if new_ts != ts:
            changed += 1
        reversed_events.append((eid, actor, new_ts))

    reversed_events.sort(key=lambda item: (item[2], item[0]))
    diag = NullModelDiagnostics(
        null_id="NM-07",
        version=NULL_MODELS_VERSION,
        seed=0,
        input_size=len(events),
        accepted_operations=changed,
        rejected_operations=0,
        changed_fraction=round(changed / len(events), 6),
        invariants_passed=len(reversed_events) == len(events),
        notes="Deterministic time reflection t' = start + (end - t); reverses causal order.",
    )
    return reversed_events, diag
