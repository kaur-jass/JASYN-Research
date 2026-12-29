"""Non-outcome-bearing synthetic network invariants and degree-preserving null helpers."""

from __future__ import annotations

import random
from collections import Counter
from collections.abc import Sequence

Edge = tuple[str, str]


def verify_directed_edge_invariants(edges: Sequence[Edge]) -> dict[str, object]:
    """Verify basic conservation invariants on directed edge lists."""
    out_deg: Counter[str] = Counter()
    in_deg: Counter[str] = Counter()
    self_loops = 0
    for src, dst in edges:
        if src == dst:
            self_loops += 1
        out_deg[src] += 1
        in_deg[dst] += 1
    sum_out = sum(out_deg.values())
    sum_in = sum(in_deg.values())
    return {
        "edge_count": len(edges),
        "self_loops": self_loops,
        "non_self_edges": len(edges) - self_loops,
        "sum_out_eq_sum_in": sum_out == sum_in,
        "degree_conservation_ok": sum_out == len(edges) and sum_in == len(edges),
    }


def degree_preserving_rewire_directed(
    edges: Sequence[Edge],
    *,
    swaps: int,
    seed: int = 42,
    forbid_self_loops: bool = True,
) -> list[Edge]:
    """Perform Maslov-Sneppen style double-edge swaps preserving in/out degrees."""
    rng = random.Random(seed)
    edge_list = list(edges)
    edge_set = set(edge_list)
    n = len(edge_list)
    if n < 2 or swaps <= 0:
        return edge_list

    attempted = 0
    max_attempts = swaps * 10
    accepted = 0
    while accepted < swaps and attempted < max_attempts:
        attempted += 1
        i = rng.randrange(n)
        j = rng.randrange(n)
        if i == j:
            continue
        u, v = edge_list[i]
        x, y = edge_list[j]
        if forbid_self_loops and (u == y or x == v):
            continue
        new_e1 = (u, y)
        new_e2 = (x, v)
        if new_e1 == new_e2 or new_e1 in edge_set or new_e2 in edge_set:
            continue
        edge_set.remove((u, v))
        edge_set.remove((x, y))
        edge_set.add(new_e1)
        edge_set.add(new_e2)
        edge_list[i] = new_e1
        edge_list[j] = new_e2
        accepted += 1
    return edge_list


def degree_sequences_equal(original: Sequence[Edge], rewired: Sequence[Edge]) -> bool:
    """Confirm exact preservation of both in-degree and out-degree sequences."""
    return (
        Counter(u for u, _ in original) == Counter(u for u, _ in rewired)
        and Counter(v for _, v in original) == Counter(v for _, v in rewired)
    )
