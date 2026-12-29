"""Read-only SQLite connection management and schema inspection.

Uses SQLite URI ``mode=ro`` (and optionally ``immutable=1``) so historical
research databases and their sidecars are never modified or created.
"""

from __future__ import annotations

import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import quote

from jasyn.core.data_protection import ProtectionPolicy, default_protection_policy
from jasyn.core.exceptions import StorageError


@dataclass(frozen=True)
class ColumnInfo:
    """Metadata for a single SQLite table column."""

    name: str
    declared_type: str
    not_null: bool
    primary_key: bool


@dataclass(frozen=True)
class TableSchema:
    """Metadata describing a SQLite table."""

    name: str
    columns: tuple[ColumnInfo, ...]
    create_sql: str | None


@dataclass(frozen=True)
class DatabaseSchema:
    """Schema snapshot for a read-only SQLite database."""

    path: str
    journal_mode: str | None
    page_size: int | None
    page_count: int | None
    tables: tuple[TableSchema, ...]
    indexes: tuple[str, ...]
    views: tuple[str, ...]


def _build_readonly_uri(path: Path, *, immutable: bool) -> str:
    encoded = quote(path.resolve().as_posix())
    params = "mode=ro&immutable=1" if immutable else "mode=ro"
    return f"file:{encoded}?{params}"


@contextmanager
def open_sqlite_readonly(
    path: Path | str,
    *,
    immutable: bool = True,
    policy: ProtectionPolicy | None = None,
    project_root: Path | None = None,
) -> Iterator[sqlite3.Connection]:
    """Open a SQLite database strictly in read-only mode.

    Raises:
        DataProtectionError: If ``path`` violates ``policy``.
        FileNotFoundError: If the database file does not exist.
        StorageError: If SQLite cannot open the database in read-only mode.
    """
    active_policy = policy if policy is not None else default_protection_policy()
    resolved = active_policy.assert_allowed(path, root=project_root)
    if not resolved.exists():
        raise FileNotFoundError(f"SQLite database not found: {resolved}")
    if not resolved.is_file():
        raise StorageError(f"SQLite path is not a regular file: {resolved}")

    uri = _build_readonly_uri(resolved, immutable=immutable)
    try:
        conn = sqlite3.connect(uri, uri=True)
    except sqlite3.Error as exc:
        raise StorageError(f"Failed to open SQLite database read-only ({resolved}): {exc}") from exc

    try:
        # Defense in depth: enforce read-only query mode inside SQLite engine.
        conn.execute("PRAGMA query_only = ON;")
        yield conn
    finally:
        conn.close()


def inspect_sqlite_schema(
    path: Path | str,
    *,
    immutable: bool = True,
    policy: ProtectionPolicy | None = None,
    project_root: Path | None = None,
) -> DatabaseSchema:
    """Inspect tables, columns, indexes, and views of a SQLite database read-only."""
    with open_sqlite_readonly(
        path,
        immutable=immutable,
        policy=policy,
        project_root=project_root,
    ) as conn:
        cur = conn.cursor()
        journal_row = cur.execute("PRAGMA journal_mode;").fetchone()
        page_size_row = cur.execute("PRAGMA page_size;").fetchone()
        page_count_row = cur.execute("PRAGMA page_count;").fetchone()

        objects = cur.execute(
            "SELECT type, name, sql FROM sqlite_master "
            "WHERE name NOT LIKE 'sqlite_%' ORDER BY type, name;"
        ).fetchall()

        tables: list[TableSchema] = []
        indexes: list[str] = []
        views: list[str] = []

        for obj_type, name, create_sql in objects:
            if obj_type == "table":
                escaped_name = name.replace('"', '""')
                col_rows = cur.execute(f'PRAGMA table_info("{escaped_name}");').fetchall()
                columns = tuple(
                    ColumnInfo(
                        name=str(row[1]),
                        declared_type=str(row[2] or ""),
                        not_null=bool(row[3]),
                        primary_key=bool(row[5]),
                    )
                    for row in col_rows
                )
                tables.append(TableSchema(name=str(name), columns=columns, create_sql=create_sql))
            elif obj_type == "index":
                indexes.append(str(name))
            elif obj_type == "view":
                views.append(str(name))

        return DatabaseSchema(
            path=Path(path).as_posix(),
            journal_mode=str(journal_row[0]) if journal_row else None,
            page_size=int(page_size_row[0]) if page_size_row else None,
            page_count=int(page_count_row[0]) if page_count_row else None,
            tables=tuple(tables),
            indexes=tuple(indexes),
            views=tuple(views),
        )
