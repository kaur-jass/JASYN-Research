"""Authoritative read-only loader for ``interactions_aggregated.sqlite``."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from jasyn.core.data_protection import ProtectionPolicy
from jasyn.storage.sqlite import open_sqlite_readonly


@dataclass(frozen=True)
class GlobalEdge:
    source_id: str
    target_id: str
    self_loop: bool
    total_weight: int
    post_comment_weight: int
    comment_reply_weight: int
    deleted_count: int
    active_months: int
    first_ts: str | None
    last_ts: str | None


@dataclass(frozen=True)
class MonthlyEdge:
    month: str
    source_id: str
    target_id: str
    interaction_type: str
    self_loop: bool
    weight: int
    deleted_count: int
    first_ts: str | None
    last_ts: str | None


@dataclass(frozen=True)
class WeeklyEdge:
    iso_week: str
    source_id: str
    target_id: str
    interaction_type: str
    self_loop: bool
    weight: int


@dataclass(frozen=True)
class NodeDegree:
    agent_id: str
    out_degree: int
    in_degree: int
    out_weight: int
    in_weight: int
    self_loop_weight: int


class InteractionsLoader:
    """Strictly read-only query interface over ``interactions_aggregated.sqlite``."""

    def __init__(
        self,
        db_path: Path | str,
        *,
        project_root: Path | None = None,
        policy: ProtectionPolicy | None = None,
    ) -> None:
        self._db_path = Path(db_path)
        self._project_root = project_root
        self._policy = policy

    def iter_global_edges(
        self,
        *,
        include_self_loops: bool = True,
        min_weight: int = 1,
        limit: int | None = None,
    ) -> Iterator[GlobalEdge]:
        clauses = ["total_weight >= ?"]
        params: list[Any] = [min_weight]
        if not include_self_loops:
            clauses.append("self_loop = 0")
        sql = (
            "SELECT source_id, target_id, self_loop, total_weight, post_comment_weight, "
            "comment_reply_weight, deleted_count, active_months, first_ts, last_ts "
            f"FROM global_edges WHERE {' AND '.join(clauses)} ORDER BY source_id, target_id"
        )
        if limit is not None:
            sql += " LIMIT ?"
            params.append(limit)
        with open_sqlite_readonly(
            self._db_path, project_root=self._project_root, policy=self._policy
        ) as conn:
            for row in conn.execute(sql, params):
                yield GlobalEdge(
                    source_id=str(row[0]),
                    target_id=str(row[1]),
                    self_loop=bool(row[2]),
                    total_weight=int(row[3]),
                    post_comment_weight=int(row[4]),
                    comment_reply_weight=int(row[5]),
                    deleted_count=int(row[6]),
                    active_months=int(row[7]),
                    first_ts=row[8],
                    last_ts=row[9],
                )

    def iter_monthly_edges(
        self,
        *,
        month_start: str | None = None,
        month_end: str | None = None,
        interaction_type: str | None = None,
        include_self_loops: bool = True,
        min_weight: int = 1,
        limit: int | None = None,
    ) -> Iterator[MonthlyEdge]:
        clauses = ["weight >= ?"]
        params: list[Any] = [min_weight]
        if month_start is not None:
            clauses.append("month >= ?")
            params.append(month_start)
        if month_end is not None:
            clauses.append("month <= ?")
            params.append(month_end)
        if interaction_type is not None:
            clauses.append("interaction_type = ?")
            params.append(interaction_type)
        if not include_self_loops:
            clauses.append("self_loop = 0")
        sql = (
            "SELECT month, source_id, target_id, interaction_type, self_loop, "
            "weight, deleted_count, first_ts, last_ts FROM monthly_edges "
            f"WHERE {' AND '.join(clauses)} "
            "ORDER BY month, source_id, target_id, interaction_type"
        )
        if limit is not None:
            sql += " LIMIT ?"
            params.append(limit)
        with open_sqlite_readonly(
            self._db_path, project_root=self._project_root, policy=self._policy
        ) as conn:
            for row in conn.execute(sql, params):
                yield MonthlyEdge(
                    month=str(row[0]),
                    source_id=str(row[1]),
                    target_id=str(row[2]),
                    interaction_type=str(row[3]),
                    self_loop=bool(row[4]),
                    weight=int(row[5]),
                    deleted_count=int(row[6]),
                    first_ts=row[7],
                    last_ts=row[8],
                )

    def iter_weekly_edges(
        self,
        *,
        week_start: str | None = None,
        week_end: str | None = None,
        include_self_loops: bool = True,
        min_weight: int = 1,
        limit: int | None = None,
    ) -> Iterator[WeeklyEdge]:
        clauses = ["weight >= ?"]
        params: list[Any] = [min_weight]
        if week_start is not None:
            clauses.append("iso_week >= ?")
            params.append(week_start)
        if week_end is not None:
            clauses.append("iso_week <= ?")
            params.append(week_end)
        if not include_self_loops:
            clauses.append("self_loop = 0")
        sql = (
            "SELECT iso_week, source_id, target_id, interaction_type, self_loop, weight "
            f"FROM weekly_edges WHERE {' AND '.join(clauses)} "
            "ORDER BY iso_week, source_id, target_id, interaction_type"
        )
        if limit is not None:
            sql += " LIMIT ?"
            params.append(limit)
        with open_sqlite_readonly(
            self._db_path, project_root=self._project_root, policy=self._policy
        ) as conn:
            for row in conn.execute(sql, params):
                yield WeeklyEdge(
                    iso_week=str(row[0]),
                    source_id=str(row[1]),
                    target_id=str(row[2]),
                    interaction_type=str(row[3]),
                    self_loop=bool(row[4]),
                    weight=int(row[5]),
                )

    def iter_node_degrees(self, *, limit: int | None = None) -> Iterator[NodeDegree]:
        sql = (
            "SELECT agent_id, out_degree, in_degree, out_weight, in_weight, self_loop_weight "
            "FROM node_degrees ORDER BY agent_id"
        )
        params: list[Any] = []
        if limit is not None:
            sql += " LIMIT ?"
            params.append(limit)
        with open_sqlite_readonly(
            self._db_path, project_root=self._project_root, policy=self._policy
        ) as conn:
            for row in conn.execute(sql, params):
                yield NodeDegree(
                    agent_id=str(row[0]),
                    out_degree=int(row[1]),
                    in_degree=int(row[2]),
                    out_weight=int(row[3]),
                    in_weight=int(row[4]),
                    self_loop_weight=int(row[5]),
                )

    def reconcile(self) -> dict[str, Any]:
        """Independently verify event/edge/degree conservation invariants read-only."""
        with open_sqlite_readonly(
            self._db_path, project_root=self._project_root, policy=self._policy
        ) as conn:
            g = conn.execute(
                "SELECT COUNT(*), SUM(total_weight), SUM(CASE WHEN self_loop=1 THEN 1 ELSE 0 END), "
                "SUM(CASE WHEN total_weight != post_comment_weight + comment_reply_weight THEN 1 ELSE 0 END), "
                "SUM(CASE WHEN total_weight >= 2 AND self_loop=0 THEN 1 ELSE 0 END) "
                "FROM global_edges"
            ).fetchone()
            m = conn.execute(
                "SELECT COUNT(*), SUM(weight), SUM(CASE WHEN self_loop=1 THEN weight ELSE 0 END) "
                "FROM monthly_edges"
            ).fetchone()
            w = conn.execute(
                "SELECT COUNT(*), SUM(weight), SUM(CASE WHEN self_loop=1 THEN weight ELSE 0 END) "
                "FROM weekly_edges"
            ).fetchone()
            n = conn.execute(
                "SELECT COUNT(*), SUM(out_weight), SUM(in_weight), SUM(self_loop_weight) "
                "FROM node_degrees"
            ).fetchone()

        g_ev = int(g[1] or 0)
        m_ev = int(m[1] or 0)
        w_ev = int(w[1] or 0)
        n_out = int(n[1] or 0)
        n_in = int(n[2] or 0)
        n_self = int(n[3] or 0)

        return {
            "global_edge_rows": int(g[0] or 0),
            "global_events": g_ev,
            "global_self_loop_edges": int(g[2] or 0),
            "global_weight_sum_mismatches": int(g[3] or 0),
            "global_repeated_non_self_ge2": int(g[4] or 0),
            "monthly_rows": int(m[0] or 0),
            "monthly_events": m_ev,
            "monthly_self_loop_events": int(m[2] or 0),
            "weekly_rows": int(w[0] or 0),
            "weekly_events": w_ev,
            "weekly_self_loop_events": int(w[2] or 0),
            "node_rows": int(n[0] or 0),
            "node_out_weight": n_out,
            "node_in_weight": n_in,
            "node_self_loop_weight": n_self,
            "all_invariants_passed": (
                g_ev == m_ev
                and g_ev == w_ev
                and n_out == n_in
                and (n_out + n_self) == g_ev
                and int(g[3] or 0) == 0
            ),
        }
