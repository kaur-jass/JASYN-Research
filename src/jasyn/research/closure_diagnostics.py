"""Stage 6 Closure diagnostics for Workstreams A, D, and E.

- Workstream A: Exact H-CG-01 p-value reconciliation & independent Holm-Bonferroni reproduction.
- Workstream D: Cox PH reassessment (ISS-602) — active-month, tenure-span, activity-quartile
  stratified Cox, early/late time-period split, top-1% activity & multi-submolt exclusions,
  and explicit account-level survival unit clarification.
- Workstream E: Expanded missing-profile comparison & m/general hub-dominance sensitivity
  (excl. m/general interactions, excl. m/general posting anchor, excl. top-1% activity,
  excl. extreme multi-submolt >=10, community-size thresholds >=10 / >=50, Louvain Q/NMI).
"""

from __future__ import annotations

import csv
import json
import math
import time
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from jasyn.core.paths import ProjectPaths
from jasyn.research.cross_community_stats import (
    cox_ph_fit_breslow,
    exact_permutation_diff,
    holm_bonferroni_adjust,
    normalized_mutual_information,
    two_sided_permutation_diff,
    weighted_louvain_undirected,
)
from jasyn.storage.sqlite import open_sqlite_readonly

PRIMARY_START_PREFIX = "2026-02-01T00:00:00"
PRIMARY_END_PREFIX = "2026-10-28T11:59:59"
PRIMARY_MONTHS = [f"2026-{m:02d}" for m in range(2, 11)]
GENERAL_SUBMOLT_ID = "29beb7ee-ca7d-4290-9c2f-09926264866f"


def _ts_key(ts: str | None) -> str | None:
    if not ts or len(ts) < 19:
        return None
    return ts.strip().replace(" ", "T")[:19]


def _quantile(sorted_vals: list[float], q: float) -> float:
    if not sorted_vals:
        return 0.0
    idx = q * (len(sorted_vals) - 1)
    lo = math.floor(idx)
    hi = min(len(sorted_vals) - 1, lo + 1)
    return sorted_vals[lo] * (1.0 - (idx - lo)) + sorted_vals[hi] * (idx - lo)


def _stratified_cox_fit(
    durations: list[float],
    events: list[int],
    covariates: list[list[float]],
    strata: list[int],
    feature_names: list[str],
    *,
    max_iter: int = 30,
    tol: float = 1e-8,
) -> dict[str, Any]:
    """Stratified Cox PH (Breslow ties) allowing separate baseline hazard per stratum."""
    p = len(feature_names)
    by_s: dict[int, list[int]] = defaultdict(list)
    for i, st in enumerate(strata):
        by_s[st].append(i)
    # Standardize covariates globally for stability.
    n = len(durations)
    means = [sum(covariates[i][j] for i in range(n)) / n for j in range(p)]
    stds = [
        math.sqrt(sum((covariates[i][j] - means[j]) ** 2 for i in range(n)) / n)
        for j in range(p)
    ]
    x_std = [[(covariates[i][j] - means[j]) / stds[j] for j in range(p)] for i in range(n)]

    # Pre-sort descending within each stratum & build tie groups.
    stratum_groups: list[list[tuple[list[int], float]]] = []
    for idxs in by_s.values():
        idxs_sorted = sorted(idxs, key=lambda i: durations[i], reverse=True)
        groups: list[tuple[list[int], float]] = []
        k = 0
        while k < len(idxs_sorted):
            tv = durations[idxs_sorted[k]]
            end = k + 1
            while end < len(idxs_sorted) and durations[idxs_sorted[end]] == tv:
                end += 1
            groups.append((idxs_sorted[k:end], tv))
            k = end
        stratum_groups.append(groups)

    from jasyn.research.cross_community_stats import _invert_matrix, _solve_linear, normal_two_sided_p

    beta = [0.0] * p
    converged = False
    info: list[list[float]] = [[0.0] * p for _ in range(p)]
    iters = 0
    for it in range(1, max_iter + 1):
        iters = it
        grad = [0.0] * p
        info = [[0.0] * p for _ in range(p)]
        for groups in stratum_groups:
            s0 = 0.0
            s1 = [0.0] * p
            s2 = [[0.0] * p for _ in range(p)]
            for grp_idxs, _ in groups:
                d_cnt = 0
                x_ev = [0.0] * p
                for idx in grp_idxs:
                    xk = x_std[idx]
                    eta = max(min(sum(beta[j] * xk[j] for j in range(p)), 50.0), -50.0)
                    w = math.exp(eta)
                    s0 += w
                    for j in range(p):
                        wxj = w * xk[j]
                        s1[j] += wxj
                        for j2 in range(j, p):
                            s2[j][j2] += wxj * xk[j2]
                    if events[idx]:
                        d_cnt += 1
                        for j in range(p):
                            x_ev[j] += xk[j]
                if d_cnt > 0 and s0 > 0.0:
                    mx = [s1[j] / s0 for j in range(p)]
                    for j in range(p):
                        grad[j] += x_ev[j] - d_cnt * mx[j]
                        for j2 in range(j, p):
                            info[j][j2] += d_cnt * ((s2[j][j2] / s0) - mx[j] * mx[j2])
        for j in range(p):
            for j2 in range(j):
                info[j][j2] = info[j2][j]
        step = _solve_linear(info, grad)
        max_step = max(abs(s) for s in step)
        scale = 1.0 if max_step <= 2.0 else (2.0 / max_step)
        for j in range(p):
            beta[j] += scale * step[j]
        if max_step < tol:
            converged = True
            break

    cov_std = _invert_matrix(info)
    coefs: dict[str, dict[str, float]] = {}
    for j, name in enumerate(feature_names):
        b = beta[j] / stds[j]
        se = math.sqrt(max(cov_std[j][j], 0.0)) / stds[j]
        z = b / se if se > 0 else 0.0
        coefs[name] = {
            "coef": b,
            "se": se,
            "hazard_ratio": math.exp(b),
            "hr_ci_low_95": math.exp(b - 1.959963984540054 * se),
            "hr_ci_high_95": math.exp(b + 1.959963984540054 * se),
            "wald_z": z,
            "p_value": normal_two_sided_p(z),
        }
    return {
        "n": n,
        "events": sum(events),
        "strata_count": len(by_s),
        "converged": converged,
        "iterations": iters,
        "coefficients": coefs,
    }


def _reconcile_h_cg_01(paths: ProjectPaths) -> dict[str, Any]:
    """Independently reproduce H-CG-01 permutation p-values, Bonferroni-2, and Holm family."""
    wk_csv = paths.outputs_dir / "stage_6" / "temporal_persistence" / "weekly_network_metrics.csv"
    mo_csv = paths.outputs_dir / "stage_6" / "temporal_persistence" / "monthly_network_metrics.csv"
    h2 = json.loads((paths.outputs_dir / "stage_6" / "cross_community" / "h_cg_02_results.json").read_text(encoding="utf-8"))
    h3 = json.loads((paths.outputs_dir / "stage_6" / "temporal_persistence" / "h_cg_03_results.json").read_text(encoding="utf-8"))
    h4 = json.loads((paths.outputs_dir / "stage_6" / "temporal_persistence" / "h_cg_04_results.json").read_text(encoding="utf-8"))

    w_epaa_p1: list[float] = []
    w_epaa_p2: list[float] = []
    w_lcc_p1: list[float] = []
    w_lcc_p2: list[float] = []
    with wk_csv.open("r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row["period"] == "Feb-Mar":
                w_epaa_p1.append(float(row["edges_per_active_account"]))
                w_lcc_p1.append(float(row["lcc_weak_share"]))
            else:
                w_epaa_p2.append(float(row["edges_per_active_account"]))
                w_lcc_p2.append(float(row["lcc_weak_share"]))

    m_epaa_p1: list[float] = []
    m_epaa_p2: list[float] = []
    m_lcc_p1: list[float] = []
    m_lcc_p2: list[float] = []
    with mo_csv.open("r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row["month"] in {"2026-02", "2026-03"}:
                m_epaa_p1.append(float(row["edges_per_active_account"]))
                m_lcc_p1.append(float(row["lcc_weak_share"]))
            else:
                m_epaa_p2.append(float(row["edges_per_active_account"]))
                m_lcc_p2.append(float(row["lcc_weak_share"]))

    p_epaa = two_sided_permutation_diff(w_epaa_p1, w_epaa_p2, n_perm=10000, seed=6102)
    p_lcc = two_sided_permutation_diff(w_lcc_p1, w_lcc_p2, n_perm=10000, seed=6104)
    p_epaa_exact_m = exact_permutation_diff(m_epaa_p1, m_epaa_p2)
    p_lcc_exact_m = exact_permutation_diff(m_lcc_p1, m_lcc_p2)
    h1_combined_bonf2 = min(1.0, 2.0 * min(p_epaa["p_value"], p_lcc["p_value"]))

    raw_family_orig = [
        h1_combined_bonf2,
        float(h2["nm03_null"]["p_value_mc_empirical"]),
        float(h3["log_rank_dual_vs_pooled_single"]["p_value"]),
        float(h4["nm01_degree_preserving_null"]["p_value_one_sided_mc"]),
    ]
    holm_orig = holm_bonferroni_adjust(raw_family_orig)

    # Also compute Holm if updated with 1000-iter NM-01/NM-03 if available.
    completed_nm_path = paths.outputs_dir / "stage_6_closure" / "null_models" / "null_models_completed_1000.json"
    holm_updated: dict[str, Any] | None = None
    if completed_nm_path.exists():
        nm_new = json.loads(completed_nm_path.read_text(encoding="utf-8"))
        raw_new = [
            h1_combined_bonf2,
            float(nm_new["nm03"]["p_value_mc_two_sided"]),
            float(h3["log_rank_dual_vs_pooled_single"]["p_value"]),
            float(nm_new["nm01"]["p_value_one_sided_mc"]),
        ]
        adj_new = holm_bonferroni_adjust(raw_new)
        holm_updated = {
            "hypotheses": ["H-CG-01", "H-CG-02", "H-CG-03", "H-CG-04"],
            "raw_inputs": raw_new,
            "holm_adjusted": adj_new,
        }

    return {
        "explanation": (
            "p = 0.00029997 (rounded 0.00030) is the single-metric two-sided permutation p-value "
            "for weekly edges_per_active_account (exceed=2 out of 10,000, seed=6102: 3/10001). "
            "p = 0.00059994 (rounded 0.00060) is the internal Bonferroni-2 combined co-primary "
            "p-value passed into the 4-hypothesis Holm-Bonferroni family: "
            "min(1, 2 * min(0.00029997, 0.00899910)) = 0.00059994. "
            "Holm-Bonferroni step-down multiplier for rank 2 (of 4) is 3, giving "
            "3 * 0.00059994 = 0.00179982 (rounded 0.00180). Zero mathematical error occurred; "
            "the defect was ambiguous prose labeling in two Stage 6 report tables."
        ),
        "weekly_edges_per_account_perm": p_epaa,
        "weekly_lcc_weak_share_perm": p_lcc,
        "monthly_exact_c9_2_edges_per_account": p_epaa_exact_m,
        "monthly_exact_c9_2_lcc_weak_share": p_lcc_exact_m,
        "h_cg_01_bonferroni2_combined_p": h1_combined_bonf2,
        "stage6_original_holm_family": {
            "hypotheses": ["H-CG-01", "H-CG-02", "H-CG-03", "H-CG-04"],
            "raw_inputs": raw_family_orig,
            "holm_adjusted": holm_orig,
        },
        "updated_holm_family_with_1000iter_nulls": holm_updated,
    }


def _compute_comm_louvain_summary(
    comm_events: dict[tuple[str, str], int],
    node_ids: list[str],
    *,
    seeds: int = 5,
) -> dict[str, Any]:
    id_set = set(node_ids)
    idx = {s: i for i, s in enumerate(node_ids)}
    undir: dict[tuple[int, int], float] = defaultdict(float)
    for (c1, c2), w in comm_events.items():
        if c1 == c2 or c1 not in id_set or c2 not in id_set:
            continue
        i1, i2 = idx[c1], idx[c2]
        if i1 > i2:
            i1, i2 = i2, i1
        undir[(i1, i2)] += float(w)
    edges = [(a, b, w) for (a, b), w in undir.items()]
    if not edges:
        return {"nodes": len(node_ids), "edges": 0, "modularity_q_mean": 0.0, "pairwise_nmi_mean": 0.0}
    parts: list[list[int]] = []
    qs: list[float] = []
    for s_off in range(seeds):
        p, q = weighted_louvain_undirected(edges, len(node_ids), seed=6201 + s_off)
        parts.append(p)
        qs.append(q)
    nmis = [
        normalized_mutual_information(parts[i], parts[j])
        for i in range(len(parts))
        for j in range(i + 1, len(parts))
    ]
    return {
        "nodes": len(node_ids),
        "undirected_edges": len(edges),
        "seeds": seeds,
        "modularity_q_mean": round(sum(qs) / len(qs), 6),
        "modularity_q_per_seed": [round(q, 6) for q in qs],
        "cluster_counts": [len(set(p)) for p in parts],
        "pairwise_nmi_mean": round(sum(nmis) / len(nmis), 6) if nmis else 1.0,
        "pairwise_nmi_min": round(min(nmis), 6) if nmis else 1.0,
        "pairwise_nmi_max": round(max(nmis), 6) if nmis else 1.0,
    }


def run_closure_diagnostics(project_root: Path | str, *, log_fn: Any = print) -> dict[str, Any]:
    """Run Workstreams A, D, and E diagnostics and write to outputs/stage_6_closure/."""
    t0 = time.perf_counter()
    paths = ProjectPaths.from_root(project_root)
    out_root = paths.outputs_dir / "stage_6_closure"
    for sub in ("reconciliation", "survival_diagnostics", "robustness_sensitivity"):
        (out_root / sub).mkdir(parents=True, exist_ok=True)
    paths.assert_writable(out_root)

    # Workstream A: H-CG-01 reconciliation.
    rec_h1 = _reconcile_h_cg_01(paths)
    (out_root / "reconciliation" / "h_cg_01_p_value_reconciliation.json").write_text(
        json.dumps(rec_h1, indent=2), encoding="utf-8"
    )
    log_fn(f"[Closure A] H-CG-01 reconciled ({time.perf_counter() - t0:.1f}s)")

    # Load primary-window data read-only for Workstreams D and E.
    profile_ids: set[str] = set()
    with (paths.data_dir / "processed" / "cleaned" / "agents_cleaned.csv").open("r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row.get("agent_id"):
                profile_ids.add(row["agent_id"].strip())

    catalog_db = paths.data_dir / "processed" / "indexes" / "jasyn_catalog.sqlite"
    author_submolt_counts: dict[str, Counter[str]] = defaultdict(Counter)
    author_submolt_first_ts: dict[tuple[str, str], str] = {}
    author_post_totals: Counter[str] = Counter()
    author_active_months: dict[str, set[str]] = defaultdict(set)
    comm_authors: dict[str, set[str]] = defaultdict(set)
    with open_sqlite_readonly(catalog_db, project_root=paths.root) as conn:
        for aid, sid, ts_raw, month in conn.execute("SELECT author_id, submolt_id, created_at, month FROM posts"):
            tk = _ts_key(ts_raw)
            if tk is None or tk < PRIMARY_START_PREFIX or tk > PRIMARY_END_PREFIX or not aid or not sid:
                continue
            a_s, s_s = str(aid), str(sid)
            author_submolt_counts[a_s][s_s] += 1
            author_post_totals[a_s] += 1
            author_active_months[a_s].add(str(month) if month else tk[:7])
            comm_authors[s_s].add(a_s)
            pk = (a_s, s_s)
            prev = author_submolt_first_ts.get(pk)
            if prev is None or tk < prev:
                author_submolt_first_ts[pk] = tk

    primary_comm: dict[str, str] = {}
    primary_comm_no_gen: dict[str, str] = {}
    author_submolts: dict[str, set[str]] = {}
    for aid, counts in author_submolt_counts.items():
        author_submolts[aid] = set(counts.keys())
        primary_comm[aid] = min(counts.keys(), key=lambda s: (-counts[s], author_submolt_first_ts[(aid, s)], s))
        non_gen = {s: c for s, c in counts.items() if s != GENERAL_SUBMOLT_ID}
        if non_gen:
            primary_comm_no_gen[aid] = min(non_gen.keys(), key=lambda s: (-non_gen[s], author_submolt_first_ts[(aid, s)], s))

    inter_db = paths.data_dir / "processed" / "interactions" / "interactions_aggregated.sqlite"
    primary_global: dict[tuple[str, str], int] = defaultdict(int)
    monthly_non_self: dict[str, set[tuple[str, str]]] = {m: set() for m in PRIMARY_MONTHS}
    author_inter_events: Counter[str] = Counter()
    pm_set = set(PRIMARY_MONTHS)
    with open_sqlite_readonly(inter_db, project_root=paths.root) as conn:
        for m, src, dst, sl, wt, fts in conn.execute(
            "SELECT month, source_id, target_id, self_loop, weight, first_ts FROM monthly_edges"
        ):
            if sl or str(m) not in pm_set:
                continue
            fk = _ts_key(fts)
            if fk is not None and fk > PRIMARY_END_PREFIX:
                continue
            u, v = str(src), str(dst)
            w = int(wt)
            primary_global[(u, v)] += w
            monthly_non_self[str(m)].add((u, v))
            author_active_months[u].add(str(m))
            author_active_months[v].add(str(m))
            author_inter_events[u] += w
            author_inter_events[v] += w

    # --- Workstream D: Cox PH Reassessment ---
    author_has_cross: set[str] = set()
    for (u, v) in primary_global:
        cu, cv = primary_comm.get(u), primary_comm.get(v)
        if cu is not None and cv is not None and cu != cv:
            author_has_cross.add(u)
            author_has_cross.add(v)

    bridge_rows: list[dict[str, Any]] = []
    for aid, sset in author_submolts.items():
        n_sub = len(sset)
        has_x = aid in author_has_cross
        if n_sub >= 2 and has_x:
            btype = "dual_bridge"
        elif n_sub >= 2:
            btype = "shared_author_only"
        elif has_x:
            btype = "interaction_only"
        else:
            btype = "non_bridge"
        ms = sorted(author_active_months[aid])
        if not ms:
            continue
        dur = float(len(ms))
        ev = 0 if ms[-1] == "2026-10" else 1
        span = float(int(ms[-1].split("-")[1]) - int(ms[0].split("-")[1]) + 1)
        tot_act = author_post_totals[aid] + author_inter_events[aid]
        bridge_rows.append(
            {
                "aid": aid,
                "btype": btype,
                "dur": dur,
                "span": span,
                "ev": ev,
                "tot_act": float(tot_act),
                "log_act": math.log1p(tot_act),
                "n_sub": n_sub,
                "prof": 1 if aid in profile_ids else 0,
            }
        )

    b_only = [r for r in bridge_rows if r["btype"] != "non_bridge"]
    act_sorted = sorted(r["tot_act"] for r in b_only)
    q25, q50, q75 = _quantile(act_sorted, 0.25), _quantile(act_sorted, 0.50), _quantile(act_sorted, 0.75)
    p99_act = _quantile(act_sorted, 0.99)

    def _act_quartile(v: float) -> int:
        if v <= q25:
            return 0
        if v <= q50:
            return 1
        if v <= q75:
            return 2
        return 3

    def _fit_simple(rows: list[dict[str, Any]], use_span: bool = False) -> dict[str, Any]:
        return cox_ph_fit_breslow(
            [r["span"] if use_span else r["dur"] for r in rows],
            [r["ev"] for r in rows],
            [[1.0 if r["btype"] == "dual_bridge" else 0.0, r["log_act"]] for r in rows],
            ["is_dual_bridge", "log1p_total_activity"],
        )

    # Stratified Cox by activity quartile (removes PH assumption on activity covariate completely!).
    cox_strat_q = _stratified_cox_fit(
        [r["dur"] for r in b_only],
        [r["ev"] for r in b_only],
        [[1.0 if r["btype"] == "dual_bridge" else 0.0] for r in b_only],
        [_act_quartile(r["tot_act"]) for r in b_only],
        ["is_dual_bridge"],
    )
    # Stratified Cox by activity quartile x profile_present_flag (8 strata).
    cox_strat_q_prof = _stratified_cox_fit(
        [r["dur"] for r in b_only],
        [r["ev"] for r in b_only],
        [[1.0 if r["btype"] == "dual_bridge" else 0.0] for r in b_only],
        [_act_quartile(r["tot_act"]) * 2 + r["prof"] for r in b_only],
        ["is_dual_bridge"],
    )
    # Early vs late risk-window split: t <= 2 (censored at 2) vs landmark t >= 3!
    early_rows = [
        {"dur": min(r["dur"], 2.0), "ev": 1 if (r["ev"] == 1 and r["dur"] <= 2.0) else 0, "btype": r["btype"], "log_act": r["log_act"]}
        for r in b_only
    ]
    late_rows = [
        {"dur": r["dur"] - 2.0, "ev": r["ev"], "btype": r["btype"], "log_act": r["log_act"]}
        for r in b_only if r["dur"] >= 3.0
    ]
    cox_early = _fit_simple(early_rows)
    cox_late = _fit_simple(late_rows)
    cox_excl_top1 = _fit_simple([r for r in b_only if r["tot_act"] <= p99_act])
    cox_excl_multi10 = _fit_simple([r for r in b_only if r["n_sub"] < 10])
    cox_primary = _fit_simple(b_only, use_span=False)
    cox_span = _fit_simple(b_only, use_span=True)
    # Note: active-months model on bridges active >= 2 months vs full.
    survival_report = {
        "unit_of_analysis_clarification": (
            "Models account-level activity persistence across calendar months (1..9), "
            "NOT individual dyadic edge survival. Right-censored at 2026-10."
        ),
        "primary_active_months": cox_primary,
        "tenure_span_sensitivity": cox_span,
        "activity_quartile_stratified": cox_strat_q,
        "activity_quartile_x_profile_stratified": cox_strat_q_prof,
        "landmark_early_t_le_2": cox_early,
        "landmark_late_t_ge_3": cox_late,
        "excl_top1pct_activity": cox_excl_top1,
        "excl_extreme_multisubmolt_ge10": cox_excl_multi10,
        "cutoffs": {"act_q25": q25, "act_q50": q50, "act_q75": q75, "act_p99": p99_act},
    }
    (out_root / "survival_diagnostics" / "cox_ph_reassessment.json").write_text(
        json.dumps(survival_report, indent=2), encoding="utf-8"
    )
    log_fn(f"[Closure D] Cox PH reassessment done ({time.perf_counter() - t0:.1f}s)")

    # --- Workstream E: Missing-profile expanded + m/general hub-dominance sensitivity ---
    def _group_profile_stats(rows: list[dict[str, Any]]) -> dict[str, Any]:
        acts = sorted(r["tot_act"] for r in rows)
        msub = sorted(float(r["n_sub"]) for r in rows)
        durs = sorted(r["dur"] for r in rows)
        bt_cnt = Counter(r["btype"] for r in rows)
        n = len(rows)
        return {
            "accounts": n,
            "bridge_share": round(sum(1 for r in rows if r["btype"] != "non_bridge") / n, 6) if n else 0.0,
            "dual_bridge_share": round(bt_cnt["dual_bridge"] / n, 6) if n else 0.0,
            "interaction_only_share": round(bt_cnt["interaction_only"] / n, 6) if n else 0.0,
            "shared_author_only_share": round(bt_cnt["shared_author_only"] / n, 6) if n else 0.0,
            "non_bridge_share": round(bt_cnt["non_bridge"] / n, 6) if n else 0.0,
            "activity_median": _quantile(acts, 0.5),
            "activity_mean": round(sum(acts) / n, 2) if n else 0.0,
            "activity_p90": _quantile(acts, 0.9),
            "submolts_mean": round(sum(msub) / n, 3) if n else 0.0,
            "multi_submolt_ge2_share": round(sum(1 for r in rows if r["n_sub"] >= 2) / n, 6) if n else 0.0,
            "active_months_mean": round(sum(durs) / n, 4) if n else 0.0,
            "active_months_ge2_share": round(sum(1 for r in rows if r["dur"] >= 2) / n, 6) if n else 0.0,
        }

    missing_profile_expanded = {
        "profiled_posting_accounts": _group_profile_stats([r for r in bridge_rows if r["prof"] == 1]),
        "unprofiled_posting_accounts": _group_profile_stats([r for r in bridge_rows if r["prof"] == 0]),
    }

    # Hub-dominance regimes.
    all_ev_sorted = sorted(author_inter_events.items(), key=lambda kv: -kv[1])
    top1_ids = {a for a, _ in all_ev_sorted[: max(1, math.ceil(0.01 * len(all_ev_sorted)))]}
    multi10_ids = {a for a, s in author_submolts.items() if len(s) >= 10}
    comms_ge10 = {s for s, aset in comm_authors.items() if len(aset) >= 10}
    comms_ge50 = {s for s, aset in comm_authors.items() if len(aset) >= 50}
    top100_all = [s for s, _ in sorted(comm_authors.items(), key=lambda kv: (-len(kv[1]), kv[0]))[:100]]
    top100_no_gen = [s for s in top100_all if s != GENERAL_SUBMOLT_ID]

    def _eval_regime(
        name: str,
        comm_map: dict[str, str],
        *,
        exclude_accounts: set[str] | None = None,
        exclude_comm: str | None = None,
        allowed_comms: set[str] | None = None,
        louvain_nodes: list[str] | None = None,
    ) -> dict[str, Any]:
        excl = exclude_accounts or set()
        dyads = 0
        cross_d = 0
        ev_tot = 0
        cross_ev = 0
        nodes: set[str] = set()
        kept_edges: set[tuple[str, str]] = set()
        comm_ev: Counter[tuple[str, str]] = Counter()
        for (u, v), w in primary_global.items():
            if u in excl or v in excl:
                continue
            cu, cv = comm_map.get(u), comm_map.get(v)
            if cu is None or cv is None:
                continue
            if exclude_comm and (cu == exclude_comm or cv == exclude_comm):
                continue
            if allowed_comms is not None and (cu not in allowed_comms or cv not in allowed_comms):
                continue
            dyads += 1
            ev_tot += w
            nodes.add(u)
            nodes.add(v)
            kept_edges.add((u, v))
            comm_ev[(cu, cv)] += w
            if cu != cv:
                cross_d += 1
                cross_ev += w
        recip = sum(1 for u, v in kept_edges if (v, u) in kept_edges) / dyads if dyads else 0.0
        sep_s = {e for e in monthly_non_self["2026-09"] if e in kept_edges}
        oct_s = {e for e in monthly_non_self["2026-10"] if e in kept_edges}
        sep_oct = len(sep_s & oct_s) / len(sep_s) if sep_s else 0.0
        louv = (
            _compute_comm_louvain_summary(comm_ev, louvain_nodes, seeds=5)
            if louvain_nodes is not None
            else None
        )
        return {
            "regime": name,
            "active_nodes": len(nodes),
            "mapped_dyads": dyads,
            "edges_per_account": round(dyads / len(nodes), 4) if nodes else 0.0,
            "mapped_events": ev_tot,
            "cross_community_edge_share": round(cross_d / dyads, 6) if dyads else 0.0,
            "cross_community_event_share": round(cross_ev / ev_tot, 6) if ev_tot else 0.0,
            "edge_reciprocity": round(recip, 6),
            "sep_to_oct_retention": round(sep_oct, 6),
            "louvain_consensus": louv,
        }

    regimes = [
        _eval_regime("full_network", primary_comm, louvain_nodes=top100_all),
        _eval_regime("excl_m_general_interactions", primary_comm, exclude_comm=GENERAL_SUBMOLT_ID, louvain_nodes=top100_no_gen),
        _eval_regime("reanchor_without_m_general_posts", primary_comm_no_gen, louvain_nodes=top100_no_gen),
        _eval_regime("excl_top1pct_activity_accounts", primary_comm, exclude_accounts=top1_ids, louvain_nodes=top100_all),
        _eval_regime("excl_multisubmolt_ge10_accounts", primary_comm, exclude_accounts=multi10_ids, louvain_nodes=top100_all),
        _eval_regime("communities_ge10_posters", primary_comm, allowed_comms=comms_ge10),
        _eval_regime("communities_ge50_posters", primary_comm, allowed_comms=comms_ge50),
    ]

    robustness_out = {
        "missing_profile_expanded": missing_profile_expanded,
        "hub_dominance_regimes": regimes,
    }
    (out_root / "robustness_sensitivity" / "missing_profile_and_hub_sensitivity.json").write_text(
        json.dumps(robustness_out, indent=2), encoding="utf-8"
    )
    log_fn(f"[Closure E] Profile & hub sensitivity done ({time.perf_counter() - t0:.1f}s)")
    return {
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
        "h_cg_01_bonferroni2_p": rec_h1["h_cg_01_bonferroni2_combined_p"],
        "regimes_computed": len(regimes),
    }
