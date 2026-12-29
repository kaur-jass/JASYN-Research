"""Stage 6 C + G empirical execution pipeline (read-only over immutable data/).

Implements the locked preregistration v1.0.0:
``research/preregistration/locked/CROSS_COMMUNITY_RELATIONSHIPS_AND_PERSISTENCE_v1.0.md``
SHA-256: ``2c04570311064e5822b7aebd66d6390b188137f6c43430114253048c4cbe7a16``

Strictly excludes restricted resources and capped ``repeated_directed_edges_ge2.csv``.
Writes outputs exclusively under ``outputs/stage_6/``.
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import random
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from jasyn.core.paths import ProjectPaths
from jasyn.core.provenance import InputDatasetRef, ProvenanceRegistry
from jasyn.research.cross_community_stats import (
    benjamini_hochberg_adjust,
    connected_component_shares,
    cox_ph_fit_breslow,
    exact_permutation_diff,
    holm_bonferroni_adjust,
    kaplan_meier,
    log_rank_test,
    moving_block_bootstrap_diff,
    normal_two_sided_p,
    normalized_mutual_information,
    spearman_rho_and_p,
    two_sided_permutation_diff,
    weighted_louvain_undirected,
)
from jasyn.robustness.robustness_metrics import (
    compute_gini_coefficient,
    compute_top_k_share,
)
from jasyn.storage.sqlite import open_sqlite_readonly

LOCKED_PREREG_REL = (
    "research/preregistration/locked/"
    "CROSS_COMMUNITY_RELATIONSHIPS_AND_PERSISTENCE_v1.0.md"
)
EXPECTED_PREREG_SHA256 = (
    "2c04570311064e5822b7aebd66d6390b188137f6c43430114253048c4cbe7a16"
)

PRIMARY_START_PREFIX = "2026-02-01T00:00:00"
PRIMARY_END_PREFIX = "2026-10-28T11:59:59"
PRIMARY_MONTHS = [f"2026-{m:02d}" for m in range(2, 11)]
PERIOD_1_MONTHS = {"2026-02", "2026-03"}
PERIOD_2_MONTHS = {f"2026-{m:02d}" for m in range(4, 11)}
# Complete ISO weeks wholly inside 2026-02-01..2026-10-28 (W05 and W44 are partial).
PERIOD_1_WEEKS = [f"2026-W{w:02d}" for w in range(6, 14)]
PERIOD_2_WEEKS = [f"2026-W{w:02d}" for w in range(14, 44)]


def _ts_key(ts: str | None) -> str | None:
    if not ts or len(ts) < 19:
        return None
    # Normalize space separator and strip trailing offset/fractional suffix to YYYY-MM-DDTHH:MM:SS.
    s = ts.strip().replace(" ", "T")
    return s[:19]


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def _write_csv(path: Path, headers: list[str], rows: list[list[Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(headers)
        w.writerows(rows)


def _fast_directed_rewire(
    u_arr: list[int],
    v_arr: list[int],
    shift: int,
    *,
    swaps: int,
    seed: int,
) -> tuple[list[int], list[int], int, int, float]:
    """Fast integer-packed directed degree-preserving rewiring (NM-01)."""
    n = len(u_arr)
    if n < 2:
        return list(u_arr), list(v_arr), 0, 0, 0.0
    ul = list(u_arr)
    vl = list(v_arr)
    orig_set = {(ul[i] << shift) | vl[i] for i in range(n)}
    edge_set = set(orig_set)
    rng = random.Random(seed)
    accepted = 0
    rejected = 0
    max_attempts = max(swaps * 4, 200)
    while accepted < swaps and (accepted + rejected) < max_attempts:
        i = rng.randrange(n)
        j = rng.randrange(n)
        if i == j:
            rejected += 1
            continue
        u = ul[i]
        v = vl[i]
        x = ul[j]
        y = vl[j]
        if u == y or x == v:
            rejected += 1
            continue
        k1 = (u << shift) | y
        k2 = (x << shift) | v
        if k1 == k2 or k1 in edge_set or k2 in edge_set:
            rejected += 1
            continue
        edge_set.remove((u << shift) | v)
        edge_set.remove((x << shift) | y)
        edge_set.add(k1)
        edge_set.add(k2)
        vl[i] = y
        vl[j] = v
        accepted += 1
    overlap = len(orig_set & edge_set)
    changed_frac = 1.0 - (overlap / (2 * n - overlap)) if n > 0 else 0.0
    return ul, vl, accepted, rejected, round(changed_frac, 6)


def _fast_bipartite_rewire_step(
    a_arr: list[int],
    c_arr: list[int],
    edge_set: set[int],
    shift: int,
    *,
    swaps: int,
    rng: random.Random,
) -> tuple[int, int]:
    """In-place integer-packed bipartite degree-preserving swaps (NM-03)."""
    n = len(a_arr)
    accepted = 0
    rejected = 0
    max_attempts = max(swaps * 3, 200)
    while accepted < swaps and (accepted + rejected) < max_attempts:
        i = rng.randrange(n)
        j = rng.randrange(n)
        if i == j:
            rejected += 1
            continue
        a1 = a_arr[i]
        c1 = c_arr[i]
        a2 = a_arr[j]
        c2 = c_arr[j]
        if a1 == a2 or c1 == c2:
            rejected += 1
            continue
        k1 = (a1 << shift) | c2
        k2 = (a2 << shift) | c1
        if k1 in edge_set or k2 in edge_set:
            rejected += 1
            continue
        edge_set.remove((a1 << shift) | c1)
        edge_set.remove((a2 << shift) | c2)
        edge_set.add(k1)
        edge_set.add(k2)
        c_arr[i] = c2
        c_arr[j] = c1
        accepted += 1
    return accepted, rejected


def _percentile(sorted_vals: list[float], q: float) -> float:
    if not sorted_vals:
        return 0.0
    idx = q * (len(sorted_vals) - 1)
    lo = int(math.floor(idx))
    hi = min(len(sorted_vals) - 1, lo + 1)
    frac = idx - lo
    return sorted_vals[lo] * (1.0 - frac) + sorted_vals[hi] * frac


def _load_reference_metadata(
    paths: ProjectPaths,
) -> tuple[dict[str, dict[str, str]], set[str]]:
    """Load submolts_cleaned.csv and agents_cleaned.csv profile IDs."""
    submolts_path = paths.data_dir / "processed" / "cleaned" / "submolts_cleaned.csv"
    agents_path = paths.data_dir / "processed" / "cleaned" / "agents_cleaned.csv"
    submolts: dict[str, dict[str, str]] = {}
    with submolts_path.open("r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            sid = (row.get("submolt_id") or "").strip()
            if sid:
                submolts[sid] = row
    profile_ids: set[str] = set()
    with agents_path.open("r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            aid = (row.get("agent_id") or "").strip()
            if aid:
                profile_ids.add(aid)
    return submolts, profile_ids


def run_stage6_cross_community(
    project_root: Path | str,
    *,
    nm03_iterations: int = 100,
    nm01_iterations: int = 50,
    nm02_iterations: int = 100,
    nm04_iterations: int = 100,
    id_shuffle_iterations: int = 100,
    louvain_seeds: int = 5,
    log_fn: Any = print,
) -> dict[str, Any]:
    """Execute the full frozen Stage 6 C + G empirical analysis pipeline."""
    t0 = time.perf_counter()
    paths = ProjectPaths.from_root(project_root)

    # 0. Verify preregistration freeze integrity before touching data.
    prereg_path = paths.root / LOCKED_PREREG_REL
    prereg_sha = _sha256_file(prereg_path)
    if prereg_sha != EXPECTED_PREREG_SHA256:
        raise RuntimeError(
            f"Locked preregistration SHA-256 mismatch: {prereg_sha} != {EXPECTED_PREREG_SHA256}"
        )

    out_base = paths.outputs_dir / "stage_6"
    for sub in (
        "cross_community",
        "temporal_persistence",
        "null_models",
        "robustness",
        "diagnostics",
        "provenance",
    ):
        (out_base / sub).mkdir(parents=True, exist_ok=True)
    paths.assert_writable(out_base)

    log_fn(f"[Stage 6] Preregistration verified SHA-256={prereg_sha[:12]}...")

    # 1. Load reference metadata.
    submolts_meta, profile_ids = _load_reference_metadata(paths)
    log_fn(
        f"[Stage 6] Loaded metadata: {len(submolts_meta):,} submolts, "
        f"{len(profile_ids):,} cleaned agent profiles ({time.perf_counter() - t0:.1f}s)"
    )

    # 2. Layer 1: Author-community membership from jasyn_catalog.sqlite (read-only).
    catalog_db = paths.data_dir / "processed" / "indexes" / "jasyn_catalog.sqlite"
    author_submolt_counts: dict[str, Counter[str]] = defaultdict(Counter)
    author_submolt_first_ts: dict[tuple[str, str], str] = {}
    author_post_months: dict[str, set[str]] = defaultdict(set)
    author_post_totals: Counter[str] = Counter()

    posts_total_rows = 0
    posts_in_window = 0
    posts_missing_author = 0
    posts_missing_submolt = 0
    posts_missing_ts = 0
    posts_outside_window = 0
    posts_eligible = 0
    posts_min_ts: str | None = None
    posts_max_ts: str | None = None

    with open_sqlite_readonly(catalog_db, project_root=paths.root) as conn:
        sql = "SELECT author_id, submolt_id, created_at, month FROM posts"
        for aid, sid, ts_raw, month in conn.execute(sql):
            posts_total_rows += 1
            tk = _ts_key(ts_raw)
            if tk is None:
                posts_missing_ts += 1
                continue
            if tk < PRIMARY_START_PREFIX or tk > PRIMARY_END_PREFIX:
                posts_outside_window += 1
                continue
            posts_in_window += 1
            if posts_min_ts is None or tk < posts_min_ts:
                posts_min_ts = tk
            if posts_max_ts is None or tk > posts_max_ts:
                posts_max_ts = tk
            if not aid:
                posts_missing_author += 1
                continue
            if not sid:
                posts_missing_submolt += 1
                continue
            aid_s = str(aid)
            sid_s = str(sid)
            posts_eligible += 1
            author_submolt_counts[aid_s][sid_s] += 1
            author_post_totals[aid_s] += 1
            author_post_months[aid_s].add(str(month) if month else tk[:7])
            pair_key = (aid_s, sid_s)
            prev_ts = author_submolt_first_ts.get(pair_key)
            if prev_ts is None or tk < prev_ts:
                author_submolt_first_ts[pair_key] = tk

    # Deterministic primary_community assignment (modal submolt, tie-break earliest ts then UUID).
    primary_community: dict[str, str] = {}
    author_submolts: dict[str, set[str]] = {}
    bipartite_edges: list[tuple[str, str]] = []
    community_authors: dict[str, set[str]] = defaultdict(set)
    for aid, counts in author_submolt_counts.items():
        author_submolts[aid] = set(counts.keys())
        best_sid = min(
            counts.keys(),
            key=lambda s: (-counts[s], author_submolt_first_ts[(aid, s)], s),
        )
        primary_community[aid] = best_sid
        for sid in counts:
            bipartite_edges.append((aid, sid))
            community_authors[sid].add(aid)

    log_fn(
        f"[Stage 6] Layer 1 built: {posts_eligible:,} eligible posts, "
        f"{len(primary_community):,} posting authors, {len(community_authors):,} active submolts, "
        f"{len(bipartite_edges):,} bipartite edges ({time.perf_counter() - t0:.1f}s)"
    )

    # 3. Layer 2 & 4: Interactions from interactions_aggregated.sqlite (read-only).
    inter_db = paths.data_dir / "processed" / "interactions" / "interactions_aggregated.sqlite"
    monthly_non_self_weights: dict[str, dict[tuple[str, str], int]] = {
        m: defaultdict(int) for m in PRIMARY_MONTHS
    }
    monthly_all_weights: dict[str, dict[tuple[str, str], int]] = {
        m: defaultdict(int) for m in PRIMARY_MONTHS
    }
    monthly_self_events: Counter[str] = Counter()
    monthly_non_self_events: Counter[str] = Counter()
    monthly_deleted_events: Counter[str] = Counter()
    monthly_rows_total = 0
    monthly_rows_in_window_month = 0
    monthly_rows_outside_month = 0
    monthly_rows_boundary_spanning = 0
    monthly_rows_post_cutoff_only = 0
    monthly_events_post_cutoff_only = 0
    monthly_events_outside_month = 0
    monthly_min_ts: str | None = None
    monthly_max_ts: str | None = None

    primary_global_non_self: dict[tuple[str, str], int] = defaultdict(int)
    primary_global_self_events = 0
    primary_global_non_self_events = 0
    author_inter_months: dict[str, set[str]] = defaultdict(set)
    author_inter_events: Counter[str] = Counter()
    author_active_months: dict[str, set[str]] = defaultdict(set)
    for aid, ms in author_post_months.items():
        author_active_months[aid].update(ms)

    primary_month_set = set(PRIMARY_MONTHS)
    with open_sqlite_readonly(inter_db, project_root=paths.root) as conn:
        g_check = conn.execute(
            "SELECT COUNT(*), SUM(total_weight), SUM(CASE WHEN self_loop=1 THEN total_weight ELSE 0 END) "
            "FROM global_edges"
        ).fetchone()
        baseline_global_rows = int(g_check[0] or 0)
        baseline_global_events = int(g_check[1] or 0)
        baseline_global_self_events = int(g_check[2] or 0)

        sql_m = (
            "SELECT month, source_id, target_id, interaction_type, self_loop, weight, "
            "deleted_count, first_ts, last_ts FROM monthly_edges"
        )
        for month, src, dst, _itype, sl, wt, del_cnt, fts, lts in conn.execute(sql_m):
            monthly_rows_total += 1
            m_s = str(month)
            wt_i = int(wt)
            fk = _ts_key(fts)
            lk = _ts_key(lts)
            if m_s not in primary_month_set:
                monthly_rows_outside_month += 1
                monthly_events_outside_month += wt_i
                continue
            # Audit Oct 28 cutoff cleanly without dropping boundary-spanning rows silently.
            if fk is not None and fk > PRIMARY_END_PREFIX:
                monthly_rows_post_cutoff_only += 1
                monthly_events_post_cutoff_only += wt_i
                continue
            if lk is not None and lk > PRIMARY_END_PREFIX:
                monthly_rows_boundary_spanning += 1
            monthly_rows_in_window_month += 1
            if fk is not None and (monthly_min_ts is None or fk < monthly_min_ts):
                monthly_min_ts = fk
            if lk is not None and (monthly_max_ts is None or lk > monthly_max_ts):
                monthly_max_ts = lk
            monthly_deleted_events[m_s] += int(del_cnt)
            src_s = str(src)
            dst_s = str(dst)
            edge = (src_s, dst_s)
            monthly_all_weights[m_s][edge] += wt_i
            if sl:
                monthly_self_events[m_s] += wt_i
                primary_global_self_events += wt_i
            else:
                monthly_non_self_weights[m_s][edge] += wt_i
                monthly_non_self_events[m_s] += wt_i
                primary_global_non_self[edge] += wt_i
                primary_global_non_self_events += wt_i
                author_inter_months[src_s].add(m_s)
                author_inter_months[dst_s].add(m_s)
                author_active_months[src_s].add(m_s)
                author_active_months[dst_s].add(m_s)
                author_inter_events[src_s] += wt_i
                author_inter_events[dst_s] += wt_i

        # Weekly snapshots for H-CG-01 complete ISO weeks (W06..W43).
        week_set_all = set(PERIOD_1_WEEKS) | set(PERIOD_2_WEEKS)
        weekly_non_self_edges: dict[str, set[tuple[str, str]]] = {
            wk: set() for wk in week_set_all
        }
        weekly_non_self_events: Counter[str] = Counter()
        weekly_rows_total = 0
        weekly_rows_used = 0
        for wk, src, dst, _itype, sl, wt in conn.execute(
            "SELECT iso_week, source_id, target_id, interaction_type, self_loop, weight FROM weekly_edges"
        ):
            weekly_rows_total += 1
            wk_s = str(wk)
            if sl or wk_s not in week_set_all:
                continue
            weekly_rows_used += 1
            weekly_non_self_edges[wk_s].add((str(src), str(dst)))
            weekly_non_self_events[wk_s] += int(wt)

    log_fn(
        f"[Stage 6] Layer 2/4 built: {len(primary_global_non_self):,} non-self dyads, "
        f"{primary_global_non_self_events:,} non-self events, {primary_global_self_events:,} self events "
        f"({time.perf_counter() - t0:.1f}s)"
    )

    # 4. Data validation & reconciliation JSON.
    all_inter_accounts = set(author_inter_events.keys())
    all_eligible_accounts = set(primary_community.keys()) | all_inter_accounts
    unprofiled_active = sum(1 for a in all_eligible_accounts if a not in profile_ids)
    validation_summary = {
        "preregistration_sha256": prereg_sha,
        "primary_window": {
            "start_utc": "2026-02-01T00:00:00Z",
            "end_utc": "2026-10-28T11:59:59Z",
        },
        "catalog_posts": {
            "total_rows": posts_total_rows,
            "in_primary_window": posts_in_window,
            "eligible_mapped": posts_eligible,
            "missing_author_id_in_window": posts_missing_author,
            "missing_submolt_id_in_window": posts_missing_submolt,
            "missing_or_invalid_timestamp": posts_missing_ts,
            "outside_primary_window": posts_outside_window,
            "min_ts": posts_min_ts,
            "max_ts": posts_max_ts,
        },
        "interactions_baseline_stage5": {
            "global_edge_rows": baseline_global_rows,
            "global_events": baseline_global_events,
            "global_self_loop_events": baseline_global_self_events,
        },
        "interactions_primary_window": {
            "monthly_rows_total_db": monthly_rows_total,
            "monthly_rows_included": monthly_rows_in_window_month,
            "monthly_rows_outside_month": monthly_rows_outside_month,
            "monthly_events_outside_month": monthly_events_outside_month,
            "monthly_rows_post_cutoff_only": monthly_rows_post_cutoff_only,
            "monthly_events_post_cutoff_only": monthly_events_post_cutoff_only,
            "monthly_rows_boundary_spanning_oct28": monthly_rows_boundary_spanning,
            "primary_non_self_dyads": len(primary_global_non_self),
            "primary_non_self_events": primary_global_non_self_events,
            "primary_self_loop_events": primary_global_self_events,
            "primary_total_events": primary_global_non_self_events + primary_global_self_events,
            "reconciled_event_sum_check": (
                primary_global_non_self_events
                + primary_global_self_events
                + monthly_events_outside_month
                + monthly_events_post_cutoff_only
                == baseline_global_events
            ),
            "min_ts": monthly_min_ts,
            "max_ts_including_boundary_span": monthly_max_ts,
            "weekly_rows_total_db": weekly_rows_total,
            "weekly_rows_used_complete_weeks": weekly_rows_used,
        },
        "accounts_and_communities": {
            "posting_authors_mapped": len(primary_community),
            "interacting_non_self_accounts": len(all_inter_accounts),
            "union_active_accounts": len(all_eligible_accounts),
            "inter_accounts_missing_post_community_map": len(
                all_inter_accounts - set(primary_community.keys())
            ),
            "active_accounts_missing_cleaned_profile": unprofiled_active,
            "active_accounts_with_cleaned_profile": len(all_eligible_accounts) - unprofiled_active,
            "active_submolts_posted": len(community_authors),
            "bipartite_author_community_edges": len(bipartite_edges),
            "multi_submolt_authors_ge2": sum(
                1 for ss in author_submolts.values() if len(ss) >= 2
            ),
        },
    }
    _write_json(out_base / "diagnostics" / "data_validation_summary.json", validation_summary)

    # 5. Layer 3 (community-to-community interaction) & Layer 5 (shared-author overlap).
    comm_inter_events: Counter[tuple[str, str]] = Counter()
    comm_inter_dyads: Counter[tuple[str, str]] = Counter()
    mapped_edge_count = 0
    unmapped_edge_count = 0
    mapped_event_sum = 0
    cross_edge_count = 0
    cross_event_sum = 0
    cross_edge_by_min_w: dict[int, tuple[int, int]] = {}  # min_w -> (cross, total)
    single_comm_cross = 0
    single_comm_total = 0

    for (u, v), wt in primary_global_non_self.items():
        cu = primary_community.get(u)
        cv = primary_community.get(v)
        if cu is None or cv is None:
            unmapped_edge_count += 1
            continue
        mapped_edge_count += 1
        mapped_event_sum += wt
        comm_inter_events[(cu, cv)] += wt
        comm_inter_dyads[(cu, cv)] += 1
        is_cross = cu != cv
        if is_cross:
            cross_edge_count += 1
            cross_event_sum += wt
        if len(author_submolts[u]) == 1 and len(author_submolts[v]) == 1:
            single_comm_total += 1
            if is_cross:
                single_comm_cross += 1
    for mw in (1, 2, 5):
        tot = 0
        crs = 0
        for (u, v), wt in primary_global_non_self.items():
            if wt < mw:
                continue
            cu = primary_community.get(u)
            cv = primary_community.get(v)
            if cu is None or cv is None:
                continue
            tot += 1
            if cu != cv:
                crs += 1
        cross_edge_by_min_w[mw] = (crs, tot)

    # Reciprocity across Layer 2 non-self directed dyads.
    reciprocal_dyads = sum(
        1 for u, v in primary_global_non_self if (v, u) in primary_global_non_self
    )
    edge_reciprocity = (
        reciprocal_dyads / len(primary_global_non_self) if primary_global_non_self else 0.0
    )

    # Top community-to-community interaction pairs (export CSV) + Layer 5 shared-author overlap.
    top_comm_pairs = comm_inter_events.most_common(500)
    _write_csv(
        out_base / "cross_community" / "layer3_community_interactions_top500.csv",
        ["source_submolt_id", "target_submolt_id", "is_cross_community", "events", "distinct_dyads"],
        [[c1, c2, int(c1 != c2), ev, comm_inter_dyads[(c1, c2)]] for (c1, c2), ev in top_comm_pairs],
    )

    # Compute Layer 5 shared-author overlap on top 100 communities by author count (exact, fast)
    # plus global multi-submolt summary to avoid O(34k^2) explosion.
    top_comms = [
        sid for sid, _ in sorted(community_authors.items(), key=lambda kv: (-len(kv[1]), kv[0]))[:100]
    ]
    overlap_rows: list[list[Any]] = []
    for i in range(len(top_comms)):
        ci = top_comms[i]
        si = community_authors[ci]
        for j in range(i + 1, len(top_comms)):
            cj = top_comms[j]
            sj = community_authors[cj]
            inter = len(si & sj)
            if inter > 0:
                union = len(si | sj)
                inter_dir = comm_inter_events.get((ci, cj), 0) + comm_inter_events.get((cj, ci), 0)
                overlap_rows.append([ci, cj, inter, union, round(inter / union, 6), inter_dir])
    overlap_rows.sort(key=lambda r: (-r[2], r[0], r[1]))
    _write_csv(
        out_base / "cross_community" / "layer5_shared_author_overlap_top100.csv",
        [
            "submolt_a",
            "submolt_b",
            "shared_authors",
            "union_authors",
            "jaccard_overlap",
            "undirected_inter_events",
        ],
        overlap_rows[:1000],
    )

    # Degree/activity concentration metrics.
    author_out_deg: Counter[str] = Counter()
    author_in_deg: Counter[str] = Counter()
    author_tot_ev: Counter[str] = Counter()
    for (u, v), wt in primary_global_non_self.items():
        author_out_deg[u] += 1
        author_in_deg[v] += 1
        author_tot_ev[u] += wt
        author_tot_ev[v] += wt
    submolt_author_sizes = [float(len(s)) for s in community_authors.values()]
    author_ev_vals = [float(v) for v in author_tot_ev.values()]
    author_submolt_deg = [float(len(s)) for s in author_submolts.values()]

    descriptive: dict[str, Any] = {
        "layer1_bipartite": {
            "posting_authors": len(primary_community),
            "active_submolts": len(community_authors),
            "edges": len(bipartite_edges),
            "multi_submolt_authors_ge2": sum(1 for s in author_submolts.values() if len(s) >= 2),
            "multi_submolt_share": (
                sum(1 for s in author_submolts.values() if len(s) >= 2) / len(primary_community)
                if primary_community
                else 0.0
            ),
            "submolts_per_author_gini": compute_gini_coefficient(author_submolt_deg),
            "submolts_per_author_top1pct_share": compute_top_k_share(author_submolt_deg, fraction=0.01),
            "authors_per_submolt_gini": compute_gini_coefficient(submolt_author_sizes),
            "max_submolts_single_author": max((len(s) for s in author_submolts.values()), default=0),
        },
        "layer2_direct_interactions": {
            "non_self_dyads": len(primary_global_non_self),
            "non_self_events": primary_global_non_self_events,
            "self_loop_events": primary_global_self_events,
            "self_loop_event_share": (
                primary_global_self_events
                / (primary_global_non_self_events + primary_global_self_events)
            ),
            "repeated_non_self_dyads_ge2": sum(
                1 for wt in primary_global_non_self.values() if wt >= 2
            ),
            "repeated_non_self_dyads_ge5": sum(
                1 for wt in primary_global_non_self.values() if wt >= 5
            ),
            "active_non_self_accounts": len(all_inter_accounts),
            "edge_reciprocity_non_self": round(edge_reciprocity, 6),
            "reciprocal_dyads": reciprocal_dyads,
            "account_event_gini": compute_gini_coefficient(author_ev_vals),
            "account_event_top1pct_share": compute_top_k_share(author_ev_vals, fraction=0.01),
        },
        "layer3_community_projection": {
            "mapped_non_self_dyads": mapped_edge_count,
            "unmapped_non_self_dyads": unmapped_edge_count,
            "cross_community_dyads": cross_edge_count,
            "cross_community_edge_share": (
                cross_edge_count / mapped_edge_count if mapped_edge_count else 0.0
            ),
            "mapped_events": mapped_event_sum,
            "cross_community_events": cross_event_sum,
            "cross_community_event_share": (
                cross_event_sum / mapped_event_sum if mapped_event_sum else 0.0
            ),
            "single_community_only_dyads": single_comm_total,
            "single_community_only_cross_share": (
                single_comm_cross / single_comm_total if single_comm_total else 0.0
            ),
            "by_min_weight": {
                str(mw): {
                    "cross_dyads": crs,
                    "mapped_dyads": tot,
                    "cross_share": (crs / tot) if tot else 0.0,
                }
                for mw, (crs, tot) in cross_edge_by_min_w.items()
            },
            "distinct_community_pairs_with_events": len(comm_inter_events),
        },
        "layer5_shared_author_overlap_top100": {
            "submolts_compared": len(top_comms),
            "pairs_possible": len(top_comms) * (len(top_comms) - 1) // 2,
            "pairs_with_shared_authors": len(overlap_rows),
            "median_jaccard_nonzero": (
                sorted(r[4] for r in overlap_rows)[len(overlap_rows) // 2]
                if overlap_rows
                else 0.0
            ),
        },
    }
    _write_json(out_base / "cross_community" / "descriptive_network_summary.json", descriptive)
    log_fn(
        f"[Stage 6] Descriptive done: cross_share={descriptive['layer3_community_projection']['cross_community_edge_share']:.4f}, "
        f"reciprocity={edge_reciprocity:.4f} ({time.perf_counter() - t0:.1f}s)"
    )

    # 6. H-CG-01: Fragmentation vs stabilization (monthly + complete ISO weeks).
    monthly_metrics_rows: list[list[Any]] = []
    m_epaa_p1: list[float] = []
    m_epaa_p2: list[float] = []
    m_lcc_p1: list[float] = []
    m_lcc_p2: list[float] = []
    for m in PRIMARY_MONTHS:
        edges_m = list(monthly_non_self_weights[m].keys())
        comp = connected_component_shares(edges_m)
        epaa = (comp["edges"] / comp["nodes"]) if comp["nodes"] else 0.0
        lcc_w = comp["lcc_weak_share"]
        lcc_s = comp["lcc_strong_share"]
        # Also self-loop inclusive sensitivity count.
        edges_all = list(monthly_all_weights[m].keys())
        nodes_all = len({u for u, _ in edges_all} | {v for _, v in edges_all})
        epaa_incl_sl = (len(edges_all) / nodes_all) if nodes_all else 0.0
        monthly_metrics_rows.append(
            [
                m,
                comp["nodes"],
                comp["edges"],
                monthly_non_self_events[m],
                monthly_self_events[m],
                monthly_deleted_events[m],
                round(epaa, 6),
                round(epaa_incl_sl, 6),
                comp["wcc_count"],
                comp["lcc_weak_size"],
                round(lcc_w, 6),
                comp["lcc_strong_size"],
                round(lcc_s, 6),
            ]
        )
        if m in PERIOD_1_MONTHS:
            m_epaa_p1.append(epaa)
            m_lcc_p1.append(lcc_w)
        else:
            m_epaa_p2.append(epaa)
            m_lcc_p2.append(lcc_w)

    _write_csv(
        out_base / "temporal_persistence" / "monthly_network_metrics.csv",
        [
            "month",
            "active_non_self_nodes",
            "non_self_directed_edges",
            "non_self_events",
            "self_loop_events",
            "deleted_events",
            "edges_per_active_account",
            "edges_per_account_incl_self",
            "wcc_count",
            "lcc_weak_size",
            "lcc_weak_share",
            "lcc_strong_size",
            "lcc_strong_share",
        ],
        monthly_metrics_rows,
    )

    weekly_metrics_rows: list[list[Any]] = []
    w_epaa_p1: list[float] = []
    w_epaa_p2: list[float] = []
    w_lcc_p1: list[float] = []
    w_lcc_p2: list[float] = []
    p1_set = set(PERIOD_1_WEEKS)
    for wk in PERIOD_1_WEEKS + PERIOD_2_WEEKS:
        comp_w = connected_component_shares(list(weekly_non_self_edges[wk]))
        epaa_w = (comp_w["edges"] / comp_w["nodes"]) if comp_w["nodes"] else 0.0
        weekly_metrics_rows.append(
            [
                wk,
                "Feb-Mar" if wk in p1_set else "Apr-Oct",
                comp_w["nodes"],
                comp_w["edges"],
                weekly_non_self_events[wk],
                round(epaa_w, 6),
                round(comp_w["lcc_weak_share"], 6),
                round(comp_w["lcc_strong_share"], 6),
            ]
        )
        if wk in p1_set:
            w_epaa_p1.append(epaa_w)
            w_lcc_p1.append(comp_w["lcc_weak_share"])
        else:
            w_epaa_p2.append(epaa_w)
            w_lcc_p2.append(comp_w["lcc_weak_share"])

    _write_csv(
        out_base / "temporal_persistence" / "weekly_network_metrics.csv",
        [
            "iso_week",
            "period",
            "active_non_self_nodes",
            "non_self_directed_edges",
            "non_self_events",
            "edges_per_active_account",
            "lcc_weak_share",
            "lcc_strong_share",
        ],
        weekly_metrics_rows,
    )

    h1_epaa_boot = moving_block_bootstrap_diff(
        w_epaa_p1, w_epaa_p2, block_length=2, n_boot=2000, seed=6101
    )
    h1_epaa_perm = two_sided_permutation_diff(
        w_epaa_p1, w_epaa_p2, n_perm=10000, seed=6102
    )
    h1_lcc_boot = moving_block_bootstrap_diff(
        w_lcc_p1, w_lcc_p2, block_length=2, n_boot=2000, seed=6103
    )
    h1_lcc_perm = two_sided_permutation_diff(
        w_lcc_p1, w_lcc_p2, n_perm=10000, seed=6104
    )
    h1_month_epaa_exact = exact_permutation_diff(m_epaa_p1, m_epaa_p2)
    h1_month_lcc_exact = exact_permutation_diff(m_lcc_p1, m_lcc_p2)
    # Sensitivity excluding 2026-02 (Mar vs Apr-Oct) and excluding 2026-10 (Feb-Mar vs Apr-Sep).
    w_epaa_no_feb = w_epaa_p1[4:]  # W10..W13 (~Mar)
    w_lcc_no_feb = w_lcc_p1[4:]
    h1_sens_no_feb_epaa = moving_block_bootstrap_diff(
        w_epaa_no_feb, w_epaa_p2, block_length=2, n_boot=2000, seed=6105
    )
    h1_sens_no_feb_lcc = moving_block_bootstrap_diff(
        w_lcc_no_feb, w_lcc_p2, block_length=2, n_boot=2000, seed=6106
    )

    # Combined H-CG-01 raw p-value = min of its two co-primary metrics with internal Bonferroni x2 cap.
    h1_raw_p = min(1.0, 2.0 * min(h1_epaa_perm["p_value"], h1_lcc_perm["p_value"]))
    h_cg_01_result = {
        "primary_weekly_edges_per_account": {
            "bootstrap": h1_epaa_boot,
            "permutation": h1_epaa_perm,
        },
        "primary_weekly_lcc_weak_share": {
            "bootstrap": h1_lcc_boot,
            "permutation": h1_lcc_perm,
        },
        "monthly_exact_c9_2_edges_per_account": h1_month_epaa_exact,
        "monthly_exact_c9_2_lcc_weak_share": h1_month_lcc_exact,
        "monthly_period_means": {
            "feb_mar_epaa": sum(m_epaa_p1) / len(m_epaa_p1),
            "apr_oct_epaa": sum(m_epaa_p2) / len(m_epaa_p2),
            "feb_mar_lcc_weak": sum(m_lcc_p1) / len(m_lcc_p1),
            "apr_oct_lcc_weak": sum(m_lcc_p2) / len(m_lcc_p2),
        },
        "sensitivity_excl_feb_w06_w09": {
            "edges_per_account": h1_sens_no_feb_epaa,
            "lcc_weak_share": h1_sens_no_feb_lcc,
        },
        "sensitivity_excl_oct_monthly_means": {
            "apr_sep_epaa": sum(m_epaa_p2[:-1]) / len(m_epaa_p2[:-1]),
            "apr_sep_lcc_weak": sum(m_lcc_p2[:-1]) / len(m_lcc_p2[:-1]),
        },
        "raw_p_value_bonferroni2_combined": h1_raw_p,
    }
    log_fn(
        f"[Stage 6] H-CG-01 done: epaa_diff={h1_epaa_boot['diff_b_minus_a']:.4f} "
        f"(p={h1_epaa_perm['p_value']:.4g}), lcc_diff={h1_lcc_boot['diff_b_minus_a']:.4f} "
        f"(p={h1_lcc_perm['p_value']:.4g}) ({time.perf_counter() - t0:.1f}s)"
    )

    # 7. H-CG-02: NM-03 bipartite-preserving null + NM-04 + multi-seed Louvain consensus.
    auth_ids_list = sorted(primary_community.keys())
    comm_ids_list = sorted(community_authors.keys())
    auth_idx = {a: i for i, a in enumerate(auth_ids_list)}
    comm_idx = {c: i for i, c in enumerate(comm_ids_list)}
    shift_bip = max(1, len(comm_ids_list).bit_length())

    bip_a: list[int] = []
    bip_c: list[int] = []
    for a, c in bipartite_edges:
        bip_a.append(auth_idx[a])
        bip_c.append(comm_idx[c])
    orig_bip_set = {(bip_a[i] << shift_bip) | bip_c[i] for i in range(len(bip_a))}
    work_bip_set = set(orig_bip_set)

    mapped_u_idx: list[int] = []
    mapped_v_idx: list[int] = []
    for (u, v) in primary_global_non_self:
        iu = auth_idx.get(u)
        iv = auth_idx.get(v)
        if iu is not None and iv is not None:
            mapped_u_idx.append(iu)
            mapped_v_idx.append(iv)
    n_mapped = len(mapped_u_idx)

    # Fast NM-03 Markov-chain with burn-in + thinning to keep runtime honest & well-mixed.
    rng_nm03 = random.Random(44)
    burn_swaps = min(2 * len(bip_a), 400_000)
    thin_swaps = min(len(bip_a) // 4, 50_000)
    burn_acc, burn_rej = _fast_bipartite_rewire_step(
        bip_a, bip_c, work_bip_set, shift_bip, swaps=burn_swaps, rng=rng_nm03
    )
    total_acc = burn_acc
    total_rej = burn_rej
    n_auth = len(auth_ids_list)
    nm03_shares: list[float] = []
    # Pre-index author positions in bip_c for O(|bip|) fast reassignment.
    auth_bip_pos: list[list[int]] = [[] for _ in range(n_auth)]
    for pos, ai in enumerate(bip_a):
        auth_bip_pos[ai].append(pos)

    for _it in range(nm03_iterations):
        acc, rej = _fast_bipartite_rewire_step(
            bip_a, bip_c, work_bip_set, shift_bip, swaps=thin_swaps, rng=rng_nm03
        )
        total_acc += acc
        total_rej += rej
        # Assign each author a primary community randomly from its randomized community set.
        rand_comm = [
            bip_c[rng_nm03.choice(positions)] if positions else -1
            for positions in auth_bip_pos
        ]
        cross_null = 0
        for k in range(n_mapped):
            if rand_comm[mapped_u_idx[k]] != rand_comm[mapped_v_idx[k]]:
                cross_null += 1
        nm03_shares.append(cross_null / n_mapped if n_mapped else 0.0)

    overlap_bip = len(orig_bip_set & work_bip_set)
    nm03_changed_frac = 1.0 - (overlap_bip / (2 * len(bip_a) - overlap_bip))
    obs_cross_share = cross_edge_count / mapped_edge_count if mapped_edge_count else 0.0
    nm03_mean = sum(nm03_shares) / len(nm03_shares)
    nm03_var = sum((x - nm03_mean) ** 2 for x in nm03_shares) / max(1, len(nm03_shares) - 1)
    nm03_sd = math.sqrt(nm03_var)
    nm03_z = ((obs_cross_share - nm03_mean) / nm03_sd) if nm03_sd > 0.0 else 0.0
    nm03_sorted = sorted(nm03_shares)
    nm03_p_two = normal_two_sided_p(nm03_z)
    nm03_mc_p = (
        sum(1 for x in nm03_shares if abs(x - nm03_mean) >= abs(obs_cross_share - nm03_mean)) + 1
    ) / (len(nm03_shares) + 1)

    # Top-1% super-poster exclusion sensitivity for H-CG-02.
    sorted_auth_ev = sorted(author_tot_ev.items(), key=lambda kv: -kv[1])
    k_top1 = max(1, math.ceil(0.01 * len(sorted_auth_ev)))
    top1_authors = {a for a, _ in sorted_auth_ev[:k_top1]}
    no_top1_cross = 0
    no_top1_tot = 0
    for u, v in primary_global_non_self:
        if u in top1_authors or v in top1_authors:
            continue
        cu = primary_community.get(u)
        cv = primary_community.get(v)
        if cu is None or cv is None:
            continue
        no_top1_tot += 1
        if cu != cv:
            no_top1_cross += 1

    # Multi-seed Louvain consensus on top 100 active submolts (undirected weighted interaction graph).
    top100_set = set(top_comms)
    top100_idx = {sid: i for i, sid in enumerate(top_comms)}
    comm_undir_w: dict[tuple[int, int], float] = defaultdict(float)
    for (c1, c2), ev in comm_inter_events.items():
        if c1 == c2 or c1 not in top100_set or c2 not in top100_set:
            continue
        i1, i2 = top100_idx[c1], top100_idx[c2]
        if i1 > i2:
            i1, i2 = i2, i1
        comm_undir_w[(i1, i2)] += float(ev)
    louvain_edges = [(i1, i2, w) for (i1, i2), w in comm_undir_w.items()]
    louvain_parts: list[list[int]] = []
    louvain_qs: list[float] = []
    for s_off in range(louvain_seeds):
        part, q = weighted_louvain_undirected(
            louvain_edges, len(top_comms), seed=6201 + s_off, resolution=1.0
        )
        louvain_parts.append(part)
        louvain_qs.append(q)
    nmis: list[float] = []
    for i in range(len(louvain_parts)):
        for j in range(i + 1, len(louvain_parts)):
            nmis.append(normalized_mutual_information(louvain_parts[i], louvain_parts[j]))

    # NM-04 temporal block permutation on weekly cross-community edge share stability.
    rng_nm04 = random.Random(45)
    week_cross_shares: list[float] = []
    week_keys_ordered = PERIOD_1_WEEKS + PERIOD_2_WEEKS
    for wk in week_keys_ordered:
        crs_w = 0
        tot_w = 0
        for u, v in weekly_non_self_edges[wk]:
            cu = primary_community.get(u)
            cv = primary_community.get(v)
            if cu is None or cv is None:
                continue
            tot_w += 1
            if cu != cv:
                crs_w += 1
        week_cross_shares.append((crs_w / tot_w) if tot_w else 0.0)
    obs_p2_minus_p1_cross = (
        sum(week_cross_shares[len(PERIOD_1_WEEKS):]) / len(PERIOD_2_WEEKS)
        - sum(week_cross_shares[:len(PERIOD_1_WEEKS)]) / len(PERIOD_1_WEEKS)
    )
    nm04_diffs: list[float] = []
    for _ in range(nm04_iterations):
        shuf = list(week_cross_shares)
        rng_nm04.shuffle(shuf)
        d = (
            sum(shuf[len(PERIOD_1_WEEKS):]) / len(PERIOD_2_WEEKS)
            - sum(shuf[:len(PERIOD_1_WEEKS)]) / len(PERIOD_1_WEEKS)
        )
        nm04_diffs.append(d)
    nm04_p = (sum(1 for d in nm04_diffs if abs(d) >= abs(obs_p2_minus_p1_cross)) + 1) / (
        len(nm04_diffs) + 1
    )

    h_cg_02_result = {
        "observed_cross_community_edge_share": obs_cross_share,
        "observed_cross_community_event_share": (
            cross_event_sum / mapped_event_sum if mapped_event_sum else 0.0
        ),
        "mapped_dyads": mapped_edge_count,
        "cross_community_dyads": cross_edge_count,
        "nm03_null": {
            "iterations": nm03_iterations,
            "target_iterations_prereg": 1000,
            "burn_in_swaps": burn_swaps,
            "thin_swaps_per_iter": thin_swaps,
            "total_accepted_swaps": total_acc,
            "total_rejected_swaps": total_rej,
            "final_changed_fraction": round(nm03_changed_frac, 6),
            "null_mean": nm03_mean,
            "null_sd": nm03_sd,
            "null_ci95_low": _percentile(nm03_sorted, 0.025),
            "null_ci95_high": _percentile(nm03_sorted, 0.975),
            "z_score": nm03_z,
            "ratio_obs_to_null": (obs_cross_share / nm03_mean) if nm03_mean else None,
            "p_value_normal_approx": nm03_p_two,
            "p_value_mc_empirical": nm03_mc_p,
            "mc_se_at_p": math.sqrt(nm03_mc_p * (1.0 - nm03_mc_p) / nm03_iterations),
        },
        "nm04_weekly_cross_share_temporal_perm": {
            "iterations": nm04_iterations,
            "obs_diff_apr_oct_minus_feb_mar": obs_p2_minus_p1_cross,
            "null_mean": sum(nm04_diffs) / len(nm04_diffs),
            "p_value": nm04_p,
        },
        "sensitivity_excl_top1pct_accounts": {
            "excluded_accounts": len(top1_authors),
            "mapped_dyads": no_top1_tot,
            "cross_dyads": no_top1_cross,
            "cross_share": (no_top1_cross / no_top1_tot) if no_top1_tot else 0.0,
        },
        "sensitivity_single_community_only": {
            "mapped_dyads": single_comm_total,
            "cross_dyads": single_comm_cross,
            "cross_share": (single_comm_cross / single_comm_total) if single_comm_total else 0.0,
        },
        "louvain_consensus_top100_submolts": {
            "seeds": louvain_seeds,
            "modularity_q_per_seed": [round(q, 6) for q in louvain_qs],
            "modularity_q_mean": round(sum(louvain_qs) / len(louvain_qs), 6),
            "cluster_counts_per_seed": [len(set(p)) for p in louvain_parts],
            "pairwise_nmi_mean": round(sum(nmis) / len(nmis), 6) if nmis else 1.0,
            "pairwise_nmi_min": round(min(nmis), 6) if nmis else 1.0,
            "pairwise_nmi_max": round(max(nmis), 6) if nmis else 1.0,
        },
    }
    log_fn(
        f"[Stage 6] H-CG-02 done: obs={obs_cross_share:.4f}, nm03_mean={nm03_mean:.4f}, "
        f"z={nm03_z:.2f}, nm03_changed={nm03_changed_frac:.3f} ({time.perf_counter() - t0:.1f}s)"
    )

    # 8. H-CG-03: Bridge classification & survival analysis (KM + log-rank + Cox PH + Schoenfeld).
    author_has_cross_edge: set[str] = set()
    for (u, v) in primary_global_non_self:
        cu = primary_community.get(u)
        cv = primary_community.get(v)
        if cu is not None and cv is not None and cu != cv:
            author_has_cross_edge.add(u)
            author_has_cross_edge.add(v)

    bridge_records: dict[str, list[tuple[float, int, float, int, int]]] = {
        "dual_bridge": [],
        "shared_author_only": [],
        "interaction_only": [],
        "non_bridge": [],
    }
    # Each tuple: (active_months, exit_event, log1p_activity, profile_present, tenure_span)
    comment_only_cross_count = 0
    for aid, sub_set in author_submolts.items():
        n_sub = len(sub_set)
        has_x = aid in author_has_cross_edge
        if n_sub >= 2 and has_x:
            btype = "dual_bridge"
        elif n_sub >= 2:
            btype = "shared_author_only"
        elif has_x:
            btype = "interaction_only"
        else:
            btype = "non_bridge"
        act_m = author_active_months[aid]
        n_m = len(act_m)
        if n_m == 0:
            continue
        sorted_m = sorted(act_m)
        last_m = sorted_m[-1]
        exit_ev = 0 if last_m == "2026-10" else 1
        # Calendar tenure span in months (1..9).
        m_first = int(sorted_m[0].split("-")[1])
        m_last = int(last_m.split("-")[1])
        span = m_last - m_first + 1
        tot_act = author_post_totals[aid] + author_inter_events[aid]
        prof = 1 if aid in profile_ids else 0
        bridge_records[btype].append((float(n_m), exit_ev, math.log1p(tot_act), prof, span))

    # Count unmapped comment-only authors interacting across mapped authors.
    for aid in all_inter_accounts - set(primary_community.keys()):
        if aid in author_has_cross_edge:
            comment_only_cross_count += 1

    km_by_type = {
        bt: kaplan_meier([r[0] for r in rows], [r[1] for r in rows])
        for bt, rows in bridge_records.items()
        if rows
    }
    dual_rows = bridge_records["dual_bridge"]
    single_rows = bridge_records["shared_author_only"] + bridge_records["interaction_only"]
    lr_dual_vs_single = log_rank_test(
        [r[0] for r in dual_rows],
        [r[1] for r in dual_rows],
        [r[0] for r in single_rows],
        [r[1] for r in single_rows],
    )
    lr_dual_vs_int = log_rank_test(
        [r[0] for r in dual_rows],
        [r[1] for r in dual_rows],
        [r[0] for r in bridge_records["interaction_only"]],
        [r[1] for r in bridge_records["interaction_only"]],
    )
    lr_dual_vs_sa = log_rank_test(
        [r[0] for r in dual_rows],
        [r[1] for r in dual_rows],
        [r[0] for r in bridge_records["shared_author_only"]],
        [r[1] for r in bridge_records["shared_author_only"]],
    )

    cox_dur = [r[0] for r in dual_rows] + [r[0] for r in single_rows]
    cox_ev = [r[1] for r in dual_rows] + [r[1] for r in single_rows]
    cox_x = [[1.0, r[2]] for r in dual_rows] + [[0.0, r[2]] for r in single_rows]
    cox_fit = cox_ph_fit_breslow(cox_dur, cox_ev, cox_x, ["is_dual_bridge", "log1p_total_activity"])

    # Tenure-span sensitivity Cox model.
    cox_span_dur = [float(r[4]) for r in dual_rows] + [float(r[4]) for r in single_rows]
    cox_span_fit = cox_ph_fit_breslow(
        cox_span_dur, cox_ev, cox_x, ["is_dual_bridge", "log1p_total_activity"]
    )

    # H-F-02 missing-profile stratification on bridges.
    dual_prof = [r for r in dual_rows if r[3] == 1]
    dual_unprof = [r for r in dual_rows if r[3] == 0]
    single_prof = [r for r in single_rows if r[3] == 1]
    single_unprof = [r for r in single_rows if r[3] == 0]
    cox_prof_only = cox_ph_fit_breslow(
        [r[0] for r in dual_prof] + [r[0] for r in single_prof],
        [r[1] for r in dual_prof] + [r[1] for r in single_prof],
        [[1.0, r[2]] for r in dual_prof] + [[0.0, r[2]] for r in single_prof],
        ["is_dual_bridge", "log1p_total_activity"],
    )
    cox_unprof_only = cox_ph_fit_breslow(
        [r[0] for r in dual_unprof] + [r[0] for r in single_unprof],
        [r[1] for r in dual_unprof] + [r[1] for r in single_unprof],
        [[1.0, r[2]] for r in dual_unprof] + [[0.0, r[2]] for r in single_unprof],
        ["is_dual_bridge", "log1p_total_activity"],
    )

    # Export summary table of bridge counts.
    _write_csv(
        out_base / "temporal_persistence" / "bridge_type_summary.csv",
        ["bridge_type", "accounts", "events_exited", "censored_oct2026", "median_active_months", "mean_active_months", "profile_present_share"],
        [
            [
                bt,
                len(rows),
                sum(r[1] for r in rows),
                sum(1 - r[1] for r in rows),
                km_by_type[bt]["median_survival"] if bt in km_by_type else "",
                round(sum(r[0] for r in rows) / len(rows), 4) if rows else 0.0,
                round(sum(r[3] for r in rows) / len(rows), 4) if rows else 0.0,
            ]
            for bt, rows in bridge_records.items()
        ],
    )

    h_cg_03_result = {
        "bridge_counts": {bt: len(rows) for bt, rows in bridge_records.items()},
        "comment_only_unmapped_excluded_from_typology": len(
            all_inter_accounts - set(primary_community.keys())
        ),
        "kaplan_meier": km_by_type,
        "log_rank_dual_vs_pooled_single": lr_dual_vs_single,
        "log_rank_dual_vs_interaction_only": lr_dual_vs_int,
        "log_rank_dual_vs_shared_author_only": lr_dual_vs_sa,
        "cox_ph_active_months": cox_fit,
        "cox_ph_tenure_span_sensitivity": cox_span_fit,
        "hf02_cox_profiled_only": cox_prof_only,
        "hf02_cox_unprofiled_only": cox_unprof_only,
    }
    log_fn(
        f"[Stage 6] H-CG-03 done: dual={len(dual_rows):,}, single={len(single_rows):,}, "
        f"HR={cox_fit['coefficients']['is_dual_bridge']['hazard_ratio']:.4f}, "
        f"lr_p={lr_dual_vs_single['p_value']:.4g} ({time.perf_counter() - t0:.1f}s)"
    )

    # 9. H-CG-04: Consecutive-month dyadic retention vs NM-01, NM-02, and author-ID shuffle.
    transitions = [(PRIMARY_MONTHS[i], PRIMARY_MONTHS[i + 1]) for i in range(len(PRIMARY_MONTHS) - 1)]
    obs_trans_rows: list[list[Any]] = []
    obs_ret_num_w1 = 0
    obs_ret_den_w1 = 0
    obs_ret_num_w2 = 0
    obs_ret_den_w2 = 0
    obs_ret_num_w5 = 0
    obs_ret_den_w5 = 0
    monthly_edge_sets_w1 = {m: set(monthly_non_self_weights[m].keys()) for m in PRIMARY_MONTHS}
    for m1, m2 in transitions:
        s1 = monthly_edge_sets_w1[m1]
        s2 = monthly_edge_sets_w1[m2]
        keep = len(s1 & s2)
        obs_ret_num_w1 += keep
        obs_ret_den_w1 += len(s1)
        s1_w2 = {e for e, w in monthly_non_self_weights[m1].items() if w >= 2}
        s2_w2 = {e for e, w in monthly_non_self_weights[m2].items() if w >= 2}
        k2 = len(s1_w2 & s2_w2)
        obs_ret_num_w2 += k2
        obs_ret_den_w2 += len(s1_w2)
        s1_w5 = {e for e, w in monthly_non_self_weights[m1].items() if w >= 5}
        s2_w5 = {e for e, w in monthly_non_self_weights[m2].items() if w >= 5}
        k5 = len(s1_w5 & s2_w5)
        obs_ret_num_w5 += k5
        obs_ret_den_w5 += len(s1_w5)
        obs_trans_rows.append(
            [
                m1,
                m2,
                len(s1),
                keep,
                round(keep / len(s1), 6) if s1 else 0.0,
                len(s1_w2),
                round(k2 / len(s1_w2), 6) if s1_w2 else 0.0,
                len(s1_w5),
                round(k5 / len(s1_w5), 6) if s1_w5 else 0.0,
            ]
        )

    obs_pooled_r1 = obs_ret_num_w1 / obs_ret_den_w1 if obs_ret_den_w1 else 0.0
    obs_pooled_r2 = obs_ret_num_w2 / obs_ret_den_w2 if obs_ret_den_w2 else 0.0
    obs_pooled_r5 = obs_ret_num_w5 / obs_ret_den_w5 if obs_ret_den_w5 else 0.0

    # Prepare integer-indexed monthly edge lists for fast NM-01.
    inter_nodes = sorted(all_inter_accounts)
    inode_idx = {a: i for i, a in enumerate(inter_nodes)}
    shift_m = max(1, len(inter_nodes).bit_length())
    m_u_arr: dict[str, list[int]] = {}
    m_v_arr: dict[str, list[int]] = {}
    m_packed_set: dict[str, set[int]] = {}
    for m in PRIMARY_MONTHS:
        ua: list[int] = []
        va: list[int] = []
        ps: set[int] = set()
        for u, v in monthly_edge_sets_w1[m]:
            iu = inode_idx[u]
            iv = inode_idx[v]
            ua.append(iu)
            va.append(iv)
            ps.add((iu << shift_m) | iv)
        m_u_arr[m] = ua
        m_v_arr[m] = va
        m_packed_set[m] = ps

    nm01_diag_per_month: dict[str, dict[str, Any]] = {}
    nm01_pooled_null: list[float] = []
    # Rewire each month independently using nm01_iterations seeds; measure retention vs observed next month.
    # Preserves exact monthly in/out degree distributions while breaking partnership identity!
    month_rewired_sets_sample_diag: dict[str, list[float]] = {m: [] for m in PRIMARY_MONTHS[:-1]}
    month_acc_sum: Counter[str] = Counter()
    month_rej_sum: Counter[str] = Counter()
    for it in range(nm01_iterations):
        kept_tot = 0
        for m1, m2 in transitions:
            n_e = len(m_u_arr[m1])
            swaps_m = min(2 * n_e, 250_000)
            ul, vl, acc, rej, cfrac = _fast_directed_rewire(
                m_u_arr[m1], m_v_arr[m1], shift_m, swaps=swaps_m, seed=42 + it * 100 + int(m1[-2:])
            )
            month_acc_sum[m1] += acc
            month_rej_sum[m1] += rej
            month_rewired_sets_sample_diag[m1].append(cfrac)
            s_next = m_packed_set[m2]
            kept_tot += sum(1 for k in range(n_e) if ((ul[k] << shift_m) | vl[k]) in s_next)
        nm01_pooled_null.append(kept_tot / obs_ret_den_w1 if obs_ret_den_w1 else 0.0)

    for m in PRIMARY_MONTHS[:-1]:
        cf_list = month_rewired_sets_sample_diag[m]
        nm01_diag_per_month[m] = {
            "edges": len(m_u_arr[m]),
            "mean_accepted_swaps": round(month_acc_sum[m] / nm01_iterations, 1),
            "mean_rejected_swaps": round(month_rej_sum[m] / nm01_iterations, 1),
            "mean_changed_fraction": round(sum(cf_list) / len(cf_list), 6),
            "min_changed_fraction": round(min(cf_list), 6),
        }

    nm01_sorted = sorted(nm01_pooled_null)
    nm01_mean = sum(nm01_pooled_null) / len(nm01_pooled_null)
    nm01_p95 = _percentile(nm01_sorted, 0.95)
    nm01_p_one_sided = (
        sum(1 for x in nm01_pooled_null if x >= obs_pooled_r1) + 1
    ) / (len(nm01_pooled_null) + 1)

    # NM-02 edge-weight shuffle per month (fixed topology, shuffled weights) for min_weight >= 2 retention.
    rng_nm02 = random.Random(43)
    nm02_null_r2: list[float] = []
    m_w_lists = {m: list(monthly_non_self_weights[m].values()) for m in PRIMARY_MONTHS}
    m_e_lists = {m: list(monthly_non_self_weights[m].keys()) for m in PRIMARY_MONTHS}
    for _ in range(nm02_iterations):
        kept_w2 = 0
        den_w2 = 0
        shuf_ge2: dict[str, set[tuple[str, str]]] = {}
        for m in PRIMARY_MONTHS:
            wl = list(m_w_lists[m])
            rng_nm02.shuffle(wl)
            shuf_ge2[m] = {e for e, w in zip(m_e_lists[m], wl, strict=True) if w >= 2}
        for m1, m2 in transitions:
            s1_s = shuf_ge2[m1]
            den_w2 += len(s1_s)
            kept_w2 += len(s1_s & shuf_ge2[m2])
        nm02_null_r2.append(kept_w2 / den_w2 if den_w2 else 0.0)
    nm02_sorted = sorted(nm02_null_r2)
    nm02_mean = sum(nm02_null_r2) / len(nm02_null_r2)

    # Author-ID permutation negative control breaking identity continuity across consecutive months.
    rng_idc = random.Random(6401)
    id_null_r1: list[float] = []
    # Restrict permutation strictly to active accounts present in each month pair union.
    for _ in range(id_shuffle_iterations):
        kept_id = 0
        for m1, m2 in transitions:
            # Map node IDs of m1 randomly onto active node IDs of m1 -> breaks identity link to m2.
            m1_nodes = sorted({u for u, _ in monthly_edge_sets_w1[m1]} | {v for _, v in monthly_edge_sets_w1[m1]})
            perm_nodes = list(m1_nodes)
            rng_idc.shuffle(perm_nodes)
            remap = {old: new for old, new in zip(m1_nodes, perm_nodes, strict=True)}
            s2 = monthly_edge_sets_w1[m2]
            kept_id += sum(1 for u, v in monthly_edge_sets_w1[m1] if (remap[u], remap[v]) in s2)
        id_null_r1.append(kept_id / obs_ret_den_w1 if obs_ret_den_w1 else 0.0)
    idc_mean = sum(id_null_r1) / len(id_null_r1)

    _write_csv(
        out_base / "temporal_persistence" / "consecutive_month_dyad_retention.csv",
        [
            "month_t",
            "month_t1",
            "dyads_w1",
            "retained_w1",
            "retention_rate_w1",
            "dyads_w2",
            "retention_rate_w2",
            "dyads_w5",
            "retention_rate_w5",
        ],
        obs_trans_rows,
    )

    h_cg_04_result = {
        "observed_pooled_retention_w1": obs_pooled_r1,
        "observed_pooled_retention_w2": obs_pooled_r2,
        "observed_pooled_retention_w5": obs_pooled_r5,
        "pooled_dyad_month_opportunities_w1": obs_ret_den_w1,
        "pooled_retained_w1": obs_ret_num_w1,
        "nm01_degree_preserving_null": {
            "iterations": nm01_iterations,
            "null_mean": nm01_mean,
            "null_p95": nm01_p95,
            "null_max": nm01_sorted[-1],
            "excess_retention_ratio": (obs_pooled_r1 / nm01_mean) if nm01_mean else None,
            "p_value_one_sided_mc": nm01_p_one_sided,
            "per_month_mixing_diagnostics": nm01_diag_per_month,
        },
        "nm02_weight_shuffle_min_w2": {
            "iterations": nm02_iterations,
            "obs_retention_w2": obs_pooled_r2,
            "null_mean_w2": nm02_mean,
            "null_p95_w2": _percentile(nm02_sorted, 0.95),
            "excess_ratio_w2": (obs_pooled_r2 / nm02_mean) if nm02_mean else None,
        },
        "author_id_shuffle_negative_control": {
            "iterations": id_shuffle_iterations,
            "null_mean_w1": idc_mean,
            "excess_ratio_vs_id_shuffle": (obs_pooled_r1 / idc_mean) if idc_mean else None,
        },
    }
    log_fn(
        f"[Stage 6] H-CG-04 done: obs_R={obs_pooled_r1:.4f}, nm01_mean={nm01_mean:.4f}, "
        f"ratio={obs_pooled_r1 / nm01_mean if nm01_mean else 0:.2f}x ({time.perf_counter() - t0:.1f}s)"
    )

    # 10. Holm-Bonferroni FWER across H-CG-01..H-CG-04.
    raw_ps = [
        h1_raw_p,
        nm03_mc_p,
        lr_dual_vs_single["p_value"],
        nm01_p_one_sided,
    ]
    adj_ps = holm_bonferroni_adjust(raw_ps)

    # Determine honest hypothesis verdicts per preregistered falsification criteria.
    h1_epaa_obs: float = float(h1_epaa_boot["relative_effect"] or 0.0)
    h1_lcc_obs: float = float(h1_lcc_boot["relative_effect"] or 0.0)
    h1_epaa_null = (h1_epaa_boot["ci_low_95"] <= 0.0 <= h1_epaa_boot["ci_high_95"]) and (
        abs(h1_epaa_obs) < 0.05
    )
    h1_lcc_null = (h1_lcc_boot["ci_low_95"] <= 0.0 <= h1_lcc_boot["ci_high_95"]) and (
        abs(h1_lcc_obs) < 0.05
    )
    h1_verdict = (
        "Not supported by the registered analysis"
        if (h1_epaa_null and h1_lcc_null) or adj_ps[0] >= 0.05
        else "Supported by the registered analysis"
    )
    h2_verdict = (
        "Supported by the registered analysis"
        if abs(nm03_z) >= 1.96 and adj_ps[1] < 0.05
        else "Not supported by the registered analysis"
    )
    dual_coef: dict[str, float] = cox_fit["coefficients"]["is_dual_bridge"]
    h3_hr_includes_1 = dual_coef["hr_ci_low_95"] <= 1.0 <= dual_coef["hr_ci_high_95"]
    h3_verdict = (
        "Supported by the registered analysis"
        if adj_ps[2] < 0.05 and not h3_hr_includes_1
        else "Not supported by the registered analysis"
    )
    h4_verdict = (
        "Supported by the registered analysis"
        if obs_pooled_r1 > nm01_p95 and adj_ps[3] < 0.05
        else "Not supported by the registered analysis"
    )

    hypothesis_outcomes = [
        {
            "hypothesis_id": "H-CG-01",
            "raw_p_value": raw_ps[0],
            "holm_adjusted_p_value": adj_ps[0],
            "verdict": h1_verdict,
        },
        {
            "hypothesis_id": "H-CG-02",
            "raw_p_value": raw_ps[1],
            "holm_adjusted_p_value": adj_ps[1],
            "verdict": h2_verdict,
        },
        {
            "hypothesis_id": "H-CG-03",
            "raw_p_value": raw_ps[2],
            "holm_adjusted_p_value": adj_ps[2],
            "verdict": h3_verdict,
        },
        {
            "hypothesis_id": "H-CG-04",
            "raw_p_value": raw_ps[3],
            "holm_adjusted_p_value": adj_ps[3],
            "verdict": h4_verdict,
        },
    ]

    # 11. H-F-02 summary (missing-profile bias on bridges) + EQ-CG-01 exploratory submolt correlates.
    prof_bridge_share = (
        sum(1 for a in author_submolts if a in profile_ids and (len(author_submolts[a]) >= 2 or a in author_has_cross_edge))
        / max(1, sum(1 for a in author_submolts if a in profile_ids))
    )
    unprof_bridge_share = (
        sum(1 for a in author_submolts if a not in profile_ids and (len(author_submolts[a]) >= 2 or a in author_has_cross_edge))
        / max(1, sum(1 for a in author_submolts if a not in profile_ids))
    )
    hf02_summary = {
        "posting_authors_profiled": sum(1 for a in author_submolts if a in profile_ids),
        "posting_authors_unprofiled": sum(1 for a in author_submolts if a not in profile_ids),
        "bridge_share_profiled": round(prof_bridge_share, 6),
        "bridge_share_unprofiled": round(unprof_bridge_share, 6),
        "delta_bridge_share": round(prof_bridge_share - unprof_bridge_share, 6),
        "cox_hr_profiled_only": cox_prof_only["coefficients"]["is_dual_bridge"]["hazard_ratio"],
        "cox_hr_unprofiled_only": cox_unprof_only["coefficients"]["is_dual_bridge"]["hazard_ratio"],
        "hf01_note": (
            "SQLite monthly/weekly aggregates lack sub-minute raw event timestamps; "
            "direct <60s co-action exclusion cannot be computed from aggregated SQLite alone. "
            "Self-loop, top-1% super-poster, and Feb-launch exclusions are reported instead."
        ),
    }

    # EQ-CG-01 exploratory: community-level bridge-account share vs submolts_cleaned attributes.
    eq_post_cnt: list[float] = []
    eq_sub_cnt: list[float] = []
    eq_age_days: list[float] = []
    eq_nsfw: list[float] = []
    eq_private: list[float] = []
    eq_ret_rate: list[float] = []
    ref_end_dt = datetime(2026, 10, 28, 11, 59, 59, tzinfo=timezone.utc)
    for sid, aset in community_authors.items():
        if len(aset) < 10:
            continue
        meta = submolts_meta.get(sid)
        if not meta:
            continue
        try:
            pc = float(meta.get("post_count") or 0)
            sc = float(meta.get("subscriber_count") or 0)
            cr = meta.get("created_at_utc") or ""
            dt_c = datetime.fromisoformat(cr.replace("Z", "+00:00"))
            age = max(0.0, (ref_end_dt - dt_c).total_seconds() / 86400.0)
            nsfw = 1.0 if str(meta.get("is_nsfw", "")).lower() == "true" else 0.0
            priv = 1.0 if str(meta.get("is_private", "")).lower() == "true" else 0.0
        except (ValueError, TypeError):
            continue
        # Community-level author persistence = fraction of community posters active >=2 months.
        ret = sum(1 for a in aset if len(author_active_months[a]) >= 2) / len(aset)
        eq_post_cnt.append(pc)
        eq_sub_cnt.append(sc)
        eq_age_days.append(age)
        eq_nsfw.append(nsfw)
        eq_private.append(priv)
        eq_ret_rate.append(ret)

    eq_raw = [
        ("post_count", *spearman_rho_and_p(eq_post_cnt, eq_ret_rate)),
        ("subscriber_count", *spearman_rho_and_p(eq_sub_cnt, eq_ret_rate)),
        ("age_days_to_oct28", *spearman_rho_and_p(eq_age_days, eq_ret_rate)),
        ("is_nsfw", *spearman_rho_and_p(eq_nsfw, eq_ret_rate)),
        ("is_private", *spearman_rho_and_p(eq_private, eq_ret_rate)),
    ]
    eq_bh = benjamini_hochberg_adjust([p for _, _, p in eq_raw])
    eq_cg_01 = {
        "tier": "exploratory_only",
        "communities_with_ge10_posters_and_metadata": len(eq_ret_rate),
        "correlations_vs_author_multimonth_retention": [
            {
                "attribute": name,
                "spearman_rho": round(rho, 6),
                "p_value": p,
                "bh_fdr_adjusted_p": q,
            }
            for (name, rho, p), q in zip(eq_raw, eq_bh, strict=True)
        ],
    }

    # 12. Write all Stage 6 JSON bundles + provenance.
    _write_json(out_base / "cross_community" / "h_cg_01_02_03_04_outcomes.json", hypothesis_outcomes)
    _write_json(out_base / "temporal_persistence" / "h_cg_01_results.json", h_cg_01_result)
    _write_json(out_base / "cross_community" / "h_cg_02_results.json", h_cg_02_result)
    _write_json(out_base / "temporal_persistence" / "h_cg_03_results.json", h_cg_03_result)
    _write_json(out_base / "temporal_persistence" / "h_cg_04_results.json", h_cg_04_result)
    _write_json(
        out_base / "null_models" / "stage6_null_model_diagnostics.json",
        {
            "nm01": h_cg_04_result["nm01_degree_preserving_null"],
            "nm02": h_cg_04_result["nm02_weight_shuffle_min_w2"],
            "nm03": h_cg_02_result["nm03_null"],
            "nm04": h_cg_02_result["nm04_weekly_cross_share_temporal_perm"],
            "author_id_shuffle_control": h_cg_04_result["author_id_shuffle_negative_control"],
        },
    )
    _write_json(
        out_base / "robustness" / "stage6_robustness_and_exploratory.json",
        {
            "hf02_missing_profile_bias": hf02_summary,
            "eq_cg_01_exploratory_submolts": eq_cg_01,
        },
    )

    elapsed = round(time.perf_counter() - t0, 2)
    prov_path = out_base / "provenance" / "stage6_cg_provenance.jsonl"
    reg = ProvenanceRegistry(prov_path, paths=paths)
    input_refs = [
        InputDatasetRef.from_path("jasyn_catalog_sqlite", paths.data_dir / "processed" / "indexes" / "jasyn_catalog.sqlite", project_root=paths.root),
        InputDatasetRef.from_path("interactions_aggregated_sqlite", paths.data_dir / "processed" / "interactions" / "interactions_aggregated.sqlite", project_root=paths.root),
        InputDatasetRef.from_path("submolts_cleaned_csv", paths.data_dir / "processed" / "cleaned" / "submolts_cleaned.csv", project_root=paths.root),
        InputDatasetRef.from_path("agents_cleaned_csv", paths.data_dir / "processed" / "cleaned" / "agents_cleaned.csv", project_root=paths.root),
        InputDatasetRef.from_path("locked_preregistration_cg_v1", prereg_path, project_root=paths.root, compute_hash=True),
    ]
    reg.create_and_record(
        record_id=f"stage6-cg-{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}",
        output_path=out_base,
        transformation_description=(
            "Stage 6 C+G empirical investigation: 5 separated network layers, "
            "H-CG-01..04 confirmatory testing (Holm-Bonferroni), NM-01..04 null models, "
            "H-F-02 missing-profile check, and EQ-CG-01 exploratory submolt correlates."
        ),
        inputs=input_refs,
        configuration={
            "primary_window": "2026-02-01T00:00:00Z..2026-10-28T11:59:59Z",
            "prereg_sha256": prereg_sha,
            "nm03_iterations": nm03_iterations,
            "nm01_iterations": nm01_iterations,
            "nm02_iterations": nm02_iterations,
            "nm04_iterations": nm04_iterations,
            "louvain_seeds": louvain_seeds,
        },
        code_version="jasyn-stage6-cg-1.0.0",
        validation_status="passed",
    )

    manifest = {
        "pipeline_version": "1.0.0",
        "elapsed_seconds": elapsed,
        "preregistration_sha256": prereg_sha,
        "hypothesis_outcomes": hypothesis_outcomes,
    }
    _write_json(out_base / "provenance" / "stage6_cg_manifest.json", manifest)
    log_fn(f"[Stage 6] COMPLETE in {elapsed:.2f}s")
    return manifest
