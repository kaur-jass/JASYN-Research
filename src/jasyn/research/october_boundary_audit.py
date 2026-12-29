"""Stage 6 Closure — Exact October 28, 2026 Cutoff Event-Level Boundary Audit.

Streams raw comment archives read-only to recover individual ``post_comment`` and
``comment_reply`` timestamps in October 2026, validates reconstruction against
``interactions_aggregated.sqlite.monthly_edges`` (month='2026-10'), and quantifies
exact contamination vs. cutoff-compliant sensitivity for H-CG-01 and H-CG-04.
"""

from __future__ import annotations

import json
import time
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from jasyn.core.paths import ProjectPaths
from jasyn.research.cross_community_stats import connected_component_shares
from jasyn.storage.file_readers import stream_compressed_jsonl
from jasyn.storage.sqlite import open_sqlite_readonly

CUTOFF_PREFIX = "2026-10-28T11:59:59"
OCT_START_PREFIX = "2026-10-01T00:00:00"
OCT_END_PREFIX = "2026-10-31T23:59:59"


def _ts_key(ts: str | None) -> str | None:
    if not ts or len(ts) < 19:
        return None
    return ts.strip().replace(" ", "T")[:19]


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


def _walk_comments(
    comments: list[dict[str, Any]],
    post_author: str | None,
    parent_author: str | None,
    on_event: Any,
) -> None:
    """Recursively yield exact (src, dst, interaction_type, ts_key, is_deleted) events."""
    for c in comments:
        c_author = _extract_author_id(c)
        c_ts = _ts_key(c.get("created_at"))
        is_del = bool(c.get("is_deleted"))
        target = parent_author if parent_author is not None else post_author
        itype = "comment_reply" if parent_author is not None else "post_comment"
        if c_author and target and c_ts:
            on_event(c_author, target, itype, c_ts, is_del)
        replies = c.get("replies")
        if isinstance(replies, list) and replies:
            _walk_comments(replies, post_author, c_author, on_event)


def run_october_boundary_audit(
    project_root: Path | str,
    *,
    scan_months: tuple[str, ...] = ("2026-09", "2026-10"),
    log_fn: Any = print,
) -> dict[str, Any]:
    """Reconstruct October 2026 interaction events and measure exact Oct 28 cutoff impact."""
    t0 = time.perf_counter()
    paths = ProjectPaths.from_root(project_root)
    out_dir = paths.outputs_dir / "stage_6_closure" / "boundary_audit"
    out_dir.mkdir(parents=True, exist_ok=True)
    paths.assert_writable(out_dir)

    # 1. Load post_id -> author_id map from jasyn_catalog.sqlite (read-only).
    catalog_db = paths.data_dir / "processed" / "indexes" / "jasyn_catalog.sqlite"
    post_authors: dict[str, str] = {}
    with open_sqlite_readonly(catalog_db, project_root=paths.root) as conn:
        for pid, aid in conn.execute("SELECT post_id, author_id FROM posts WHERE author_id IS NOT NULL"):
            post_authors[str(pid)] = str(aid)
    log_fn(f"[Oct Audit] Loaded {len(post_authors):,} post authors ({time.perf_counter() - t0:.1f}s)")

    # 2. Load SQLite baseline for month='2026-09' and '2026-10' (read-only).
    inter_db = paths.data_dir / "processed" / "interactions" / "interactions_aggregated.sqlite"
    sql_sep_dyads: set[tuple[str, str]] = set()
    sql_sep_dyads_w2: set[tuple[str, str]] = set()
    sql_sep_dyads_w5: set[tuple[str, str]] = set()
    sql_sep_w: dict[tuple[str, str], int] = defaultdict(int)
    sql_oct_w: dict[tuple[str, str], int] = defaultdict(int)
    sql_oct_events_all = 0
    sql_oct_events_non_self = 0
    sql_oct_events_self = 0
    sql_oct_rows_post_only = 0
    sql_oct_events_post_only = 0
    sql_oct_rows_span = 0
    sql_oct_events_span = 0
    sql_oct_non_self_excl_post_only: set[tuple[str, str]] = set()

    with open_sqlite_readonly(inter_db, project_root=paths.root) as conn:
        for m, src, dst, sl, wt, fts, lts in conn.execute(
            "SELECT month, source_id, target_id, self_loop, weight, first_ts, last_ts "
            "FROM monthly_edges WHERE month IN ('2026-09', '2026-10')"
        ):
            edge = (str(src), str(dst))
            w = int(wt)
            if m == "2026-09":
                if not sl:
                    sql_sep_w[edge] += w
            else:
                sql_oct_events_all += w
                fk = _ts_key(fts)
                lk = _ts_key(lts)
                if fk is not None and fk > CUTOFF_PREFIX:
                    sql_oct_rows_post_only += 1
                    sql_oct_events_post_only += w
                elif lk is not None and lk > CUTOFF_PREFIX:
                    sql_oct_rows_span += 1
                    sql_oct_events_span += w
                if sl:
                    sql_oct_events_self += w
                else:
                    sql_oct_events_non_self += w
                    sql_oct_w[edge] += w
                    if fk is None or fk <= CUTOFF_PREFIX:
                        sql_oct_non_self_excl_post_only.add(edge)

    sql_sep_dyads = set(sql_sep_w.keys())
    sql_sep_dyads_w2 = {e for e, w in sql_sep_w.items() if w >= 2}
    sql_sep_dyads_w5 = {e for e, w in sql_sep_w.items() if w >= 5}

    # 3. Stream raw comment archives to recover exact event timestamps in October 2026.
    oct_in_events_non_self = 0
    oct_in_events_self = 0
    oct_after_events_non_self = 0
    oct_after_events_self = 0
    oct_in_dyad_w: dict[tuple[str, str], int] = defaultdict(int)
    oct_all_dyad_w: dict[tuple[str, str], int] = defaultdict(int)
    oct_in_source_counts: Counter[str] = Counter()
    oct_after_source_counts: Counter[str] = Counter()
    nov_tail_seen = 0
    scanned_threads = 0

    for ym in scan_months:
        arch = paths.data_dir / "history" / "comments" / f"comments-{ym}.jsonl.zst"
        if not arch.exists():
            continue
        t_arch = time.perf_counter()

        def _make_handler(src_name: str) -> Any:
            def _handle(src: str, dst: str, _itype: str, ts_k: str, _is_del: bool) -> None:
                nonlocal oct_in_events_non_self, oct_in_events_self
                nonlocal oct_after_events_non_self, oct_after_events_self, nov_tail_seen
                if ts_k < OCT_START_PREFIX:
                    return
                if ts_k > OCT_END_PREFIX:
                    nov_tail_seen += 1
                    return
                is_self = src == dst
                edge = (src, dst)
                if not is_self:
                    oct_all_dyad_w[edge] += 1
                if ts_k <= CUTOFF_PREFIX:
                    oct_in_source_counts[src_name] += 1
                    if is_self:
                        oct_in_events_self += 1
                    else:
                        oct_in_events_non_self += 1
                        oct_in_dyad_w[edge] += 1
                else:
                    oct_after_source_counts[src_name] += 1
                    if is_self:
                        oct_after_events_self += 1
                    else:
                        oct_after_events_non_self += 1

            return _handle

        handler = _make_handler(arch.name)
        for thread in stream_compressed_jsonl(arch, project_root=paths.root, skip_malformed=True):
            scanned_threads += 1
            pid = str(thread.get("post_id") or "")
            p_auth = post_authors.get(pid)
            comments = thread.get("comments")
            if isinstance(comments, list) and comments:
                _walk_comments(comments, p_auth, None, handler)
        log_fn(
            f"[Oct Audit] Streamed {arch.name} in {time.perf_counter() - t_arch:.1f}s "
            f"(oct_in_ns={oct_in_events_non_self:,}, oct_after_ns={oct_after_events_non_self:,})"
        )

    # 4. Compare reconstructed vs SQLite baseline & compute cutoff-compliant metrics.
    rec_oct_total = (
        oct_in_events_non_self + oct_in_events_self + oct_after_events_non_self + oct_after_events_self
    )
    event_coverage_ratio = rec_oct_total / sql_oct_events_all if sql_oct_events_all else 0.0

    # Original Stage 6 Oct vs exact reconstructed in-window Oct vs conservative drop-spanning sensitivity.
    oct_in_dyads = set(oct_in_dyad_w.keys())
    oct_in_dyads_w2 = {e for e, w in oct_in_dyad_w.items() if w >= 2}
    oct_in_dyads_w5 = {e for e, w in oct_in_dyad_w.items() if w >= 5}
    oct_all_rec_dyads = set(oct_all_dyad_w.keys())

    comp_sql_oct = connected_component_shares(list(sql_oct_non_self_excl_post_only))
    comp_rec_oct_in = connected_component_shares(list(oct_in_dyads))
    comp_rec_oct_all = connected_component_shares(list(oct_all_rec_dyads))

    sep_to_oct_orig_stage6 = len(sql_sep_dyads & sql_oct_non_self_excl_post_only) / len(sql_sep_dyads)
    sep_to_oct_rec_in = len(sql_sep_dyads & oct_in_dyads) / len(sql_sep_dyads)
    sep_to_oct_rec_all = len(sql_sep_dyads & oct_all_rec_dyads) / len(sql_sep_dyads)
    sep_to_oct_w2_rec_in = len(sql_sep_dyads_w2 & oct_in_dyads_w2) / len(sql_sep_dyads_w2)
    sep_to_oct_w5_rec_in = len(sql_sep_dyads_w5 & oct_in_dyads_w5) / len(sql_sep_dyads_w5)

    # Impact on pooled 8-transition H-CG-04 retention (original pooled denominator = 1,561,555, kept = 209,646).
    orig_pooled_den = 1561555
    orig_sep_oct_kept = len(sql_sep_dyads & sql_oct_non_self_excl_post_only)
    new_sep_oct_kept = len(sql_sep_dyads & oct_in_dyads)
    orig_pooled_r = 209646 / orig_pooled_den
    adjusted_pooled_r = (209646 - orig_sep_oct_kept + new_sep_oct_kept) / orig_pooled_den

    # Conservative bound if all 5,226 boundary-spanning rows were dropped from Stage 6 Oct.
    sql_oct_drop_span: set[tuple[str, str]] = set()
    with open_sqlite_readonly(inter_db, project_root=paths.root) as conn:
        for src, dst, sl, fts, lts in conn.execute(
            "SELECT source_id, target_id, self_loop, first_ts, last_ts "
            "FROM monthly_edges WHERE month='2026-10'"
        ):
            if sl:
                continue
            fk = _ts_key(fts)
            lk = _ts_key(lts)
            if (fk is None or fk <= CUTOFF_PREFIX) and (lk is None or lk <= CUTOFF_PREFIX):
                sql_oct_drop_span.add((str(src), str(dst)))
    sep_to_oct_drop_span = len(sql_sep_dyads & sql_oct_drop_span) / len(sql_sep_dyads)

    status = (
        "FULLY_RESOLVED"
        if 0.999 <= event_coverage_ratio <= 1.001
        else "PARTIALLY_RESOLVED"
        if event_coverage_ratio >= 0.95
        else "UNRESOLVED"
    )
    payload = {
        "cutoff_utc": "2026-10-28T11:59:59Z",
        "scan_months": list(scan_months),
        "scanned_threads": scanned_threads,
        "resolution_status": status,
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
        "sqlite_october_baseline": {
            "total_events_all": sql_oct_events_all,
            "events_non_self": sql_oct_events_non_self,
            "events_self_loop": sql_oct_events_self,
            "rows_post_cutoff_only": sql_oct_rows_post_only,
            "events_post_cutoff_only": sql_oct_events_post_only,
            "rows_boundary_spanning": sql_oct_rows_span,
            "events_in_boundary_spanning_rows": sql_oct_events_span,
        },
        "reconstructed_raw_events": {
            "oct_in_window_non_self": oct_in_events_non_self,
            "oct_in_window_self_loop": oct_in_events_self,
            "oct_after_cutoff_non_self": oct_after_events_non_self,
            "oct_after_cutoff_self_loop": oct_after_events_self,
            "oct_after_cutoff_total": oct_after_events_non_self + oct_after_events_self,
            "oct_after_cutoff_share_of_reconstructed": (
                (oct_after_events_non_self + oct_after_events_self) / rec_oct_total
                if rec_oct_total else 0.0
            ),
            "reconstructed_total_oct_events": rec_oct_total,
            "coverage_vs_sqlite_oct_total": round(event_coverage_ratio, 6),
            "event_diff_vs_sqlite_oct_total": rec_oct_total - sql_oct_events_all,
            "oct_in_by_source_archive": dict(oct_in_source_counts),
            "oct_after_by_source_archive": dict(oct_after_source_counts),
            "nov_tail_events_seen_in_scanned_archives": nov_tail_seen,
        },
        "october_network_comparison": {
            "stage6_oct_excl_post_only": {
                "nodes": comp_sql_oct["nodes"],
                "edges": comp_sql_oct["edges"],
                "edges_per_account": comp_sql_oct["edges"] / comp_sql_oct["nodes"],
                "lcc_weak_share": comp_sql_oct["lcc_weak_share"],
                "lcc_strong_share": comp_sql_oct["lcc_strong_share"],
            },
            "reconstructed_oct_full_month": {
                "nodes": comp_rec_oct_all["nodes"],
                "edges": comp_rec_oct_all["edges"],
                "edges_per_account": comp_rec_oct_all["edges"] / comp_rec_oct_all["nodes"],
                "lcc_weak_share": comp_rec_oct_all["lcc_weak_share"],
                "lcc_strong_share": comp_rec_oct_all["lcc_strong_share"],
            },
            "reconstructed_oct_strict_cutoff": {
                "nodes": comp_rec_oct_in["nodes"],
                "edges": comp_rec_oct_in["edges"],
                "edges_per_account": comp_rec_oct_in["edges"] / comp_rec_oct_in["nodes"],
                "lcc_weak_share": comp_rec_oct_in["lcc_weak_share"],
                "lcc_strong_share": comp_rec_oct_in["lcc_strong_share"],
            },
        },
        "retention_sensitivity_sep_to_oct": {
            "sep_dyads_w1": len(sql_sep_dyads),
            "stage6_orig_excl_post_only": round(sep_to_oct_orig_stage6, 6),
            "reconstructed_full_oct": round(sep_to_oct_rec_all, 6),
            "reconstructed_strict_cutoff_w1": round(sep_to_oct_rec_in, 6),
            "reconstructed_strict_cutoff_w2": round(sep_to_oct_w2_rec_in, 6),
            "reconstructed_strict_cutoff_w5": round(sep_to_oct_w5_rec_in, 6),
            "conservative_drop_all_spanning_rows": round(sep_to_oct_drop_span, 6),
            "stage6_pooled_h_cg_04_orig": round(orig_pooled_r, 6),
            "stage6_pooled_h_cg_04_cutoff_adjusted": round(adjusted_pooled_r, 6),
            "pooled_delta_pp": round((adjusted_pooled_r - orig_pooled_r) * 100.0, 4),
        },
    }
    (out_dir / "october_28_cutoff_audit.json").write_text(
        json.dumps(payload, indent=2), encoding="utf-8"
    )
    log_fn(
        f"[Oct Audit] COMPLETE ({status}): cov={event_coverage_ratio:.6f}, "
        f"after_cutoff={oct_after_events_non_self + oct_after_events_self:,}, "
        f"sep->oct orig={sep_to_oct_orig_stage6:.4f} vs strict={sep_to_oct_rec_in:.4f} "
        f"({payload['elapsed_seconds']}s)"
    )
    return payload
