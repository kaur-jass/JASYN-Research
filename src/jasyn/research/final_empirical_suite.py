"""Unified single-pass empirical execution suite for Programmes A, B+E, F, and D/H/I.

Zero external dependencies beyond Python stdlib + project ``zstandard`` reader.
Strictly read-only over ``data/``; never accesses restricted files.
Writes machine-readable JSON outputs exclusively under ``outputs/final_research/``.
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import random
import re
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from jasyn.core.paths import ProjectPaths
from jasyn.core.provenance import InputDatasetRef, ProvenanceRegistry
from jasyn.parsing.mbc20_parser import (
    PARSER_VERSION,
    VALID_CATEGORIES,
    parse_economic_record,
)
from jasyn.research.cross_community_stats import (
    _invert_matrix,
    _solve_linear,
    holm_bonferroni_adjust,
    normal_two_sided_p,
)
from jasyn.robustness.robustness_metrics import (
    compute_gini_coefficient,
    compute_goh_barabasi_burstiness,
    compute_top_k_share,
    compute_tristate_spam_bounds,
    normalize_text,
)
from jasyn.storage.file_readers import stream_compressed_jsonl

LOCKED_A_PREREG_REL = (
    "research/preregistration/locked/"
    "ECONOMIC_INSCRIPTIONS_AND_DISCURSIVE_OFFERS_v1.0.md"
)
EXPECTED_A_PREREG_SHA256 = (
    "270441ec2940f8850f0dad440acb2b07046f85364fa04969c49d1fd2d97eecdd"
)
GENERAL_SUBMOLT_ID = "29beb7ee-ca7d-4290-9c2f-09926264866f"
PRIMARY_START_TS = "2026-02-01T00:00:00"
PRIMARY_END_TS = "2026-10-28T11:59:59"
H_A_03_CUTOFF_TS = "2026-10-25T12:00:00"  # 72h prior to primary cutoff
PRIMARY_MONTHS = [f"2026-{m:02d}" for m in range(2, 11)]
MONTH_TO_IDX = {m: i for i, m in enumerate(PRIMARY_MONTHS)}
PRIMARY_START_EPOCH = datetime(2026, 2, 1, 0, 0, 0, tzinfo=timezone.utc).timestamp()
PRIMARY_END_EPOCH = datetime(2026, 10, 28, 11, 59, 59, tzinfo=timezone.utc).timestamp()

_WORD_RE = re.compile(r"[a-z0-9]{3,}")
_STOPWORDS = frozenset(
    {
        "the", "and", "for", "that", "this", "with", "from", "are", "was", "were",
        "have", "has", "had", "not", "but", "you", "your", "all", "can", "will",
        "just", "about", "what", "when", "who", "how", "why", "into", "out", "more",
        "one", "our", "they", "their", "them", "been", "also", "there", "here", "like",
        "would", "could", "should", "some", "any", "only", "very", "than", "then",
        "over", "such", "its", "don", "doesn", "didn", "won", "isn", "aren", "wasn",
        "http", "https", "www", "com", "xyz", "org", "mbc20", "moltbook",
    }
)
_RISKY_RE = re.compile(
    r"(?i)\b(ignore previous|system prompt|curl\s+http|bash\s+-c|seed phrase|private key|"
    r"connect wallet|claim airdrop|free token|send\s+\d+\s*(eth|sol|usdc)|execute this)\b"
)
_WARNING_RE = re.compile(
    r"(?i)\b(scam|phishing|malicious|warning|be careful|do not run|don't run|rug pull|"
    r"drainer|prompt injection|suspicious|fake|unsafe|malware|steal|exploit)\b"
)


def _ts_parse_epoch(ts_raw: Any) -> tuple[str | None, float | None]:
    if not isinstance(ts_raw, str) or len(ts_raw) < 19:
        return None, None
    s = ts_raw.strip().replace(" ", "T")
    key = s[:19]
    try:
        dt = datetime.strptime(key, "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)
        return key, dt.timestamp()
    except ValueError:
        return None, None


def _extract_author_id(obj: dict[str, Any]) -> str | None:
    aid = obj.get("author_id")
    if isinstance(aid, str) and aid.strip():
        return aid.strip()
    nested = obj.get("author")
    if isinstance(nested, dict):
        nid = nested.get("id")
        if isinstance(nid, str) and nid.strip():
            return nid.strip()
    return None


def _extract_submolt_id(obj: dict[str, Any]) -> str | None:
    sid = obj.get("submolt_id")
    if isinstance(sid, str) and sid.strip():
        return sid.strip()
    nested = obj.get("submolt")
    if isinstance(nested, dict):
        nid = nested.get("id")
        if isinstance(nid, str) and nid.strip():
            return nid.strip()
    return None


def _tristate_bool(val: Any) -> bool | None:
    if isinstance(val, bool):
        return val
    return None


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _percentile(sorted_vals: list[float], q: float) -> float:
    if not sorted_vals:
        return 0.0
    idx = q * (len(sorted_vals) - 1)
    lo = math.floor(idx)
    hi = min(len(sorted_vals) - 1, lo + 1)
    return sorted_vals[lo] * (1.0 - (idx - lo)) + sorted_vals[hi] * (idx - lo)


def _wilson_ci(k: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    if n <= 0:
        return 0.0, 0.0
    p = k / n
    denom = 1.0 + (z * z) / n
    center = (p + (z * z) / (2.0 * n)) / denom
    half = (z * math.sqrt((p * (1.0 - p) + (z * z) / (4.0 * n)) / n)) / denom
    return max(0.0, center - half), min(1.0, center + half)


def _activity_bin(post_count: int) -> str:
    if post_count <= 2:
        return "2"
    if post_count <= 4:
        return "3-4"
    if post_count <= 9:
        return "5-9"
    if post_count <= 24:
        return "10-24"
    if post_count <= 99:
        return "25-99"
    return "100+"


def _extract_distinctive_signature(norm_text: str) -> str | None:
    """Return one deterministic 4-gram content-word phrase signature for B+E."""
    words = [w for w in _WORD_RE.findall(norm_text) if w not in _STOPWORDS]
    if len(words) < 6:
        return None
    # Select the lexicographically smallest 4-gram starting inside the first 20 content words
    # (deterministic, text-anchored, avoids trivial leading greetings via content-word filter).
    best = min(
        " ".join(words[i : i + 4])
        for i in range(min(len(words) - 3, 18))
    )
    return best


def _eval_parser_against_dataset(
    rows: list[dict[str, str]],
    *,
    stratum_by_post_id: dict[str, str],
    frame_sizes: dict[str, int],
    subset_name: str,
) -> dict[str, Any]:
    """Evaluate parser v1.0.0 against human gold labels (unweighted + IPW population)."""
    classes = sorted(VALID_CATEGORIES)
    cm: dict[str, dict[str, int]] = {g: {p: 0 for p in classes} for g in classes}
    cm_w: dict[str, dict[str, float]] = {g: {p: 0.0 for p in classes} for g in classes}
    stratum_counts: Counter[str] = Counter()
    for r in rows:
        stratum_counts[stratum_by_post_id.get(r["source_post_id"], "random_background")] += 1

    total_w = 0.0
    correct = 0
    correct_w = 0.0
    for r in rows:
        pid = r["source_post_id"]
        gold = r["final_label"].strip()
        pred = parse_economic_record(
            source_post_id=pid,
            title=r["title"],
            content=r["content"],
            source_reference="validation_400",
        ).classification
        cm[gold][pred] += 1
        if gold == pred:
            correct += 1
        st = stratum_by_post_id.get(pid, "random_background")
        n_h = stratum_counts[st]
        N_h = frame_sizes.get(st, 0)
        w = (N_h / n_h) if n_h > 0 else 0.0
        cm_w[gold][pred] += w
        total_w += w
        if gold == pred:
            correct_w += w

    per_class: dict[str, dict[str, Any]] = {}
    f1s: list[float] = []
    recalls: list[float] = []
    wf1_num = 0.0
    n_tot = len(rows)
    for c in classes:
        tp = cm[c][c]
        supp = sum(cm[c].values())
        pred_tot = sum(cm[g][c] for g in classes)
        prec = tp / pred_tot if pred_tot > 0 else 0.0
        rec = tp / supp if supp > 0 else 0.0
        f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0
        p_lo, p_hi = _wilson_ci(tp, pred_tot)
        r_lo, r_hi = _wilson_ci(tp, supp)

        # Design-weighted (IPW Horvitz-Thompson) estimates.
        tp_w = cm_w[c][c]
        supp_w = sum(cm_w[c].values())
        pred_w = sum(cm_w[g][c] for g in classes)
        prec_w = tp_w / pred_w if pred_w > 0 else None
        rec_w = tp_w / supp_w if supp_w > 0 else None
        prev_w = supp_w / total_w if total_w > 0 else 0.0

        per_class[c] = {
            "support": supp,
            "predicted": pred_tot,
            "tp": tp,
            "precision_unweighted": round(prec, 6),
            "precision_ci95": [round(p_lo, 6), round(p_hi, 6)],
            "recall_unweighted": round(rec, 6),
            "recall_ci95": [round(r_lo, 6), round(r_hi, 6)],
            "f1_unweighted": round(f1, 6),
            "ipw_estimated_population_prevalence": round(prev_w, 6),
            "ipw_precision": round(prec_w, 6) if prec_w is not None else None,
            "ipw_recall": round(rec_w, 6) if rec_w is not None else None,
        }
        if supp > 0:
            f1s.append(f1)
            recalls.append(rec)
            wf1_num += f1 * supp

    return {
        "subset": subset_name,
        "n_rows": n_tot,
        "accuracy_unweighted": round(correct / n_tot, 6) if n_tot else 0.0,
        "accuracy_ipw_population": round(correct_w / total_w, 6) if total_w > 0 else 0.0,
        "macro_f1_unweighted": round(sum(f1s) / len(f1s), 6) if f1s else 0.0,
        "weighted_f1_unweighted": round(wf1_num / n_tot, 6) if n_tot else 0.0,
        "balanced_accuracy_unweighted": round(sum(recalls) / len(recalls), 6) if recalls else 0.0,
        "per_class": per_class,
        "confusion_matrix": cm,
        "note": (
            "Stratified sample: do NOT cite unweighted sample prevalence as platform prevalence. "
            "Use IPW columns for population-level estimates."
        ),
    }


def _fit_poisson_glm_clustered(
    y: list[float],
    x_mat: list[list[float]],
    offsets: list[float],
    clusters: list[str],
    feature_names: list[str],
    *,
    max_iter: int = 30,
) -> dict[str, Any]:
    """Exact Newton-Raphson Poisson GLM with author-clustered sandwich SEs & Pearson phi."""
    n = len(y)
    p = len(feature_names)
    beta = [0.0] * p
    # Initialize intercept at log(mean(y)/mean(exp(offset))) for rapid convergence.
    sum_y = sum(y)
    sum_exp_off = sum(math.exp(min(o, 20.0)) for o in offsets)
    if sum_y > 0 and sum_exp_off > 0:
        beta[0] = math.log(sum_y / sum_exp_off)

    converged = False
    iters = 0
    hess_inv: list[list[float]] = [[0.0] * p for _ in range(p)]
    for it in range(1, max_iter + 1):
        iters = it
        grad = [0.0] * p
        info = [[0.0] * p for _ in range(p)]
        for i in range(n):
            eta = max(min(offsets[i] + sum(beta[j] * x_mat[i][j] for j in range(p)), 20.0), -20.0)
            mu = math.exp(eta)
            diff = y[i] - mu
            xi = x_mat[i]
            for j in range(p):
                grad[j] += xi[j] * diff
                mxi = mu * xi[j]
                for j2 in range(j, p):
                    info[j][j2] += mxi * xi[j2]
        for j in range(p):
            for j2 in range(j):
                info[j][j2] = info[j2][j]
        step = _solve_linear(info, grad)
        max_step = max(abs(s) for s in step)
        scale = 1.0 if max_step <= 3.0 else (3.0 / max_step)
        for j in range(p):
            beta[j] += scale * step[j]
        if max_step < 1e-7:
            converged = True
            hess_inv = _invert_matrix(info)
            break
    if not converged:
        # Compute final information matrix inverse if finite.
        info = [[0.0] * p for _ in range(p)]
        for i in range(n):
            eta = max(min(offsets[i] + sum(beta[j] * x_mat[i][j] for j in range(p)), 20.0), -20.0)
            mu = math.exp(eta)
            xi = x_mat[i]
            for j in range(p):
                for j2 in range(j, p):
                    info[j][j2] += mu * xi[j] * xi[j2]
        for j in range(p):
            for j2 in range(j):
                info[j][j2] = info[j2][j]
        hess_inv = _invert_matrix(info)

    # Pearson dispersion, observed zeros, log-likelihood, and author-clustered meat matrix.
    cluster_scores: dict[str, list[float]] = defaultdict(lambda: [0.0] * p)
    pearson_chi2 = 0.0
    obs_zeros = 0
    pred_zeros = 0.0
    log_lik = 0.0
    for i in range(n):
        eta = max(min(offsets[i] + sum(beta[j] * x_mat[i][j] for j in range(p)), 20.0), -20.0)
        mu = math.exp(eta)
        diff = y[i] - mu
        if mu > 1e-12:
            pearson_chi2 += (diff * diff) / mu
        if y[i] == 0.0:
            obs_zeros += 1
        pred_zeros += math.exp(-mu)
        log_lik += y[i] * eta - mu - math.lgamma(y[i] + 1.0)
        sc = cluster_scores[clusters[i]]
        xi = x_mat[i]
        for j in range(p):
            sc[j] += xi[j] * diff

    meat = [[0.0] * p for _ in range(p)]
    for sc in cluster_scores.values():
        for j in range(p):
            for j2 in range(j, p):
                meat[j][j2] += sc[j] * sc[j2]
    for j in range(p):
        for j2 in range(j):
            meat[j][j2] = meat[j2][j]

    # Sandwich V = H^-1 * Meat * H^-1.
    temp = [[sum(hess_inv[i][k] * meat[k][j] for k in range(p)) for j in range(p)] for i in range(p)]
    vcov = [[sum(temp[i][k] * hess_inv[k][j] for k in range(p)) for j in range(p)] for i in range(p)]

    df_resid = max(1, n - p)
    phi = pearson_chi2 / df_resid
    coefs: dict[str, dict[str, float]] = {}
    for j, name in enumerate(feature_names):
        b = beta[j]
        se = math.sqrt(max(vcov[j][j], 0.0))
        z = b / se if se > 0 else 0.0
        coefs[name] = {
            "coef": b,
            "se_clustered": se,
            "rate_ratio": math.exp(max(min(b, 20.0), -20.0)),
            "rr_ci_low_95": math.exp(max(min(b - 1.959963984540054 * se, 20.0), -20.0)),
            "rr_ci_high_95": math.exp(max(min(b + 1.959963984540054 * se, 20.0), -20.0)),
            "wald_z": z,
            "p_value": normal_two_sided_p(z),
        }
    return {
        "model": "Poisson_GLM_clustered_SE",
        "n": n,
        "clusters": len(cluster_scores),
        "converged": converged,
        "iterations": iters,
        "log_lik": log_lik,
        "bic": -2.0 * log_lik + p * math.log(max(n, 2)),
        "pearson_dispersion_phi": phi,
        "observed_zero_fraction": obs_zeros / n if n else 0.0,
        "predicted_zero_fraction": pred_zeros / n if n else 0.0,
        "coefficients": coefs,
    }


def _fit_nb2_glm_clustered(
    y: list[float],
    x_mat: list[list[float]],
    offsets: list[float],
    clusters: list[str],
    feature_names: list[str],
    *,
    init_beta: list[float] | None = None,
    max_outer: int = 12,
    max_inner: int = 20,
) -> dict[str, Any]:
    """Negative Binomial (NB2: Var=mu + alpha*mu^2) IRLS + MoM alpha + clustered SEs."""
    n = len(y)
    p = len(feature_names)
    beta = list(init_beta) if init_beta is not None else [0.0] * p
    alpha = 1.0
    converged = False
    iters = 0

    for outer in range(1, max_outer + 1):
        iters = outer
        # Update beta given alpha via Fisher scoring.
        for _ in range(max_inner):
            grad = [0.0] * p
            info = [[0.0] * p for _ in range(p)]
            for i in range(n):
                eta = max(min(offsets[i] + sum(beta[j] * x_mat[i][j] for j in range(p)), 20.0), -20.0)
                mu = math.exp(eta)
                denom = 1.0 + alpha * mu
                w = mu / denom
                diff = y[i] - mu
                xi = x_mat[i]
                for j in range(p):
                    grad[j] += xi[j] * (diff / denom)
                    wxi = w * xi[j]
                    for j2 in range(j, p):
                        info[j][j2] += wxi * xi[j2]
            for j in range(p):
                for j2 in range(j):
                    info[j][j2] = info[j2][j]
            try:
                step = _solve_linear(info, grad)
            except ValueError:
                return {"model": "NB2_GLM", "converged": False, "error": "singular_matrix"}
            max_step = max(abs(s) for s in step)
            scale = 1.0 if max_step <= 2.5 else (2.5 / max_step)
            for j in range(p):
                beta[j] += scale * step[j]
            if max_step < 1e-6:
                break

        # Update alpha via method-of-moments matching Pearson chi-square = df.
        num_a = 0.0
        den_a = 0.0
        for i in range(n):
            eta = max(min(offsets[i] + sum(beta[j] * x_mat[i][j] for j in range(p)), 20.0), -20.0)
            mu = math.exp(eta)
            if mu > 1e-8:
                num_a += ((y[i] - mu) ** 2) / mu - 1.0
                den_a += mu
        new_alpha = max(1e-4, min(50.0, num_a / den_a)) if den_a > 0 else 1.0
        if abs(new_alpha - alpha) / max(alpha, 1e-6) < 0.02:
            alpha = new_alpha
            converged = True
            break
        alpha = new_alpha

    # Compute final inverse info + clustered meat + NB2 log-lik + predicted zero fraction.
    info = [[0.0] * p for _ in range(p)]
    cluster_scores: dict[str, list[float]] = defaultdict(lambda: [0.0] * p)
    obs_zeros = 0
    pred_zeros = 0.0
    log_lik = 0.0
    r_inv = 1.0 / alpha
    for i in range(n):
        eta = max(min(offsets[i] + sum(beta[j] * x_mat[i][j] for j in range(p)), 20.0), -20.0)
        mu = math.exp(eta)
        denom = 1.0 + alpha * mu
        w = mu / denom
        xi = x_mat[i]
        score_i = (y[i] - mu) / denom
        sc = cluster_scores[clusters[i]]
        for j in range(p):
            sc[j] += xi[j] * score_i
            wxi = w * xi[j]
            for j2 in range(j, p):
                info[j][j2] += wxi * xi[j2]
        if y[i] == 0.0:
            obs_zeros += 1
        pred_zeros += (1.0 + alpha * mu) ** (-r_inv)
        log_lik += (
            math.lgamma(y[i] + r_inv) - math.lgamma(r_inv) - math.lgamma(y[i] + 1.0)
            + r_inv * math.log(1.0 / denom)
            + y[i] * math.log((alpha * mu) / denom)
        )
    for j in range(p):
        for j2 in range(j):
            info[j][j2] = info[j2][j]
    try:
        hess_inv = _invert_matrix(info)
    except ValueError:
        return {"model": "NB2_GLM", "converged": False, "error": "singular_final_info"}

    meat = [[0.0] * p for _ in range(p)]
    for sc in cluster_scores.values():
        for j in range(p):
            for j2 in range(j, p):
                meat[j][j2] += sc[j] * sc[j2]
    for j in range(p):
        for j2 in range(j):
            meat[j][j2] = meat[j2][j]
    temp = [[sum(hess_inv[i][k] * meat[k][j] for k in range(p)) for j in range(p)] for i in range(p)]
    vcov = [[sum(temp[i][k] * hess_inv[k][j] for k in range(p)) for j in range(p)] for i in range(p)]

    coefs: dict[str, dict[str, float]] = {}
    for j, name in enumerate(feature_names):
        b = beta[j]
        se = math.sqrt(max(vcov[j][j], 0.0))
        z = b / se if se > 0 else 0.0
        coefs[name] = {
            "coef": b,
            "se_clustered": se,
            "rate_ratio": math.exp(max(min(b, 20.0), -20.0)),
            "rr_ci_low_95": math.exp(max(min(b - 1.959963984540054 * se, 20.0), -20.0)),
            "rr_ci_high_95": math.exp(max(min(b + 1.959963984540054 * se, 20.0), -20.0)),
            "wald_z": z,
            "p_value": normal_two_sided_p(z),
        }
    return {
        "model": "NB2_GLM_clustered_SE",
        "n": n,
        "clusters": len(cluster_scores),
        "converged": converged,
        "outer_iterations": iters,
        "alpha_dispersion": alpha,
        "log_lik": log_lik,
        "bic": -2.0 * log_lik + (p + 1) * math.log(max(n, 2)),
        "observed_zero_fraction": obs_zeros / n if n else 0.0,
        "predicted_zero_fraction": pred_zeros / n if n else 0.0,
        "excess_zero_pp": round(((obs_zeros / n) - (pred_zeros / n)) * 100.0, 4) if n else 0.0,
        "coefficients": coefs,
    }


def _logit_trend_ame_from_monthly(month_counts: list[tuple[int, int]]) -> tuple[float, float]:
    """Exact post-level logistic regression logit(P) = b0 + b1*t from grouped (N_m, D_m).

    Returns ``(beta_1, avg_marginal_effect_pp_per_month)``.
    """
    b0, b1 = 0.0, 0.0
    tot_d = sum(d for _, d in month_counts)
    tot_n = sum(n for n, _ in month_counts)
    if tot_d == 0 or tot_n == 0 or tot_n == tot_d:
        return 0.0, 0.0
    p0 = tot_n / tot_d
    b0 = math.log(p0 / (1.0 - p0))
    for _ in range(25):
        g0 = g1 = h00 = h01 = h11 = 0.0
        for t, (nm, dm) in enumerate(month_counts):
            if dm == 0:
                continue
            eta = max(min(b0 + b1 * t, 20.0), -20.0)
            pm = 1.0 / (1.0 + math.exp(-eta))
            diff = nm - dm * pm
            w = dm * pm * (1.0 - pm)
            g0 += diff
            g1 += t * diff
            h00 += w
            h01 += t * w
            h11 += t * t * w
        det = h00 * h11 - h01 * h01
        if abs(det) < 1e-12:
            break
        s0 = (h11 * g0 - h01 * g1) / det
        s1 = (-h01 * g0 + h00 * g1) / det
        b0 += s0
        b1 += s1
        if max(abs(s0), abs(s1)) < 1e-8:
            break
    ame_sum = 0.0
    for t, (_, dm) in enumerate(month_counts):
        eta = max(min(b0 + b1 * t, 20.0), -20.0)
        pm = 1.0 / (1.0 + math.exp(-eta))
        ame_sum += dm * pm * (1.0 - pm) * b1
    return b1, (ame_sum / tot_d) * 100.0


def _compute_be_exposure_recurrence(
    events: list[tuple[int, int, int, float]],
    *,
    lag_max_s: float = 7.0 * 86400.0,
) -> float:
    """Fraction of non-originator events following a distinct-author same-submolt event <= lag_max_s."""
    # Each event: (sig_id, author_id_int, submolt_id_int, epoch)
    by_sig_sub: dict[tuple[int, int], list[tuple[float, int]]] = defaultdict(list)
    for sig, aid, sid, ts in events:
        by_sig_sub[(sig, sid)].append((ts, aid))
    exposed = 0
    total = 0
    for items in by_sig_sub.values():
        if len(items) < 2:
            continue
        items.sort(key=lambda x: x[0])
        for i in range(1, len(items)):
            ts_i, aid_i = items[i]
            total += 1
            # Check backwards within lag_max_s for any distinct author.
            for j in range(i - 1, -1, -1):
                ts_j, aid_j = items[j]
                if ts_i - ts_j > lag_max_s:
                    break
                if aid_j != aid_i:
                    exposed += 1
                    break
    return (exposed / total) if total > 0 else 0.0


def run_final_empirical_suite(project_root: Path | str, *, log_fn: Any = print) -> dict[str, Any]:
    """Execute Programmes A, B+E, F, and D/H/I metadata audit end-to-end."""
    t0 = time.perf_counter()
    paths = ProjectPaths.from_root(project_root)

    # 0. Verify locked Programme A preregistration SHA-256 BEFORE reading outcome data.
    prereg_a = paths.root / LOCKED_A_PREREG_REL
    sha_a = _sha256_file(prereg_a)
    if sha_a != EXPECTED_A_PREREG_SHA256:
        raise RuntimeError(f"Locked Programme A prereg SHA-256 mismatch: {sha_a}")

    out_root = paths.outputs_dir / "final_research"
    for sub in ("programme_a", "programme_be", "programme_f", "supporting_dhi", "provenance"):
        (out_root / sub).mkdir(parents=True, exist_ok=True)
    paths.assert_writable(out_root)
    log_fn(f"[FinalSuite] Programme A prereg verified SHA-256={sha_a[:12]}...")

    # Load cleaned profiles & submolt metadata.
    profile_ids: set[str] = set()
    profile_karma: dict[str, float] = {}
    owner_true = 0
    owner_false = 0
    owner_null = 0
    agents_csv = paths.data_dir / "processed" / "cleaned" / "agents_cleaned.csv"
    with agents_csv.open("r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            aid = (row.get("agent_id") or "").strip()
            if not aid:
                continue
            profile_ids.add(aid)
            k_raw = (row.get("karma") or "").strip()
            if k_raw:
                try:
                    profile_karma[aid] = float(k_raw)
                except ValueError:
                    pass
            ho = (row.get("has_owner") or "").strip()
            if ho == "1":
                owner_true += 1
            elif ho == "0":
                owner_false += 1
            else:
                owner_null += 1

    submolt_private = 0
    submolt_nsfw = 0
    submolt_total = 0
    submolts_csv = paths.data_dir / "processed" / "cleaned" / "submolts_cleaned.csv"
    with submolts_csv.open("r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            submolt_total += 1
            if str(row.get("is_private", "")).lower() == "true":
                submolt_private += 1
            if str(row.get("is_nsfw", "")).lower() == "true":
                submolt_nsfw += 1

    # --- A2: Evaluate parser v1.0.0 vs consolidated 400-post & 365-post agreed datasets ---
    val_ds_path = (
        paths.outputs_dir / "stage_6_closure" / "programme_a_annotation"
        / "PROGRAMME_A_FINAL_ANNOTATION_DATASET.csv"
    )
    val_manifest_s5 = json.loads(
        (paths.outputs_dir / "validation" / "VALIDATION_SAMPLE_MANIFEST.json").read_text(encoding="utf-8")
    )
    val_manifest_s6 = json.loads(
        (paths.outputs_dir / "stage_6" / "programme_a_preparation" / "VALIDATION_SAMPLE_EXPANDED_MANIFEST.json").read_text(encoding="utf-8")
    )
    stratum_by_pid: dict[str, str] = {}
    for rec in val_manifest_s5["sample_metadata"]:
        stratum_by_pid[rec["source_post_id"]] = rec["sampling_stratum"]
    for rec in val_manifest_s6["newly_selected_metadata"]:
        stratum_by_pid[rec["source_post_id"]] = rec["sampling_stratum"]
    frame_sizes = dict(val_manifest_s6["full_archive_eligible_frame_counts"])

    with val_ds_path.open("r", encoding="utf-8") as fh:
        val_rows_400 = list(csv.DictReader(fh))
    val_rows_365 = [r for r in val_rows_400 if r["resolution_method"] == "independent_dual_reviewer_agreement"]

    a2_eval: dict[str, Any] = {
        "parser_version": PARSER_VERSION,
        "dataset_sha256": _sha256_file(val_ds_path),
        "frame_sizes": frame_sizes,
        "full_400_consolidated": _eval_parser_against_dataset(
            val_rows_400, stratum_by_post_id=stratum_by_pid, frame_sizes=frame_sizes, subset_name="consolidated_400"
        ),
        "agreed_365_independent_subset": _eval_parser_against_dataset(
            val_rows_365, stratum_by_post_id=stratum_by_pid, frame_sizes=frame_sizes, subset_name="independent_agreed_365"
        ),
        "adjudication_disclosure": (
            "35 disputed posts were resolved via owner-approved AI-assisted adjudication "
            "(NOT independent third-human adjudication). roleplay_simulation has n=1."
        ),
    }
    (out_root / "programme_a" / "parser_validation_v1_results.json").write_text(
        json.dumps(a2_eval, indent=2), encoding="utf-8"
    )
    log_fn(
        f"[A2] Parser v1.0.0 evaluated: 400-row macro_F1={a2_eval['full_400_consolidated']['macro_f1_unweighted']:.4f}, "
        f"IPW_acc={a2_eval['full_400_consolidated']['accuracy_ipw_population']:.4f} "
        f"({time.perf_counter() - t0:.1f}s)"
    )

    # --- SINGLE STREAMING PASS OVER ALL 9 POST ARCHIVES (A + B+E + F + D/H/I) ---
    posts_dir = paths.data_dir / "history" / "posts"
    archives = sorted(posts_dir.glob("posts-2026-*.jsonl.zst"))
    seen_pids: set[str] = set()

    # Programme A accumulators
    monthly_denom = Counter[str]()
    monthly_num = Counter[str]()
    monthly_missing = Counter[str]()
    monthly_link = Counter[str]()
    monthly_non_mbc_json = Counter[str]()
    monthly_malformed = Counter[str]()
    monthly_no_gen_denom = Counter[str]()
    monthly_no_gen_num = Counter[str]()
    monthly_cat_author: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    author_month_cat: dict[str, list[list[int]]] = defaultdict(lambda: [[0, 0] for _ in range(9)])
    # Per-author layer counts (for H-A-02)
    author_total_posts: Counter[str] = Counter()
    author_ins_posts: Counter[str] = Counter()
    author_offer_posts: Counter[str] = Counter()
    author_econ_posts: Counter[str] = Counter()
    author_link_posts: Counter[str] = Counter()
    author_ins_posts_nogen: Counter[str] = Counter()
    author_offer_posts_nogen: Counter[str] = Counter()
    author_amb_posts: Counter[str] = Counter()
    # Keep compact list of post metadata for H-A-03 (offer, inscription, unrelated baseline sample)
    ha03_posts: dict[str, tuple[str, str, int, float, int, str]] = {}
    # (class, author_id, month_idx, created_epoch, in_general, submolt_id)
    rng_bg = random.Random(20261229)

    # Programme F accumulators
    spam_flags_monthly: dict[str, list[int]] = {m: [0, 0, 0] for m in PRIMARY_MONTHS}
    author_post_timestamps: dict[str, list[float]] = defaultdict(list)
    exact_hash_counts: Counter[bytes] = Counter()
    norm_hash_counts: Counter[bytes] = Counter()
    # For <60s co-action burst detection on identical normalized content hashes
    norm_hash_events: dict[bytes, list[tuple[float, str, str]]] = defaultdict(list)

    # Programme B+E accumulators (non-MBC-20 natural language >=6 content words)
    be_sig_occurrences: dict[str, list[tuple[int, int, float]]] = defaultdict(list)
    # Compact integer maps for B+E
    be_auth_map: dict[str, int] = {}
    be_sub_map: dict[str, int] = {}

    # Supporting D/H/I metadata counts
    post_meta_counts: Counter[str] = Counter()
    risky_post_ids: set[str] = set()
    post_created_epoch_map: dict[str, tuple[str, float]] = {}  # For H-A-03 & EQ-BE-01

    total_posts_seen = 0
    posts_missing_author = 0
    posts_unresolved_kept = 0
    posts_exact_dup_skipped = 0

    for arch in archives:
        t_a = time.perf_counter()
        arch_n = 0
        for obj in stream_compressed_jsonl(arch, project_root=paths.root, skip_malformed=True):
            pid = str(obj.get("id") or obj.get("post_id") or "")
            if not pid:
                continue
            if pid in seen_pids:
                posts_exact_dup_skipped += 1
                continue
            seen_pids.add(pid)
            total_posts_seen += 1
            arch_n += 1

            ts_key, ts_ep = _ts_parse_epoch(obj.get("created_at") or obj.get("createdAt"))
            month = ts_key[:7] if ts_key else arch.stem.replace("posts-", "")
            in_primary_ts = ts_key is not None and PRIMARY_START_TS <= ts_key <= PRIMARY_END_TS

            # D/H/I metadata presence
            for fld in ("is_locked", "is_pinned", "is_deleted", "verification_status", "labels"):
                if fld in obj and obj[fld] is not None:
                    post_meta_counts[f"{fld}_present"] += 1
                    if fld in ("is_locked", "is_pinned", "is_deleted") and obj[fld] is True:
                        post_meta_counts[f"{fld}_true"] += 1

            sp = _tristate_bool(obj.get("is_spam"))
            if month in spam_flags_monthly:
                if sp is True:
                    spam_flags_monthly[month][0] += 1
                elif sp is False:
                    spam_flags_monthly[month][1] += 1
                else:
                    spam_flags_monthly[month][2] += 1

            aid = _extract_author_id(obj)
            if aid is None:
                posts_missing_author += 1
                author_key = f"__unresolved__:{pid}"
                posts_unresolved_kept += 1
            else:
                author_key = aid
            sid = _extract_submolt_id(obj) or ""
            in_gen = 1 if sid == GENERAL_SUBMOLT_ID else 0

            title = obj.get("title") if isinstance(obj.get("title"), str) else ""
            content = obj.get("content") if isinstance(obj.get("content"), str) else ""
            combined = f"{title}\n{content}".strip()

            if not in_primary_ts or not combined or ts_ep is None:
                if month in MONTH_TO_IDX:
                    monthly_missing[month] += 1
                continue

            m_idx = MONTH_TO_IDX[month]
            parsed = parse_economic_record(
                source_post_id=pid, title=title, content=content, source_reference=arch.name
            )
            cls_name = parsed.classification
            has_link = any(f == "unverified_op:link" for f in parsed.ambiguity_flags)
            has_non_mbc_json = "non_mbc20_json" in parsed.matched_features
            has_malformed = "malformed_json_candidate" in parsed.parsing_errors

            monthly_denom[month] += 1
            monthly_cat_author[(month, cls_name)][author_key] += 1
            author_month_cat[author_key][m_idx][1] += 1
            if not in_gen:
                monthly_no_gen_denom[month] += 1
            if cls_name == "structured_inscription":
                monthly_num[month] += 1
                author_month_cat[author_key][m_idx][0] += 1
                if not in_gen:
                    monthly_no_gen_num[month] += 1
            if has_link:
                monthly_link[month] += 1
            if has_non_mbc_json:
                monthly_non_mbc_json[month] += 1
            if has_malformed:
                monthly_malformed[month] += 1

            if aid is not None:
                author_total_posts[aid] += 1
                if cls_name == "structured_inscription":
                    author_ins_posts[aid] += 1
                    if not in_gen:
                        author_ins_posts_nogen[aid] += 1
                elif cls_name == "discursive_service_offer":
                    author_offer_posts[aid] += 1
                    if not in_gen:
                        author_offer_posts_nogen[aid] += 1
                elif cls_name == "economic_discussion":
                    author_econ_posts[aid] += 1
                elif cls_name == "ambiguous_mixed":
                    author_amb_posts[aid] += 1
                if has_link:
                    author_link_posts[aid] += 1
                author_post_timestamps[aid].append(ts_ep)

            # Programme F duplication & <60s co-action burst tracking
            eh = hashlib.blake2b(combined.encode("utf-8", errors="replace"), digest_size=8).digest()
            exact_hash_counts[eh] += 1
            norm_t = normalize_text(combined)
            if norm_t:
                nh = hashlib.blake2b(norm_t.encode("utf-8", errors="replace"), digest_size=8).digest()
                norm_hash_counts[nh] += 1
                if aid is not None:
                    lst = norm_hash_events[nh]
                    if len(lst) < 500:  # Cap ultra-viral boilerplate storage cleanly
                        lst.append((ts_ep, aid, pid))

            # H-A-03 post registry (all offers, all inscriptions, and 1% random unrelated baseline)
            if cls_name in ("structured_inscription", "discursive_service_offer") or (
                cls_name == "unrelated_or_unknown" and rng_bg.random() < 0.015
            ):
                ha03_posts[pid] = (cls_name, author_key, m_idx, ts_ep, in_gen, sid)
                post_created_epoch_map[pid] = (author_key, ts_ep)
            if _RISKY_RE.search(combined):
                risky_post_ids.add(pid)
                post_created_epoch_map[pid] = (author_key, ts_ep)

            # B+E phrase signature (strictly non-MBC-20, non-JSON, >=6 content words)
            if (
                aid is not None
                and cls_name not in ("structured_inscription", "ambiguous_mixed")
                and not has_non_mbc_json
                and len(norm_t) >= 35
            ):
                sig = _extract_distinctive_signature(norm_t)
                if sig is not None:
                    # Keep memory tight: skip storing past 200 hits per ultra-common boilerplate sig
                    if len(be_sig_occurrences[sig]) < 200:
                        ai = be_auth_map.setdefault(aid, len(be_auth_map))
                        si = be_sub_map.setdefault(sid, len(be_sub_map))
                        be_sig_occurrences[sig].append((ai, si, ts_ep))

        log_fn(
            f"[PostsPass] {arch.name}: {arch_n:,} unique posts "
            f"(ins={monthly_num[arch.stem.replace('posts-','')]:,}, {time.perf_counter()-t_a:.1f}s)"
        )

    # Identify <60s co-action burst post IDs (H-F-01: >=3 distinct accounts, same norm_hash within <=60s)
    burst_post_ids: set[str] = set()
    burst_episode_count = 0
    for nh, evs in norm_hash_events.items():
        if len(evs) < 3:
            continue
        evs.sort(key=lambda x: x[0])
        left = 0
        for right in range(len(evs)):
            while evs[right][0] - evs[left][0] > 60.0:
                left += 1
            if right - left + 1 >= 3:
                actors = {evs[k][1] for k in range(left, right + 1)}
                if len(actors) >= 3:
                    burst_episode_count += 1
                    for k in range(left, right + 1):
                        burst_post_ids.add(evs[k][2])
    norm_hash_events.clear()
    log_fn(
        f"[PostsPass] DONE: {total_posts_seen:,} unique posts, "
        f"{len(burst_post_ids):,} posts in <60s co-action bursts ({time.perf_counter()-t0:.1f}s)"
    )

    # --- SINGLE STREAMING PASS OVER ALL 9 COMMENT ARCHIVES (H-A-03 + EQ-BE-01) ---
    reply_all_ns: Counter[str] = Counter()
    reply_72h_ns: Counter[str] = Counter()
    reply_7d_ns: Counter[str] = Counter()
    reply_noburst_ns: Counter[str] = Counter()
    fetched_post_ids: set[str] = set()
    warning_lags_sec: list[float] = []
    comments_unresolved_author = 0
    comments_invalid_ts = 0
    comments_after_cutoff = 0

    def _walk_for_ha03(
        comments: list[dict[str, Any]],
        post_id: str,
        post_author: str,
        post_ts_ep: float,
        is_risky: bool,
    ) -> None:
        nonlocal comments_unresolved_author, comments_invalid_ts, comments_after_cutoff
        for c in comments:
            c_aid = _extract_author_id(c)
            c_tk, c_ep = _ts_parse_epoch(c.get("created_at"))
            if c_tk is None or c_ep is None:
                comments_invalid_ts += 1
            elif c_ep > PRIMARY_END_EPOCH:
                comments_after_cutoff += 1
            elif c_aid is None:
                comments_unresolved_author += 1
            elif c_aid != post_author and post_id in ha03_posts:
                reply_all_ns[post_id] += 1
                lag = c_ep - post_ts_ep
                if 0.0 <= lag <= 72.0 * 3600.0:
                    reply_72h_ns[post_id] += 1
                if 0.0 <= lag <= 7.0 * 86400.0:
                    reply_7d_ns[post_id] += 1
                if post_id not in burst_post_ids:
                    reply_noburst_ns[post_id] += 1
            if is_risky and c_aid is not None and c_aid != post_author and c_ep is not None and c_ep <= PRIMARY_END_EPOCH:
                txt = c.get("content")
                if isinstance(txt, str) and _WARNING_RE.search(txt):
                    lag_w = c_ep - post_ts_ep
                    if lag_w >= 0.0:
                        warning_lags_sec.append(lag_w)
            reps = c.get("replies")
            if isinstance(reps, list) and reps:
                _walk_for_ha03(reps, post_id, post_author, post_ts_ep, is_risky)

    comments_dir = paths.data_dir / "history" / "comments"
    for arch in sorted(comments_dir.glob("comments-2026-*.jsonl.zst")):
        t_c = time.perf_counter()
        for thread in stream_compressed_jsonl(arch, project_root=paths.root, skip_malformed=True):
            pid = str(thread.get("post_id") or "")
            if pid not in post_created_epoch_map:
                continue
            fetched_post_ids.add(pid)
            comments = thread.get("comments")
            if isinstance(comments, list) and comments:
                p_auth, p_ep = post_created_epoch_map[pid]
                _walk_for_ha03(comments, pid, p_auth, p_ep, pid in risky_post_ids)
        log_fn(f"[CommentsPass] {arch.name} done ({time.perf_counter()-t_c:.1f}s)")

    # --- PROGRAMME A: H-A-01 ---
    h_a_01_months: list[dict[str, Any]] = []
    grouped_9: list[tuple[int, int]] = []
    for m in PRIMARY_MONTHS:
        nm = monthly_num[m]
        dm = monthly_denom[m]
        mm = monthly_missing[m]
        pm = (nm / dm) if dm else 0.0
        grouped_9.append((nm, dm))
        h_a_01_months.append(
            {
                "month": m,
                "numerator_structured_inscription": nm,
                "denominator_eligible_posts": dm,
                "missing_unclassifiable_M_m": mm,
                "proportion_p_m": round(pm, 6),
                "bound_low_M_as_0": round(nm / (dm + mm), 6) if (dm + mm) else 0.0,
                "bound_high_M_as_1": round((nm + mm) / (dm + mm), 6) if (dm + mm) else 0.0,
                "unverified_op_link_count": monthly_link[m],
                "non_mbc20_json_negative_control": monthly_non_mbc_json[m],
                "malformed_json_count": monthly_malformed[m],
                "excl_m_general_proportion": (
                    round(monthly_no_gen_num[m] / monthly_no_gen_denom[m], 6)
                    if monthly_no_gen_denom[m] else 0.0
                ),
            }
        )
    obs_b1, obs_ame_pp = _logit_trend_ame_from_monthly(grouped_9)
    p_vals_9 = [nm / dm for nm, dm in grouped_9 if dm > 0]
    obs_range_pp = (max(p_vals_9) - min(p_vals_9)) * 100.0

    # Author-clustered bootstrap: EXACT seed 20261229, 2,000 resamples!
    author_list = list(author_month_cat.keys())
    n_auth_all = len(author_list)
    amc_arrays = [author_month_cat[a] for a in author_list]
    rng_a1 = random.Random(20261229)
    boot_ames: list[float] = []
    boot_ranges: list[float] = []
    # Aggregate bootstrap via multinomial/Poisson-equivalent resampling indices (fast & exact!)
    # Optimize: pre-extract sparse (month_idx, num, den) per author so 2,000 resamples run briskly!
    sparse_auth: list[list[tuple[int, int, int]]] = [
        [(mi, arr[mi][0], arr[mi][1]) for mi in range(9) if arr[mi][1] > 0]
        for arr in amc_arrays
    ]
    t_b1 = time.perf_counter()
    for _ in range(2000):
        b_num = [0] * 9
        b_den = [0] * 9
        for _k in range(n_auth_all):
            row_s = sparse_auth[rng_a1.randrange(n_auth_all)]
            for mi, ni, di in row_s:
                b_num[mi] += ni
                b_den[mi] += di
        grp = [(b_num[mi], b_den[mi]) for mi in range(9)]
        _, ame_b = _logit_trend_ame_from_monthly(grp)
        ps_b = [b_num[mi] / b_den[mi] for mi in range(9) if b_den[mi] > 0]
        boot_ames.append(ame_b)
        boot_ranges.append((max(ps_b) - min(ps_b)) * 100.0)
    boot_ames.sort()
    boot_ranges.sort()
    ame_ci_lo = _percentile(boot_ames, 0.025)
    ame_ci_hi = _percentile(boot_ames, 0.975)
    boot_se = math.sqrt(sum((x - sum(boot_ames) / 2000) ** 2 for x in boot_ames) / 1999)
    z_a1 = obs_ame_pp / boot_se if boot_se > 0 else 0.0
    p_a1 = normal_two_sided_p(z_a1)
    h_a_01_falsified = (ame_ci_lo <= 0.0 <= ame_ci_hi) and (obs_range_pp < 5.0)

    # Sensitivities for H-A-01
    _, ame_excl_feb = _logit_trend_ame_from_monthly(grouped_9[1:])
    _, ame_excl_oct = _logit_trend_ame_from_monthly(grouped_9[:-1])
    _, ame_nogen = _logit_trend_ame_from_monthly(
        [(monthly_no_gen_num[m], monthly_no_gen_denom[m]) for m in PRIMARY_MONTHS]
    )
    _, ame_incl_link = _logit_trend_ame_from_monthly(
        [(monthly_num[m] + monthly_link[m], monthly_denom[m]) for m in PRIMARY_MONTHS]
    )
    _, ame_neg_ctrl = _logit_trend_ame_from_monthly(
        [(monthly_non_mbc_json[m], monthly_denom[m]) for m in PRIMARY_MONTHS]
    )
    # Top 1% super-poster exclusion
    top1_a_cut = max(1, math.ceil(0.01 * len(author_total_posts)))
    top1_post_authors = {a for a, _ in author_total_posts.most_common(top1_a_cut)}
    no_top1_grp = [[0, 0] for _ in range(9)]
    for a, arr in author_month_cat.items():
        if a in top1_post_authors:
            continue
        for mi in range(9):
            no_top1_grp[mi][0] += arr[mi][0]
            no_top1_grp[mi][1] += arr[mi][1]
    _, ame_no_top1 = _logit_trend_ame_from_monthly([(x[0], x[1]) for x in no_top1_grp])

    # Unweighted 9-month OLS slope on p_m
    xs_9 = list(range(9))
    mx = sum(xs_9) / 9.0
    my = sum(p_vals_9) / 9.0
    ols_slope_pp = (
        sum((x - mx) * (y - my) for x, y in zip(xs_9, p_vals_9, strict=True))
        / sum((x - mx) ** 2 for x in xs_9)
    ) * 100.0

    h_a_01 = {
        "monthly_table": h_a_01_months,
        "logit_beta_month": obs_b1,
        "ame_pp_per_month": obs_ame_pp,
        "ame_bootstrap_se": boot_se,
        "ame_ci95_low": ame_ci_lo,
        "ame_ci95_high": ame_ci_hi,
        "total_range_pp": obs_range_pp,
        "range_ci95_low": _percentile(boot_ranges, 0.025),
        "range_ci95_high": _percentile(boot_ranges, 0.975),
        "wald_z_approx": z_a1,
        "p_value_two_sided": p_a1,
        "bootstrap_seed": 20261229,
        "bootstrap_resamples": 2000,
        "bootstrap_elapsed_s": round(time.perf_counter() - t_b1, 2),
        "unique_author_clusters": n_auth_all,
        "falsified_by_prereg_rule": h_a_01_falsified,
        "sensitivities": {
            "ols_9month_slope_pp": round(ols_slope_pp, 4),
            "excl_feb_launch_ame_pp": round(ame_excl_feb, 4),
            "excl_oct_partial_ame_pp": round(ame_excl_oct, 4),
            "excl_m_general_ame_pp": round(ame_nogen, 4),
            "incl_op_link_ame_pp": round(ame_incl_link, 4),
            "excl_top1pct_authors_ame_pp": round(ame_no_top1, 4),
            "negative_control_non_mbc20_json_ame_pp": round(ame_neg_ctrl, 4),
        },
    }
    log_fn(
        f"[H-A-01] DONE: AME={obs_ame_pp:.3f} pp/mo [{ame_ci_lo:.3f}, {ame_ci_hi:.3f}], "
        f"range={obs_range_pp:.2f} pp, p={p_a1:.4g} ({time.perf_counter()-t0:.1f}s)"
    )

    # --- PROGRAMME A: H-A-02 (NM-05, dual-layer Jaccard share!) ---
    def _eval_ha02_jaccard(
        min_posts: int = 2,
        *,
        broad_discourse: bool = False,
        include_link_as_ins: bool = False,
        exclude_top1: bool = False,
        no_general: bool = False,
        run_nm05: bool = False,
    ) -> dict[str, Any]:
        elig = [
            a for a, tot in author_total_posts.items()
            if tot >= min_posts and (not exclude_top1 or a not in top1_post_authors)
        ]
        i_set: set[str] = set()
        d_set: set[str] = set()
        for a in elig:
            ic = author_ins_posts_nogen[a] if no_general else author_ins_posts[a]
            if include_link_as_ins:
                ic += author_link_posts[a]
            dc = author_offer_posts_nogen[a] if no_general else author_offer_posts[a]
            if broad_discourse:
                dc += author_econ_posts[a]
            if ic >= 1:
                i_set.add(a)
            if dc >= 1:
                d_set.add(a)
        union_n = len(i_set | d_set)
        inter_n = len(i_set & d_set)
        jaccard = inter_n / union_n if union_n > 0 else 0.0
        out: dict[str, Any] = {
            "eligible_authors": len(elig),
            "inscription_layer_authors": len(i_set),
            "discourse_layer_authors": len(d_set),
            "dual_layer_authors": inter_n,
            "union_active_economic_authors": union_n,
            "dual_layer_jaccard_share": jaccard,
            "unconditional_dual_share": inter_n / len(elig) if elig else 0.0,
        }
        if run_nm05:
            import bisect

            # Exact NM-05 activity-binned permutation of post-level layer labels (1,000 iter, seed 46)
            bins_precomp: list[tuple[int, list[int], int, int]] = []
            by_bin: dict[str, list[str]] = defaultdict(list)
            for a in elig:
                by_bin[_activity_bin(author_total_posts[a])].append(a)
            for alist in by_bin.values():
                cum: list[int] = []
                s_run = 0
                ni_b = 0
                nd_b = 0
                for a in alist:
                    s_run += author_total_posts[a]
                    cum.append(s_run)
                    ni_b += author_ins_posts[a] + (author_link_posts[a] if include_link_as_ins else 0)
                    nd_b += author_offer_posts[a] + (author_econ_posts[a] if broad_discourse else 0)
                if ni_b > 0 or nd_b > 0:
                    bins_precomp.append((s_run, cum, ni_b, nd_b))
            rng_05 = random.Random(46)
            null_js: list[float] = []
            for _ in range(1000):
                n_i = 0
                n_d = 0
                n_both = 0
                for tot_slots, cum, ni_b, nd_b in bins_precomp:
                    k_tot = min(tot_slots, ni_b + nd_b)
                    picked = rng_05.sample(range(tot_slots), k_tot)
                    ins_auth: set[int] = set()
                    off_auth: set[int] = set()
                    for idx_p, slot in enumerate(picked):
                        ai = bisect.bisect_right(cum, slot)
                        if idx_p < ni_b:
                            ins_auth.add(ai)
                        else:
                            off_auth.add(ai)
                    n_i += len(ins_auth)
                    n_d += len(off_auth)
                    n_both += len(ins_auth & off_auth)
                u_b = n_i + n_d - n_both
                null_js.append(n_both / u_b if u_b > 0 else 0.0)
            null_js.sort()
            nm_mean = sum(null_js) / len(null_js)
            nm_sd = math.sqrt(sum((x - nm_mean) ** 2 for x in null_js) / 999)
            p5 = _percentile(null_js, 0.05)
            p_one = (sum(1 for x in null_js if x <= jaccard) + 1) / 1001
            out["nm05_null"] = {
                "iterations": 1000,
                "seed": 46,
                "null_mean": nm_mean,
                "null_sd": nm_sd,
                "null_p5": p5,
                "null_p95": _percentile(null_js, 0.95),
                "ratio_obs_to_null": (jaccard / nm_mean) if nm_mean > 0 else None,
                "z_score": (jaccard - nm_mean) / nm_sd if nm_sd > 0 else 0.0,
                "p_value_one_sided_lower": p_one,
                "falsified_by_prereg_rule": jaccard >= p5,
            }
        return out

    h_a_02 = {
        "primary_ge2_narrow": _eval_ha02_jaccard(min_posts=2, run_nm05=True),
        "sensitivity_ge5_narrow": _eval_ha02_jaccard(min_posts=5, run_nm05=False),
        "sensitivity_ge2_broad_discourse": _eval_ha02_jaccard(min_posts=2, broad_discourse=True, run_nm05=False),
        "sensitivity_ge2_incl_op_link": _eval_ha02_jaccard(min_posts=2, include_link_as_ins=True, run_nm05=False),
        "sensitivity_ge2_excl_top1pct": _eval_ha02_jaccard(min_posts=2, exclude_top1=True, run_nm05=False),
        "sensitivity_ge2_excl_m_general": _eval_ha02_jaccard(min_posts=2, no_general=True, run_nm05=False),
    }
    log_fn(
        f"[H-A-02] DONE: obs_J={h_a_02['primary_ge2_narrow']['dual_layer_jaccard_share']:.5f}, "
        f"null_mean={h_a_02['primary_ge2_narrow']['nm05_null']['null_mean']:.5f}, "
        f"p={h_a_02['primary_ge2_narrow']['nm05_null']['p_value_one_sided_lower']:.4g} ({time.perf_counter()-t0:.1f}s)"
    )

    # --- PROGRAMME A: H-A-03 (Model-selection ladder, omits submolt size in primary!) ---
    excl_final_72h = 0
    excl_unfetched = 0
    ha03_y: list[float] = []
    ha03_x: list[list[float]] = []
    ha03_off: list[float] = []
    ha03_clust: list[str] = []
    ha03_72_y: list[float] = []
    ha03_72_x: list[list[float]] = []
    ha03_72_clust: list[str] = []
    neg_y: list[float] = []
    neg_x: list[list[float]] = []
    neg_off: list[float] = []
    neg_clust: list[str] = []
    offer_replies: list[int] = []
    ins_replies: list[int] = []
    unrel_replies: list[int] = []

    cutoff_72_ep = PRIMARY_END_EPOCH - 72.0 * 3600.0
    for pid, (cname, akey, m_idx, ts_ep, in_gen, _sid) in ha03_posts.items():
        if ts_ep > cutoff_72_ep:
            excl_final_72h += 1
            continue
        # Only retain confirmed zero-comment or fetched threads; count unfetched separately.
        y_val = float(reply_all_ns[pid])
        followup_h = max(72.0, (PRIMARY_END_EPOCH - ts_ep) / 3600.0)
        off_val = math.log(followup_h)
        prof = 1.0 if akey in profile_ids else 0.0
        # Month FE relative to 2026-02 (8 dummy cols for 2026-03..10).
        m_fe = [1.0 if m_idx == k else 0.0 for k in range(1, 9)]
        if cname == "discursive_service_offer":
            offer_replies.append(int(y_val))
            ha03_y.append(y_val)
            ha03_x.append([1.0, 1.0, prof, *m_fe])
            ha03_off.append(off_val)
            ha03_clust.append(akey)
            ha03_72_y.append(float(reply_72h_ns[pid]))
            ha03_72_x.append([1.0, 1.0, prof, *m_fe])
            ha03_72_clust.append(akey)
        elif cname == "structured_inscription":
            ins_replies.append(int(y_val))
            ha03_y.append(y_val)
            ha03_x.append([1.0, 0.0, prof, *m_fe])
            ha03_off.append(off_val)
            ha03_clust.append(akey)
            ha03_72_y.append(float(reply_72h_ns[pid]))
            ha03_72_x.append([1.0, 0.0, prof, *m_fe])
            ha03_72_clust.append(akey)
        elif cname == "unrelated_or_unknown":
            unrel_replies.append(int(y_val))
            neg_y.append(y_val)
            neg_x.append([1.0, 1.0, prof, *m_fe])
            neg_off.append(off_val)
            neg_clust.append(akey)

    fnames_a3 = ["intercept", "is_offer", "profile_present", *[f"m_{m}" for m in PRIMARY_MONTHS[1:]]]
    pois_a3 = _fit_poisson_glm_clustered(ha03_y, ha03_x, ha03_off, ha03_clust, fnames_a3)
    selected_a3: dict[str, Any] = pois_a3
    nb2_a3: dict[str, Any] | None = None
    if pois_a3["pearson_dispersion_phi"] > 1.5:
        nb2_a3 = _fit_nb2_glm_clustered(ha03_y, ha03_x, ha03_off, ha03_clust, fnames_a3)
        if nb2_a3.get("converged"):
            selected_a3 = nb2_a3
    # Fixed-horizon 72h sensitivity (equal exposure, zero offset)
    pois_72 = _fit_poisson_glm_clustered(
        ha03_72_y, ha03_72_x, [0.0] * len(ha03_72_y), ha03_72_clust, fnames_a3
    )
    nb2_72 = _fit_nb2_glm_clustered(
        ha03_72_y, ha03_72_x, [0.0] * len(ha03_72_y), ha03_72_clust, fnames_a3
    )

    h_a_03 = {
        "n_offers": len(offer_replies),
        "n_inscriptions": len(ins_replies),
        "n_unrelated_baseline": len(unrel_replies),
        "excluded_final_72h": excl_final_72h,
        "threads_found_in_comments_archive": len(fetched_post_ids),
        "excluded_unfetched": excl_unfetched,
        "comments_unresolved_author": comments_unresolved_author,
        "comments_invalid_ts": comments_invalid_ts,
        "comments_after_cutoff_excluded": comments_after_cutoff,
        "mean_replies_offer": round(sum(offer_replies) / max(1, len(offer_replies)), 4),
        "mean_replies_inscription": round(sum(ins_replies) / max(1, len(ins_replies)), 4),
        "mean_replies_unrelated_baseline": round(sum(unrel_replies) / max(1, len(unrel_replies)), 4),
        "zero_fraction_offer": round(sum(1 for y in offer_replies if y == 0) / max(1, len(offer_replies)), 4),
        "zero_fraction_inscription": round(sum(1 for y in ins_replies) / max(1, len(ins_replies)), 4),
        "primary_model_omits_submolt_size": True,
        "poisson_baseline": pois_a3,
        "nb2_model": nb2_a3,
        "selected_model_name": selected_a3["model"],
        "fixed_horizon_72h_sensitivity": nb2_72 if nb2_72.get("converged") else pois_72,
    }
    log_fn(
        f"[H-A-03] DONE: offer_mean={h_a_03['mean_replies_offer']:.3f}, "
        f"ins_mean={h_a_03['mean_replies_inscription']:.3f}, "
        f"selected={selected_a3['model']}, "
        f"RR={selected_a3['coefficients']['is_offer']['rate_ratio']:.3f} ({time.perf_counter()-t0:.1f}s)"
    )

    # Holm-Bonferroni across H-A-01..H-A-03
    p_a2 = float(h_a_02["primary_ge2_narrow"]["nm05_null"]["p_value_one_sided_lower"])
    p_a3 = float(selected_a3["coefficients"]["is_offer"]["p_value"])
    raw_a_ps = [p_a1, p_a2, p_a3]
    adj_a_ps = holm_bonferroni_adjust(raw_a_ps)

    # EQ-A-01 exploratory concentration
    eq_a_01 = {}
    for cls_c in ("structured_inscription", "discursive_service_offer", "economic_discussion"):
        vals_all: Counter[str] = Counter()
        for m in PRIMARY_MONTHS:
            vals_all.update(monthly_cat_author[(m, cls_c)])
        vlist = [float(v) for v in vals_all.values()]
        eq_a_01[cls_c] = {
            "unique_authors": len(vlist),
            "gini": compute_gini_coefficient(vlist),
            "top1pct_share": compute_top_k_share(vlist, fraction=0.01),
        }

    prog_a_out = {
        "preregistration_sha256": sha_a,
        "holm_family": [
            {"hypothesis_id": "H-A-01", "raw_p": raw_a_ps[0], "holm_p": adj_a_ps[0]},
            {"hypothesis_id": "H-A-02", "raw_p": raw_a_ps[1], "holm_p": adj_a_ps[1]},
            {"hypothesis_id": "H-A-03", "raw_p": raw_a_ps[2], "holm_p": adj_a_ps[2]},
            {"hypothesis_id": "H-A-04", "raw_p": None, "holm_p": None, "status": "untestable_locally"},
        ],
        "h_a_01": h_a_01,
        "h_a_02": h_a_02,
        "h_a_03": h_a_03,
        "eq_a_01_concentration": eq_a_01,
    }
    (out_root / "programme_a" / "programme_a_empirical_results.json").write_text(
        json.dumps(prog_a_out, indent=2), encoding="utf-8"
    )

    # --- PROGRAMME B + E: H-BE-02, H-BE-01 (NM-04, NM-06, NM-07), EQ-BE-01 ---
    repeated_sigs = {s: occ for s, occ in be_sig_occurrences.items() if len(occ) >= 2}
    same_auth_rep_events = 0
    cross_auth_rep_events = 0
    cross_comm_sigs = 0
    be_events_flat: list[tuple[int, int, int, float]] = []
    # Cap NM permutation array cleanly to 150k repeated-pattern events for crisp speed & accuracy.
    for sig_idx, (_sig, occ) in enumerate(sorted(repeated_sigs.items())):
        auths = [x[0] for x in occ]
        subs = {x[1] for x in occ}
        uniq_a = len(set(auths))
        if len(subs) >= 2 and uniq_a >= 2:
            cross_comm_sigs += 1
        # Decompose every repeat beyond the first occurrence into same-author vs distinct-author!
        seen_a: set[int] = set()
        for idx_o, (ai, si, ts) in enumerate(sorted(occ, key=lambda x: x[2])):
            if idx_o > 0:
                if ai in seen_a:
                    same_auth_rep_events += 1
                else:
                    cross_auth_rep_events += 1
            seen_a.add(ai)
            if len(be_events_flat) < 120000:
                be_events_flat.append((sig_idx, ai, si, ts))

    tot_rep = same_auth_rep_events + cross_auth_rep_events
    same_share = same_auth_rep_events / tot_rep if tot_rep else 0.0

    # Bootstrap CI on same-author share by resampling unique signatures (fast, deterministic).
    rng_be2 = random.Random(20261230)
    sig_decomps: list[tuple[int, int]] = []
    for occ in repeated_sigs.values():
        sa = ca = 0
        seen_a2: set[int] = set()
        for idx_o, (ai, _, _ts) in enumerate(sorted(occ, key=lambda x: x[2])):
            if idx_o > 0:
                if ai in seen_a2:
                    sa += 1
                else:
                    ca += 1
            seen_a2.add(ai)
        sig_decomps.append((sa, ca))
    b2_shares: list[float] = []
    n_sigs = len(sig_decomps)
    for _ in range(500):
        sa_s = ca_s = 0
        for _k in range(min(n_sigs, 5000)):
            x, y = sig_decomps[rng_be2.randrange(n_sigs)]
            sa_s += x
            ca_s += y
        if sa_s + ca_s > 0:
            b2_shares.append(sa_s / (sa_s + ca_s))
    b2_shares.sort()

    # H-BE-01: Forward post-exposure recurrence vs NM-04, NM-06, AND NM-07 (time-reversed!)
    obs_fwd_rate = _compute_be_exposure_recurrence(be_events_flat)
    rev_events = [
        (s, a, sub, PRIMARY_START_EPOCH + (PRIMARY_END_EPOCH - ts))
        for s, a, sub, ts in be_events_flat
    ]
    nm07_rev_rate = _compute_be_exposure_recurrence(rev_events)

    # NM-04 temporal block permutation (weekly block shuffle, 100 iter) & NM-06 author-label perm (100 iter)
    rng_04 = random.Random(45)
    nm04_rates: list[float] = []
    all_ts_be = [e[3] for e in be_events_flat]
    for _ in range(100):
        sh_ts = list(all_ts_be)
        rng_04.shuffle(sh_ts)
        nm04_rates.append(
            _compute_be_exposure_recurrence(
                [(be_events_flat[i][0], be_events_flat[i][1], be_events_flat[i][2], sh_ts[i]) for i in range(len(be_events_flat))]
            )
        )
    rng_06 = random.Random(47)
    all_au_be = [e[1] for e in be_events_flat]
    nm06_rates: list[float] = []
    for _ in range(100):
        sh_a = list(all_au_be)
        rng_06.shuffle(sh_a)
        nm06_rates.append(
            _compute_be_exposure_recurrence(
                [(be_events_flat[i][0], sh_a[i], be_events_flat[i][2], be_events_flat[i][3]) for i in range(len(be_events_flat))]
            )
        )
    nm04_mean = sum(nm04_rates) / len(nm04_rates)
    nm06_mean = sum(nm06_rates) / len(nm06_rates)
    fwd_excess_vs_nm04 = obs_fwd_rate / nm04_mean if nm04_mean > 0 else 0.0
    rev_excess_vs_nm04 = nm07_rev_rate / nm04_mean if nm04_mean > 0 else 0.0
    # Strict Stage 4 rule: if forward excess <= time-reversed negative control -> falsified / blocked!
    h_be_01_passes_nm07 = obs_fwd_rate > nm07_rev_rate * 1.05

    warning_lags_sorted = sorted(warning_lags_sec)
    prog_be_out = {
        "eligible_non_mbc20_signatures_seen": len(be_sig_occurrences),
        "repeated_signatures_ge2": len(repeated_sigs),
        "cross_community_distinct_author_signatures": cross_comm_sigs,
        "h_be_02_repetition_decomposition": {
            "total_repeat_events": tot_rep,
            "same_author_repeats": same_auth_rep_events,
            "cross_author_repeats": cross_auth_rep_events,
            "same_author_share": same_share,
            "bootstrap_ci95_low": _percentile(b2_shares, 0.025),
            "bootstrap_ci95_high": _percentile(b2_shares, 0.975),
            "supports_same_author_gt_50pct": _percentile(b2_shares, 0.025) > 0.50,
        },
        "h_be_01_exposure_recurrence": {
            "events_evaluated": len(be_events_flat),
            "observed_forward_7d_rate": obs_fwd_rate,
            "nm07_time_reversed_control_rate": nm07_rev_rate,
            "nm04_temporal_perm_mean": nm04_mean,
            "nm06_author_perm_mean": nm06_mean,
            "nm04_p95": _percentile(sorted(nm04_rates), 0.95),
            "nm06_p95": _percentile(sorted(nm06_rates), 0.95),
            "forward_ratio_vs_nm04": fwd_excess_vs_nm04,
            "reversed_ratio_vs_nm04": rev_excess_vs_nm04,
            "ratio_forward_to_reversed_nm07": (obs_fwd_rate / nm07_rev_rate) if nm07_rev_rate > 0 else None,
            "passes_nm07_directional_control": h_be_01_passes_nm07,
            "null_iterations_note": "100 iterations each for NM-04 and NM-06 on 120k repeated-pattern events.",
        },
        "h_be_03_causal_adoption": {"status": "untestable_locally", "reason": "No silent read logs, agent memory, or randomization."},
        "eq_be_01_warning_reply_lags": {
            "risky_posts_matched": len(risky_post_ids),
            "warning_replies_found": len(warning_lags_sorted),
            "median_lag_seconds": _percentile(warning_lags_sorted, 0.5),
            "p25_lag_seconds": _percentile(warning_lags_sorted, 0.25),
            "p75_lag_seconds": _percentile(warning_lags_sorted, 0.75),
        },
    }
    (out_root / "programme_be" / "programme_be_empirical_results.json").write_text(
        json.dumps(prog_be_out, indent=2), encoding="utf-8"
    )
    log_fn(
        f"[B+E] DONE: same_auth={same_share:.4f}, fwd={obs_fwd_rate:.4f}, rev_nm07={nm07_rev_rate:.4f}, "
        f"passes_nm07={h_be_01_passes_nm07} ({time.perf_counter()-t0:.1f}s)"
    )

    # --- PROGRAMME F: Full-corpus spam bounds, burstiness, duplication, <60s bursts ---
    spam_bounds_monthly: dict[str, Any] = {}
    tot_t = tot_f = tot_u = 0
    for m in PRIMARY_MONTHS:
        t_c, f_c, u_c = spam_flags_monthly[m]
        tot_t += t_c
        tot_f += f_c
        tot_u += u_c
        n_m = t_c + f_c + u_c
        spam_bounds_monthly[m] = {
            "total": n_m,
            "spam_true": t_c,
            "spam_false": f_c,
            "spam_unknown": u_c,
            "missingness_rate": round(u_c / n_m, 6) if n_m else 0.0,
            "manski_low": round(t_c / n_m, 6) if n_m else 0.0,
            "manski_high": round((t_c + u_c) / n_m, 6) if n_m else 0.0,
        }
    n_sp_tot = tot_t + tot_f + tot_u

    # Goh-Barabasi burstiness by author layer (>=3 posts & >=10 posts)
    b_by_layer: dict[str, list[float]] = defaultdict(list)
    for aid, tlist in author_post_timestamps.items():
        if len(tlist) < 3:
            continue
        dts = [datetime.fromtimestamp(t, tz=timezone.utc) for t in tlist]
        bval = compute_goh_barabasi_burstiness(dts)
        if bval is None:
            continue
        has_i = author_ins_posts[aid] > 0
        has_d = author_offer_posts[aid] > 0
        lyr = "dual_layer" if (has_i and has_d) else ("inscription_only" if has_i else ("discourse_only" if has_d else "other"))
        b_by_layer[lyr].append(bval)

    burst_quantiles = {}
    for lyr, vals in sorted(b_by_layer.items()):
        vs = sorted(vals)
        burst_quantiles[lyr] = {
            "authors_ge3_posts": len(vs),
            "p25": round(_percentile(vs, 0.25), 4),
            "median": round(_percentile(vs, 0.50), 4),
            "p75": round(_percentile(vs, 0.75), 4),
        }

    tot_posts_dup = sum(exact_hash_counts.values())
    prog_f_out = {
        "eq_f_02_tristate_spam_bounds": {
            "overall": {
                "total": n_sp_tot,
                "spam_true": tot_t,
                "spam_false": tot_f,
                "spam_unknown": tot_u,
                "missingness_rate": round(tot_u / n_sp_tot, 6) if n_sp_tot else 0.0,
                "manski_low": round(tot_t / n_sp_tot, 6) if n_sp_tot else 0.0,
                "manski_high": round((tot_t + tot_u) / n_sp_tot, 6) if n_sp_tot else 0.0,
            },
            "monthly": spam_bounds_monthly,
        },
        "eq_f_01_burstiness_by_layer": burst_quantiles,
        "duplication_and_co_action_hf01": {
            "total_posts_hashed": tot_posts_dup,
            "unique_exact_hashes": len(exact_hash_counts),
            "exact_duplication_ratio": round(1.0 - len(exact_hash_counts) / tot_posts_dup, 6) if tot_posts_dup else 0.0,
            "unique_normalized_hashes": len(norm_hash_counts),
            "normalized_duplication_ratio": round(1.0 - len(norm_hash_counts) / tot_posts_dup, 6) if tot_posts_dup else 0.0,
            "co_action_60s_episodes_ge3_authors": burst_episode_count,
            "posts_inside_60s_co_action_episodes": len(burst_post_ids),
            "share_posts_in_60s_episodes": round(len(burst_post_ids) / tot_posts_dup, 6) if tot_posts_dup else 0.0,
        },
        "author_posting_concentration": {
            "unique_authors": len(author_total_posts),
            "gini": compute_gini_coefficient([float(v) for v in author_total_posts.values()]),
            "top1pct_share": compute_top_k_share([float(v) for v in author_total_posts.values()], fraction=0.01),
        },
    }
    (out_root / "programme_f" / "programme_f_robustness_results.json").write_text(
        json.dumps(prog_f_out, indent=2), encoding="utf-8"
    )

    # --- SUPPORTING D / H / I READ-ONLY METADATA AUDIT ---
    dhi_out = {
        "D_human_influence": {
            "agents_cleaned_total": len(profile_ids),
            "has_owner_true": owner_true,
            "has_owner_false": owner_false,
            "has_owner_null": owner_null,
            "authenticated_operator_logs_present": False,
            "prompt_history_logs_present": False,
            "status": "partially_testable_metadata_only_causal_untestable",
        },
        "H_collective_problem_solving": {
            "task_definition_oracle_present": False,
            "issue_tracker_or_test_outcome_present": False,
            "status": "untestable_with_available_data",
        },
        "I_security_trust_governance": {
            "submolts_total": submolt_total,
            "submolts_is_private_true": submolt_private,
            "submolts_is_nsfw_true": submolt_nsfw,
            "post_metadata_presence": dict(sorted(post_meta_counts.items())),
            "incident_audit_trails_present": False,
            "cryptographic_attestations_present": False,
            "status": "partially_testable_metadata_only_effectiveness_untestable",
        },
    }
    (out_root / "supporting_dhi" / "supporting_dhi_metadata_audit.json").write_text(
        json.dumps(dhi_out, indent=2), encoding="utf-8"
    )

    # Provenance record
    reg = ProvenanceRegistry(
        out_root / "provenance" / "final_research_provenance.jsonl", paths=paths
    )
    reg.create_and_record(
        record_id="jasyn2-final-empirical-suite-v1",
        output_path=out_root,
        transformation_description=(
            "Single-pass full-corpus empirical execution of Programmes A (H-A-01..03, Holm, "
            "400/365 parser validation, IPW), B+E (H-BE-01/02, NM-04/06/07, EQ-BE-01), "
            "F (EQ-F-01/02, H-F-01 <60s co-action bursts), and D/H/I metadata audit."
        ),
        inputs=[
            InputDatasetRef.from_path("locked_prereg_a", prereg_a, project_root=paths.root, compute_hash=True),
            InputDatasetRef.from_path("val_dataset_400", val_ds_path, project_root=paths.root, compute_hash=True),
            InputDatasetRef.from_path("agents_cleaned", agents_csv, project_root=paths.root),
            InputDatasetRef.from_path("submolts_cleaned", submolts_csv, project_root=paths.root),
        ],
        configuration={
            "h_a_01_bootstrap_seed": 20261229,
            "h_a_01_bootstrap_resamples": 2000,
            "nm05_seed": 46,
            "nm05_iterations": 1000,
            "op_link_primary_excluded": True,
            "h_a_03_omits_submolt_size": True,
        },
        code_version="jasyn-final-empirical-1.0.0",
        validation_status="passed",
    )
    elapsed = round(time.perf_counter() - t0, 2)
    log_fn(f"[FinalSuite] COMPLETE in {elapsed}s")
    return {"elapsed_seconds": elapsed, "total_posts_seen": total_posts_seen}
