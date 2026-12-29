"""Read-only auditing and internal reconciliation of aggregated interaction databases."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from jasyn.core.data_protection import ProtectionPolicy
from jasyn.storage.sqlite import inspect_sqlite_schema, open_sqlite_readonly


def audit_interactions_database(
    db_path: Path | str,
    *,
    project_root: Path | None = None,
    policy: ProtectionPolicy | None = None,
) -> dict[str, Any]:
    """Audit ``interactions_aggregated.sqlite`` strictly read-only.

    Computes exact event/edge totals, self-loop counts, negative-weight checks,
    node-degree reconciliation, and monthly/weekly aggregation checks.
    """
    schema = inspect_sqlite_schema(db_path, project_root=project_root, policy=policy)
    table_names = {t.name for t in schema.tables}
    report: dict[str, Any] = {
        "database": schema.path,
        "journal_mode": schema.journal_mode,
        "tables_present": sorted(table_names),
        "global_edges": {},
        "monthly_edges": {},
        "weekly_edges": {},
        "node_degrees": {},
        "reconciliation": {},
    }

    with open_sqlite_readonly(db_path, project_root=project_root, policy=policy) as conn:
        cur = conn.cursor()

        if "global_edges" in table_names:
            row = cur.execute(
                """
                SELECT
                    COUNT(*),
                    SUM(CASE WHEN self_loop = 1 THEN 1 ELSE 0 END),
                    SUM(CASE WHEN source_id = target_id THEN 1 ELSE 0 END),
                    SUM(CASE WHEN total_weight <= 0 THEN 1 ELSE 0 END),
                    SUM(CASE WHEN source_id IS NULL OR source_id = '' OR target_id IS NULL OR target_id = '' THEN 1 ELSE 0 END),
                    SUM(total_weight),
                    SUM(post_comment_weight),
                    SUM(comment_reply_weight),
                    SUM(deleted_count),
                    MIN(first_ts),
                    MAX(last_ts),
                    SUM(CASE WHEN total_weight >= 2 AND self_loop = 0 THEN 1 ELSE 0 END),
                    SUM(CASE WHEN total_weight != (post_comment_weight + comment_reply_weight) THEN 1 ELSE 0 END)
                FROM global_edges;
                """
            ).fetchone()
            report["global_edges"] = {
                "edge_rows": int(row[0] or 0),
                "self_loop_edges_flagged": int(row[1] or 0),
                "self_loop_edges_id_eq": int(row[2] or 0),
                "non_positive_weight_edges": int(row[3] or 0),
                "missing_endpoint_edges": int(row[4] or 0),
                "total_events": int(row[5] or 0),
                "post_comment_events": int(row[6] or 0),
                "comment_reply_events": int(row[7] or 0),
                "deleted_events": int(row[8] or 0),
                "earliest_ts": row[9],
                "latest_ts": row[10],
                "repeated_non_self_edges_ge2": int(row[11] or 0),
                "weight_sum_mismatches": int(row[12] or 0),
            }

        if "monthly_edges" in table_names:
            row = cur.execute(
                """
                SELECT
                    COUNT(*),
                    SUM(weight),
                    SUM(CASE WHEN self_loop = 1 THEN weight ELSE 0 END),
                    SUM(CASE WHEN weight <= 0 THEN 1 ELSE 0 END),
                    SUM(deleted_count),
                    MIN(first_ts),
                    MAX(last_ts)
                FROM monthly_edges;
                """
            ).fetchone()
            monthly_rows = cur.execute(
                """
                SELECT
                    month,
                    COUNT(*) AS rows,
                    SUM(CASE WHEN self_loop = 0 THEN weight ELSE 0 END) AS non_self_events,
                    SUM(CASE WHEN self_loop = 1 THEN weight ELSE 0 END) AS self_events,
                    SUM(CASE WHEN interaction_type = 'post_comment' THEN weight ELSE 0 END) AS pc_events,
                    SUM(CASE WHEN interaction_type = 'comment_reply' THEN weight ELSE 0 END) AS cr_events
                FROM monthly_edges
                GROUP BY month
                ORDER BY month;
                """
            ).fetchall()
            report["monthly_edges"] = {
                "edge_type_rows": int(row[0] or 0),
                "total_events": int(row[1] or 0),
                "self_loop_events": int(row[2] or 0),
                "non_positive_weight_rows": int(row[3] or 0),
                "deleted_events": int(row[4] or 0),
                "earliest_ts": row[5],
                "latest_ts": row[6],
                "by_month": [
                    {
                        "month": r[0],
                        "rows": int(r[1] or 0),
                        "non_self_events": int(r[2] or 0),
                        "self_loop_events": int(r[3] or 0),
                        "post_comment_events": int(r[4] or 0),
                        "comment_reply_events": int(r[5] or 0),
                    }
                    for r in monthly_rows
                ],
            }

        if "weekly_edges" in table_names:
            row = cur.execute(
                """
                SELECT
                    COUNT(*),
                    COUNT(DISTINCT iso_week),
                    SUM(weight),
                    SUM(CASE WHEN self_loop = 1 THEN weight ELSE 0 END),
                    SUM(CASE WHEN weight <= 0 THEN 1 ELSE 0 END),
                    MIN(iso_week),
                    MAX(iso_week)
                FROM weekly_edges;
                """
            ).fetchone()
            report["weekly_edges"] = {
                "edge_type_rows": int(row[0] or 0),
                "distinct_weeks": int(row[1] or 0),
                "total_events": int(row[2] or 0),
                "self_loop_events": int(row[3] or 0),
                "non_positive_weight_rows": int(row[4] or 0),
                "earliest_week": row[5],
                "latest_week": row[6],
            }

        if "node_degrees" in table_names:
            row = cur.execute(
                """
                SELECT
                    COUNT(*),
                    SUM(out_weight),
                    SUM(in_weight),
                    SUM(self_loop_weight),
                    SUM(CASE WHEN out_degree = 0 AND in_degree = 0 AND self_loop_weight = 0 THEN 1 ELSE 0 END),
                    SUM(CASE WHEN out_weight < 0 OR in_weight < 0 OR self_loop_weight < 0 THEN 1 ELSE 0 END)
                FROM node_degrees;
                """
            ).fetchone()
            report["node_degrees"] = {
                "node_rows": int(row[0] or 0),
                "sum_out_weight": int(row[1] or 0),
                "sum_in_weight": int(row[2] or 0),
                "sum_self_loop_weight": int(row[3] or 0),
                "isolated_zero_nodes": int(row[4] or 0),
                "negative_weight_nodes": int(row[5] or 0),
            }

        g_tot = report["global_edges"].get("total_events")
        m_tot = report["monthly_edges"].get("total_events")
        w_tot = report["weekly_edges"].get("total_events")
        n_out = report["node_degrees"].get("sum_out_weight")
        n_in = report["node_degrees"].get("sum_in_weight")
        n_self = report["node_degrees"].get("sum_self_loop_weight")

        report["reconciliation"] = {
            "global_eq_monthly_events": (g_tot == m_tot) if (g_tot is not None and m_tot is not None) else None,
            "global_eq_weekly_events": (g_tot == w_tot) if (g_tot is not None and w_tot is not None) else None,
            "node_out_eq_in_weight": (n_out == n_in) if (n_out is not None and n_in is not None) else None,
            "node_total_vs_global_events_diff": (
                (n_out + n_self - g_tot)
                if (n_out is not None and n_self is not None and g_tot is not None)
                else None
            ),
            "global_minus_monthly_events": (
                (g_tot - m_tot) if (g_tot is not None and m_tot is not None) else None
            ),
            "global_minus_weekly_events": (
                (g_tot - w_tot) if (g_tot is not None and w_tot is not None) else None
            ),
        }

    return report
