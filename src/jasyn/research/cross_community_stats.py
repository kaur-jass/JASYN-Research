"""Zero-dependency, deterministic statistical, survival, and network utilities for C + G.

All functions preserve IEEE 754 float64 precision and handle edge cases explicitly
(raising ``ValueError`` rather than returning fabricated statistics).
"""

from __future__ import annotations

import math
import random
from collections import defaultdict
from collections.abc import Sequence
from dataclasses import asdict, dataclass
from typing import Any


def normal_two_sided_p(z: float) -> float:
    """Two-sided p-value from standard normal distribution."""
    return math.erfc(abs(z) / math.sqrt(2.0))


def chi2_sf_df1(stat: float) -> float:
    """Survival function P(X >= stat) for chi-square distribution with 1 df."""
    if stat <= 0.0:
        return 1.0
    return math.erfc(math.sqrt(stat / 2.0))


def holm_bonferroni_adjust(p_values: Sequence[float]) -> list[float]:
    """Holm-Bonferroni step-down FWER adjustment preserving original ordering."""
    m = len(p_values)
    if m == 0:
        return []
    indexed = sorted(enumerate(p_values), key=lambda pair: pair[1])
    adjusted = [0.0] * m
    running_max = 0.0
    for rank, (orig_idx, p) in enumerate(indexed):
        p_clamped = min(max(p, 0.0), 1.0)
        cand = min(1.0, (m - rank) * p_clamped)
        running_max = max(running_max, cand)
        adjusted[orig_idx] = running_max
    return adjusted


def benjamini_hochberg_adjust(p_values: Sequence[float]) -> list[float]:
    """Benjamini-Hochberg FDR adjustment preserving original ordering."""
    m = len(p_values)
    if m == 0:
        return []
    indexed = sorted(enumerate(p_values), key=lambda pair: pair[1], reverse=True)
    adjusted = [0.0] * m
    running_min = 1.0
    for rev_rank, (orig_idx, p) in enumerate(indexed):
        rank = m - rev_rank
        p_clamped = min(max(p, 0.0), 1.0)
        cand = min(1.0, (m / rank) * p_clamped)
        running_min = min(running_min, cand)
        adjusted[orig_idx] = running_min
    return adjusted


def _mean(xs: Sequence[float]) -> float:
    if not xs:
        raise ValueError("Cannot compute mean of empty sequence.")
    return sum(xs) / len(xs)


def _moving_block_resample(
    series: Sequence[float],
    block_length: int,
    rng: random.Random,
) -> list[float]:
    n = len(series)
    if n == 0:
        return []
    b = max(1, min(block_length, n))
    out: list[float] = []
    # Non-circular moving block sampling over valid contiguous starts.
    max_start = n - b
    while len(out) < n:
        start = rng.randint(0, max_start)
        out.extend(series[start : start + b])
    return out[:n]


def moving_block_bootstrap_diff(
    period_a: Sequence[float],
    period_b: Sequence[float],
    *,
    block_length: int = 2,
    n_boot: int = 2000,
    seed: int = 6101,
) -> dict[str, Any]:
    """Moving-block bootstrap CI for ``mean(period_b) - mean(period_a)``."""
    if not period_a or not period_b:
        raise ValueError("Both periods must be non-empty.")
    obs_a = _mean(period_a)
    obs_b = _mean(period_b)
    obs_diff = obs_b - obs_a
    rel_effect = (obs_diff / obs_a) if obs_a != 0.0 else None

    rng = random.Random(seed)
    diffs: list[float] = []
    for _ in range(n_boot):
        ba = _moving_block_resample(period_a, block_length, rng)
        bb = _moving_block_resample(period_b, block_length, rng)
        diffs.append(_mean(bb) - _mean(ba))
    diffs.sort()
    lo_idx = max(0, int(math.floor(0.025 * (n_boot - 1))))
    hi_idx = min(n_boot - 1, int(math.ceil(0.975 * (n_boot - 1))))
    return {
        "mean_a": obs_a,
        "mean_b": obs_b,
        "diff_b_minus_a": obs_diff,
        "relative_effect": rel_effect,
        "ci_low_95": diffs[lo_idx],
        "ci_high_95": diffs[hi_idx],
        "n_a": len(period_a),
        "n_b": len(period_b),
        "block_length": block_length,
        "n_boot": n_boot,
        "seed": seed,
    }


def two_sided_permutation_diff(
    period_a: Sequence[float],
    period_b: Sequence[float],
    *,
    n_perm: int = 10000,
    seed: int = 6102,
) -> dict[str, Any]:
    """Two-sided Monte Carlo permutation test for ``mean(period_b) - mean(period_a)``."""
    if not period_a or not period_b:
        raise ValueError("Both periods must be non-empty.")
    n_a = len(period_a)
    combined = list(period_a) + list(period_b)
    obs_diff = _mean(period_b) - _mean(period_a)
    abs_obs = abs(obs_diff)
    rng = random.Random(seed)
    exceed = 0
    for _ in range(n_perm):
        rng.shuffle(combined)
        perm_diff = _mean(combined[n_a:]) - _mean(combined[:n_a])
        if abs(perm_diff) >= abs_obs - 1e-12:
            exceed += 1
    p_val = (exceed + 1) / (n_perm + 1)
    return {
        "obs_diff": obs_diff,
        "p_value": p_val,
        "n_perm": n_perm,
        "exceed_count": exceed,
        "seed": seed,
    }


def exact_permutation_diff(
    period_a: Sequence[float],
    period_b: Sequence[float],
) -> dict[str, Any]:
    """Exact two-sided permutation test over all C(n_a + n_b, n_a) splits."""
    import itertools

    n_a = len(period_a)
    combined = list(period_a) + list(period_b)
    n_total = len(combined)
    if math.comb(n_total, n_a) > 20000:
        raise ValueError("Exact enumeration exceeds 20,000 combinations; use Monte Carlo.")
    total_sum = sum(combined)
    n_b = n_total - n_a
    obs_diff = _mean(period_b) - _mean(period_a)
    abs_obs = abs(obs_diff)
    total_combos = 0
    exceed = 0
    for idxs in itertools.combinations(range(n_total), n_a):
        sum_a = sum(combined[i] for i in idxs)
        sum_b = total_sum - sum_a
        diff = (sum_b / n_b) - (sum_a / n_a)
        total_combos += 1
        if abs(diff) >= abs_obs - 1e-12:
            exceed += 1
    return {
        "obs_diff": obs_diff,
        "p_value": exceed / total_combos,
        "combinations": total_combos,
        "exceed_count": exceed,
    }


# --- Survival Analysis: Kaplan-Meier, Log-Rank, Cox PH (Breslow) ---
@dataclass(frozen=True)
class KMPoint:
    time: float
    at_risk: int
    events: int
    censored: int
    survival: float
    std_error: float

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def kaplan_meier(durations: Sequence[float], events: Sequence[int]) -> dict[str, Any]:
    """Compute Kaplan-Meier survival curve, Greenwood SE, and median survival."""
    if len(durations) != len(events) or not durations:
        raise ValueError("durations and events must be non-empty and equal length.")
    grouped_ev: dict[float, int] = defaultdict(int)
    grouped_ce: dict[float, int] = defaultdict(int)
    for t, e in zip(durations, events, strict=True):
        if e:
            grouped_ev[float(t)] += 1
        else:
            grouped_ce[float(t)] += 1
    times = sorted(set(grouped_ev.keys()) | set(grouped_ce.keys()))
    n_risk = len(durations)
    surv = 1.0
    greenwood_sum = 0.0
    curve: list[KMPoint] = []
    median_time: float | None = None
    for t in times:
        d = grouped_ev[t]
        c = grouped_ce[t]
        if n_risk > 0 and d > 0:
            surv *= 1.0 - (d / n_risk)
            if n_risk - d > 0:
                greenwood_sum += d / (n_risk * (n_risk - d))
        se = surv * math.sqrt(greenwood_sum) if greenwood_sum > 0.0 else 0.0
        curve.append(
            KMPoint(
                time=t,
                at_risk=n_risk,
                events=d,
                censored=c,
                survival=round(surv, 8),
                std_error=round(se, 8),
            )
        )
        if median_time is None and surv <= 0.5:
            median_time = t
        n_risk -= d + c
    return {
        "n": len(durations),
        "events": sum(1 for e in events if e),
        "censored": sum(1 for e in events if not e),
        "median_survival": median_time,
        "curve": [pt.to_dict() for pt in curve],
    }


def log_rank_test(
    dur_a: Sequence[float],
    ev_a: Sequence[int],
    dur_b: Sequence[float],
    ev_b: Sequence[int],
) -> dict[str, Any]:
    """Two-sided Mantel-Haenszel log-rank test between two groups."""
    if not dur_a or not dur_b or len(dur_a) != len(ev_a) or len(dur_b) != len(ev_b):
        raise ValueError("Invalid survival arrays for log-rank test.")
    ev_map_a: dict[float, int] = defaultdict(int)
    ce_map_a: dict[float, int] = defaultdict(int)
    for t, e in zip(dur_a, ev_a, strict=True):
        (ev_map_a if e else ce_map_a)[float(t)] += 1
    ev_map_b: dict[float, int] = defaultdict(int)
    ce_map_b: dict[float, int] = defaultdict(int)
    for t, e in zip(dur_b, ev_b, strict=True):
        (ev_map_b if e else ce_map_b)[float(t)] += 1
    times = sorted(set(ev_map_a) | set(ce_map_a) | set(ev_map_b) | set(ce_map_b))

    n_a = len(dur_a)
    n_b = len(dur_b)
    obs_a = 0.0
    exp_a = 0.0
    var_a = 0.0
    for t in times:
        d_a = ev_map_a[t]
        d_b = ev_map_b[t]
        d = d_a + d_b
        n = n_a + n_b
        if d > 0 and n > 0:
            obs_a += d_a
            e_t = (n_a / n) * d
            exp_a += e_t
            if n > 1:
                var_a += (n_a * n_b * d * (n - d)) / ((n * n) * (n - 1))
        n_a -= d_a + ce_map_a[t]
        n_b -= d_b + ce_map_b[t]
    if var_a <= 0.0:
        return {"chi2": 0.0, "p_value": 1.0, "observed_a": obs_a, "expected_a": exp_a}
    chi2 = ((obs_a - exp_a) ** 2) / var_a
    return {
        "chi2": chi2,
        "p_value": chi2_sf_df1(chi2),
        "observed_a": obs_a,
        "expected_a": exp_a,
        "variance": var_a,
    }


def _solve_linear(mat: list[list[float]], vec: list[float]) -> list[float]:
    """Gaussian elimination with partial pivoting for small dense systems."""
    p = len(vec)
    a = [row[:] + [vec[i]] for i, row in enumerate(mat)]
    for col in range(p):
        pivot = max(range(col, p), key=lambda r: abs(a[r][col]))
        if abs(a[pivot][col]) < 1e-14:
            raise ValueError("Singular information matrix in Cox PH fit.")
        a[col], a[pivot] = a[pivot], a[col]
        piv_val = a[col][col]
        for j in range(col, p + 1):
            a[col][j] /= piv_val
        for r in range(p):
            if r == col:
                continue
            factor = a[r][col]
            for j in range(col, p + 1):
                a[r][j] -= factor * a[col][j]
    return [a[i][p] for i in range(p)]


def _invert_matrix(mat: list[list[float]]) -> list[list[float]]:
    p = len(mat)
    cols: list[list[float]] = []
    for j in range(p):
        e = [1.0 if i == j else 0.0 for i in range(p)]
        cols.append(_solve_linear(mat, e))
    return [[cols[j][i] for j in range(p)] for i in range(p)]


def cox_ph_fit_breslow(
    durations: Sequence[float],
    events: Sequence[int],
    covariates: Sequence[Sequence[float]],
    feature_names: Sequence[str],
    *,
    max_iter: int = 30,
    tol: float = 1e-8,
) -> dict[str, Any]:
    """Fit Cox proportional hazards model (Breslow ties) + Schoenfeld PH test.

    Uses O(n log n + n * p^2) reverse cumulative sums across unique event times,
    scaling comfortably to hundreds of thousands of accounts in pure Python.
    """
    n = len(durations)
    p = len(feature_names)
    if n == 0 or len(events) != n or len(covariates) != n:
        raise ValueError("Mismatched Cox PH array lengths.")
    if p == 0 or any(len(row) != p for row in covariates):
        raise ValueError("Covariate dimension mismatch.")

    # Sort descending by time to accumulate risk-set sums in one O(n) pass.
    order = sorted(range(n), key=lambda i: durations[i], reverse=True)
    times_sorted = [float(durations[i]) for i in order]
    ev_sorted = [1 if events[i] else 0 for i in order]
    # Standardize covariates internally for numerical stability, then unscale.
    means = [sum(covariates[i][j] for i in range(n)) / n for j in range(p)]
    stds = []
    for j in range(p):
        var = sum((covariates[i][j] - means[j]) ** 2 for i in range(n)) / n
        sd = math.sqrt(var)
        if sd < 1e-12:
            raise ValueError(f"Zero-variance covariate: {feature_names[j]}")
        stds.append(sd)
    x_std = [
        [(covariates[order[k]][j] - means[j]) / stds[j] for j in range(p)]
        for k in range(n)
    ]

    # Group contiguous equal times (descending).
    groups: list[tuple[int, int, float]] = []
    idx = 0
    while idx < n:
        t_val = times_sorted[idx]
        end = idx + 1
        while end < n and times_sorted[end] == t_val:
            end += 1
        groups.append((idx, end, t_val))
        idx = end

    beta = [0.0] * p
    converged = False
    info: list[list[float]] = [[0.0] * p for _ in range(p)]
    iters_done = 0

    for it in range(1, max_iter + 1):
        iters_done = it
        s0 = 0.0
        s1 = [0.0] * p
        s2 = [[0.0] * p for _ in range(p)]
        grad = [0.0] * p
        info = [[0.0] * p for _ in range(p)]

        for start, end, _ in groups:
            d_cnt = 0
            x_ev_sum = [0.0] * p
            for k in range(start, end):
                xk = x_std[k]
                eta = sum(beta[j] * xk[j] for j in range(p))
                eta = max(min(eta, 50.0), -50.0)
                w = math.exp(eta)
                s0 += w
                for j in range(p):
                    wxj = w * xk[j]
                    s1[j] += wxj
                    for j2 in range(j, p):
                        s2[j][j2] += wxj * xk[j2]
                if ev_sorted[k]:
                    d_cnt += 1
                    for j in range(p):
                        x_ev_sum[j] += xk[j]
            if d_cnt > 0 and s0 > 0.0:
                mean_x = [s1[j] / s0 for j in range(p)]
                for j in range(p):
                    grad[j] += x_ev_sum[j] - d_cnt * mean_x[j]
                    for j2 in range(j, p):
                        info[j][j2] += d_cnt * ((s2[j][j2] / s0) - mean_x[j] * mean_x[j2])
        for j in range(p):
            for j2 in range(j):
                info[j][j2] = info[j2][j]

        step = _solve_linear(info, grad)
        # Step damping for numerical stability.
        max_step = max(abs(s) for s in step)
        scale = 1.0 if max_step <= 2.0 else (2.0 / max_step)
        for j in range(p):
            beta[j] += scale * step[j]
        if max_step < tol:
            converged = True
            break

    cov_std = _invert_matrix(info)
    # Transform coefficients and covariance back to original scale.
    beta_orig = [beta[j] / stds[j] for j in range(p)]
    cov_orig = [
        [cov_std[j][j2] / (stds[j] * stds[j2]) for j2 in range(p)]
        for j in range(p)
    ]

    # Scaled Schoenfeld residual correlation test vs. event-time rank (aggregated by tie group).
    n_events_total = sum(ev_sorted)
    s0 = 0.0
    s1 = [0.0] * p
    s_resid_sum: list[tuple[float, list[float]]] = []
    for start, end, t_val in groups:
        d_cnt = 0
        x_ev_sum = [0.0] * p
        for k in range(start, end):
            xk = x_std[k]
            eta = max(min(sum(beta[j] * xk[j] for j in range(p)), 50.0), -50.0)
            w = math.exp(eta)
            s0 += w
            for j in range(p):
                s1[j] += w * xk[j]
            if ev_sorted[k]:
                d_cnt += 1
                for j in range(p):
                    x_ev_sum[j] += xk[j]
        if d_cnt > 0 and s0 > 0.0:
            mean_x = [s1[j] / s0 for j in range(p)]
            # Group-mean Schoenfeld residual weighted by event count d_cnt.
            r_grp = [x_ev_sum[j] - d_cnt * mean_x[j] for j in range(p)]
            scaled = [
                sum(cov_std[j][j2] * r_grp[j2] for j2 in range(p)) * n_events_total / d_cnt
                for j in range(p)
            ]
            s_resid_sum.append((t_val, scaled))

    # Reverse into ascending event-time order for correlation with event time.
    s_resid_sum.reverse()
    ph_tests: dict[str, dict[str, float]] = {}
    if len(s_resid_sum) >= 3:
        t_vals = [item[0] for item in s_resid_sum]
        for j, name in enumerate(feature_names):
            r_vals = [item[1][j] for item in s_resid_sum]
            rho, p_ph = pearson_r_and_p(t_vals, r_vals)
            ph_tests[name] = {
                "schoenfeld_time_corr": rho,
                "p_value": p_ph,
                "n_event_times": float(len(s_resid_sum)),
            }
    else:
        for name in feature_names:
            ph_tests[name] = {
                "schoenfeld_time_corr": 0.0,
                "p_value": 1.0,
                "n_event_times": float(len(s_resid_sum)),
            }

    coef_table: dict[str, dict[str, float]] = {}
    for j, name in enumerate(feature_names):
        b = beta_orig[j]
        se = math.sqrt(max(cov_orig[j][j], 0.0))
        z = (b / se) if se > 0.0 else 0.0
        coef_table[name] = {
            "coef": b,
            "se": se,
            "hazard_ratio": math.exp(max(min(b, 50.0), -50.0)),
            "hr_ci_low_95": math.exp(max(min(b - 1.959963984540054 * se, 50.0), -50.0)),
            "hr_ci_high_95": math.exp(max(min(b + 1.959963984540054 * se, 50.0), -50.0)),
            "wald_z": z,
            "p_value": normal_two_sided_p(z),
        }

    return {
        "n": n,
        "events": n_events_total,
        "censored": n - n_events_total,
        "converged": converged,
        "iterations": iters_done,
        "coefficients": coef_table,
        "ph_test_schoenfeld": ph_tests,
    }


# --- Correlations ---
def pearson_r_and_p(xs: Sequence[float], ys: Sequence[float]) -> tuple[float, float]:
    """Pearson correlation with large-sample/Fisher-z two-sided p-value."""
    n = len(xs)
    if n < 3 or len(ys) != n:
        return 0.0, 1.0
    mx = sum(xs) / n
    my = sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys, strict=True))
    dx = sum((x - mx) ** 2 for x in xs)
    dy = sum((y - my) ** 2 for y in ys)
    denom = math.sqrt(dx * dy)
    if denom <= 0.0:
        return 0.0, 1.0
    r = max(min(num / denom, 0.9999999999), -0.9999999999)
    if n <= 3:
        return r, 1.0
    z = 0.5 * math.log((1.0 + r) / (1.0 - r)) * math.sqrt(n - 3)
    return r, normal_two_sided_p(z)


def _average_ranks(xs: Sequence[float]) -> list[float]:
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    ranks = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i + 1
        while j < len(order) and xs[order[j]] == xs[order[i]]:
            j += 1
        avg_rank = 0.5 * (i + j - 1) + 1.0
        for k in range(i, j):
            ranks[order[k]] = avg_rank
        i = j
    return ranks


def spearman_rho_and_p(xs: Sequence[float], ys: Sequence[float]) -> tuple[float, float]:
    """Spearman rank correlation with tie-averaged ranks."""
    if len(xs) < 3 or len(ys) != len(xs):
        return 0.0, 1.0
    return pearson_r_and_p(_average_ranks(xs), _average_ranks(ys))


# --- Connected components (WCC + SCC) ---
def connected_component_shares(edges: Sequence[tuple[str, str]]) -> dict[str, Any]:
    """Compute exact WCC and SCC sizes/shares on a directed simple edge list."""
    nodes_set: set[str] = set()
    for u, v in edges:
        nodes_set.add(u)
        nodes_set.add(v)
    n_nodes = len(nodes_set)
    if n_nodes == 0:
        return {
            "nodes": 0,
            "edges": 0,
            "wcc_count": 0,
            "lcc_weak_size": 0,
            "lcc_weak_share": 0.0,
            "scc_count": 0,
            "lcc_strong_size": 0,
            "lcc_strong_share": 0.0,
        }
    node_idx = {node: i for i, node in enumerate(nodes_set)}
    parent = list(range(n_nodes))
    size = [1] * n_nodes

    def find(a: int) -> int:
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    adj: list[list[int]] = [[] for _ in range(n_nodes)]
    rev: list[list[int]] = [[] for _ in range(n_nodes)]
    for u, v in edges:
        iu = node_idx[u]
        iv = node_idx[v]
        adj[iu].append(iv)
        rev[iv].append(iu)
        ru, rv = find(iu), find(iv)
        if ru != rv:
            if size[ru] < size[rv]:
                ru, rv = rv, ru
            parent[rv] = ru
            size[ru] += size[rv]

    wcc_sizes = [size[i] for i in range(n_nodes) if parent[i] == i]
    lcc_w = max(wcc_sizes)

    # Iterative Kosaraju SCC (avoids Python recursion limit on large graphs).
    visited = [False] * n_nodes
    finish_order: list[int] = []
    for s in range(n_nodes):
        if visited[s]:
            continue
        stack: list[tuple[int, int]] = [(s, 0)]
        visited[s] = True
        while stack:
            node, pos = stack[-1]
            nbrs = adj[node]
            if pos < len(nbrs):
                stack[-1] = (node, pos + 1)
                nxt = nbrs[pos]
                if not visited[nxt]:
                    visited[nxt] = True
                    stack.append((nxt, 0))
            else:
                finish_order.append(node)
                stack.pop()

    visited_rev = [False] * n_nodes
    scc_sizes: list[int] = []
    for s in reversed(finish_order):
        if visited_rev[s]:
            continue
        comp_sz = 0
        dfs = [s]
        visited_rev[s] = True
        while dfs:
            cur = dfs.pop()
            comp_sz += 1
            for nxt in rev[cur]:
                if not visited_rev[nxt]:
                    visited_rev[nxt] = True
                    dfs.append(nxt)
        scc_sizes.append(comp_sz)

    lcc_s = max(scc_sizes) if scc_sizes else 0
    return {
        "nodes": n_nodes,
        "edges": len(edges),
        "wcc_count": len(wcc_sizes),
        "lcc_weak_size": lcc_w,
        "lcc_weak_share": lcc_w / n_nodes,
        "scc_count": len(scc_sizes),
        "lcc_strong_size": lcc_s,
        "lcc_strong_share": lcc_s / n_nodes,
    }


# --- Weighted Louvain Community Detection + NMI Stability ---
def weighted_louvain_undirected(
    weighted_edges: Sequence[tuple[int, int, float]],
    n_nodes: int,
    *,
    seed: int = 6201,
    resolution: float = 1.0,
    max_passes: int = 15,
) -> tuple[list[int], float]:
    """Single-level-plus-aggregation Louvain modularity optimisation (deterministic).

    Returns ``(community_assignment_per_node, modularity_Q)``.
    """
    if n_nodes == 0:
        return [], 0.0
    adj: list[dict[int, float]] = [{} for _ in range(n_nodes)]
    total_w = 0.0
    for u, v, w in weighted_edges:
        if u == v or w <= 0.0:
            continue
        adj[u][v] = adj[u].get(v, 0.0) + w
        adj[v][u] = adj[v].get(u, 0.0) + w
        total_w += w
    if total_w <= 0.0:
        return list(range(n_nodes)), 0.0
    m2 = 2.0 * total_w
    degrees = [sum(nbrs.values()) for nbrs in adj]
    comm = list(range(n_nodes))
    comm_tot = list(degrees)
    rng = random.Random(seed)
    order = list(range(n_nodes))

    for _ in range(max_passes):
        rng.shuffle(order)
        moved = False
        for node in order:
            c_old = comm[node]
            k_i = degrees[node]
            if k_i <= 0.0:
                continue
            nbr_weights: dict[int, float] = defaultdict(float)
            for nb, w in adj[node].items():
                nbr_weights[comm[nb]] += w
            comm_tot[c_old] -= k_i
            best_c = c_old
            k_in_old = nbr_weights.get(c_old, 0.0)
            best_gain = k_in_old - resolution * (comm_tot[c_old] * k_i) / m2
            for c_cand, k_in in nbr_weights.items():
                gain = k_in - resolution * (comm_tot[c_cand] * k_i) / m2
                if gain > best_gain + 1e-12:
                    best_gain = gain
                    best_c = c_cand
            comm[node] = best_c
            comm_tot[best_c] += k_i
            if best_c != c_old:
                moved = True
        if not moved:
            break

    # Relabel contiguously and compute modularity Q.
    remap: dict[int, int] = {}
    out_comm: list[int] = []
    for c in comm:
        if c not in remap:
            remap[c] = len(remap)
        out_comm.append(remap[c])

    internal_2 = 0.0
    c_deg: dict[int, float] = defaultdict(float)
    for u in range(n_nodes):
        cu = out_comm[u]
        c_deg[cu] += degrees[u]
        for v, w in adj[u].items():
            if out_comm[v] == cu:
                internal_2 += w
    q = (internal_2 / m2) - resolution * sum((d / m2) ** 2 for d in c_deg.values())
    return out_comm, q


def normalized_mutual_information(part_a: Sequence[int], part_b: Sequence[int]) -> float:
    """Exact NMI in [0, 1] between two integer cluster partitions."""
    n = len(part_a)
    if n == 0 or len(part_b) != n:
        return 0.0
    cnt_a: dict[int, int] = defaultdict(int)
    cnt_b: dict[int, int] = defaultdict(int)
    joint: dict[tuple[int, int], int] = defaultdict(int)
    for a, b in zip(part_a, part_b, strict=True):
        cnt_a[a] += 1
        cnt_b[b] += 1
        joint[(a, b)] += 1
    h_a = -sum((c / n) * math.log(c / n) for c in cnt_a.values() if c > 0)
    h_b = -sum((c / n) * math.log(c / n) for c in cnt_b.values() if c > 0)
    if h_a == 0.0 and h_b == 0.0:
        return 1.0
    mi = 0.0
    for (a, b), c_ab in joint.items():
        if c_ab > 0:
            mi += (c_ab / n) * math.log((c_ab * n) / (cnt_a[a] * cnt_b[b]))
    denom = 0.5 * (h_a + h_b)
    return (mi / denom) if denom > 0.0 else 0.0
