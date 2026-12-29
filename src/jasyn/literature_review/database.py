"""SQLite literature corpus manager with CSV/JSON exports."""

from __future__ import annotations

import csv
import json
import sqlite3
from collections.abc import Sequence
from dataclasses import fields
from pathlib import Path

from jasyn.core.exceptions import ReadOnlyViolationError
from jasyn.core.paths import ProjectPaths
from jasyn.literature_review.records import (
    BibliographicVerification,
    PublicationRecord,
    ScreeningDecision,
    SearchExecutionRecord,
)

_SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS publications (
    pub_id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    authors TEXT NOT NULL,
    year INTEGER NOT NULL,
    publication_date TEXT,
    doi TEXT,
    arxiv_id TEXT,
    url TEXT,
    venue TEXT NOT NULL,
    publication_type TEXT NOT NULL,
    peer_review_status TEXT NOT NULL,
    version TEXT,
    source_database TEXT NOT NULL,
    search_query TEXT NOT NULL,
    retrieval_date TEXT NOT NULL,
    full_text_available TEXT NOT NULL,
    access_level TEXT NOT NULL,
    research_domain TEXT NOT NULL,
    investigations TEXT NOT NULL,
    research_question TEXT NOT NULL,
    dataset_description TEXT NOT NULL,
    dataset_size TEXT NOT NULL,
    collection_period TEXT NOT NULL,
    sampling_strategy TEXT NOT NULL,
    methods TEXT NOT NULL,
    statistical_techniques TEXT NOT NULL,
    network_methods TEXT NOT NULL,
    experimental_design TEXT NOT NULL,
    main_findings TEXT NOT NULL,
    limitations TEXT NOT NULL,
    threats_to_validity TEXT NOT NULL,
    replication_availability TEXT NOT NULL,
    code_availability TEXT NOT NULL,
    data_availability TEXT NOT NULL,
    relevance_to_jasyn TEXT NOT NULL,
    potential_overlap TEXT NOT NULL,
    potential_extension TEXT NOT NULL,
    extraction_confidence TEXT NOT NULL,
    evidence_trace TEXT NOT NULL,
    is_moltbook_specific INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS search_executions (
    search_id TEXT PRIMARY KEY,
    database_or_source TEXT NOT NULL,
    query TEXT NOT NULL,
    search_date TEXT NOT NULL,
    results_reported TEXT NOT NULL,
    screened_count INTEGER NOT NULL,
    retained_count INTEGER NOT NULL,
    retrieval_status TEXT NOT NULL,
    notes TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS screening_decisions (
    pub_id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    stage TEXT NOT NULL,
    decision TEXT NOT NULL,
    reason TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS bibliographic_verification (
    pub_id TEXT PRIMARY KEY,
    doi_valid INTEGER NOT NULL,
    arxiv_id_valid INTEGER NOT NULL,
    url_valid INTEGER NOT NULL,
    verification_status TEXT NOT NULL,
    unresolved_fields TEXT NOT NULL,
    verification_source TEXT NOT NULL
);
"""


def _write_csv(path: Path, rows: Sequence[dict[str, object]], fieldnames: Sequence[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


class LiteratureDatabase:
    """Manages a structured SQLite literature corpus outside read-only ``data/``."""

    def __init__(self, db_path: Path | str, *, paths: ProjectPaths | None = None) -> None:
        resolved = Path(db_path).expanduser().resolve()
        if paths is not None and paths.is_read_only_path(resolved):
            raise ReadOnlyViolationError(
                f"Literature database cannot reside in read-only data directory: {resolved}"
            )
        self._path = resolved
        self._path.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(self._path) as conn:
            conn.executescript(_SCHEMA_SQL)

    @property
    def path(self) -> Path:
        return self._path

    def replace_all(
        self,
        *,
        publications: Sequence[PublicationRecord],
        searches: Sequence[SearchExecutionRecord],
        screening: Sequence[ScreeningDecision],
        verifications: Sequence[BibliographicVerification],
    ) -> None:
        """Atomically replace all corpus tables with validated records."""
        pub_cols = [f.name for f in fields(PublicationRecord)]
        pub_placeholders = ",".join("?" for _ in pub_cols)
        pub_sql = f"INSERT INTO publications ({','.join(pub_cols)}) VALUES ({pub_placeholders});"

        with sqlite3.connect(self._path) as conn:
            conn.execute("DELETE FROM publications;")
            conn.execute("DELETE FROM search_executions;")
            conn.execute("DELETE FROM screening_decisions;")
            conn.execute("DELETE FROM bibliographic_verification;")

            conn.executemany(
                pub_sql,
                [
                    tuple(int(v) if isinstance(v, bool) else v for v in (getattr(p, c) for c in pub_cols))
                    for p in publications
                ],
            )
            conn.executemany(
                "INSERT INTO search_executions VALUES (?,?,?,?,?,?,?,?,?);",
                [
                    (
                        s.search_id,
                        s.database_or_source,
                        s.query,
                        s.search_date,
                        s.results_reported,
                        s.screened_count,
                        s.retained_count,
                        s.retrieval_status,
                        s.notes,
                    )
                    for s in searches
                ],
            )
            conn.executemany(
                "INSERT INTO screening_decisions VALUES (?,?,?,?,?);",
                [(d.pub_id, d.title, d.stage, d.decision, d.reason) for d in screening],
            )
            conn.executemany(
                "INSERT INTO bibliographic_verification VALUES (?,?,?,?,?,?,?);",
                [
                    (
                        v.pub_id,
                        int(v.doi_valid),
                        int(v.arxiv_id_valid),
                        int(v.url_valid),
                        v.verification_status,
                        v.unresolved_fields,
                        v.verification_source,
                    )
                    for v in verifications
                ],
            )

    def load_publications(self) -> list[PublicationRecord]:
        """Load all validated publication records sorted by ``pub_id``."""
        col_names = [f.name for f in fields(PublicationRecord)]
        with sqlite3.connect(self._path) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute("SELECT * FROM publications ORDER BY pub_id;").fetchall()
        out: list[PublicationRecord] = []
        for row in rows:
            kwargs = {col: row[col] for col in col_names}
            kwargs["is_moltbook_specific"] = bool(kwargs["is_moltbook_specific"])
            out.append(PublicationRecord(**kwargs))
        return out

    def export_interoperable(self, output_dir: Path | str) -> dict[str, str]:
        """Export CSV and JSON snapshots matching the SQLite corpus."""
        out = Path(output_dir).expanduser().resolve()
        out.mkdir(parents=True, exist_ok=True)
        pubs = self.load_publications()
        pub_dicts = [p.to_dict() for p in pubs]
        pub_cols = [f.name for f in fields(PublicationRecord)]

        _write_csv(out / "literature_corpus.csv", pub_dicts, pub_cols)
        (out / "literature_corpus.json").write_text(
            json.dumps(pub_dicts, indent=2, ensure_ascii=False), encoding="utf-8"
        )

        with sqlite3.connect(self._path) as conn:
            conn.row_factory = sqlite3.Row
            searches = [dict(r) for r in conn.execute("SELECT * FROM search_executions ORDER BY search_id;")]
            screen = [dict(r) for r in conn.execute("SELECT * FROM screening_decisions ORDER BY pub_id;")]
            verif = [
                dict(r)
                for r in conn.execute("SELECT * FROM bibliographic_verification ORDER BY pub_id;")
            ]

        _write_csv(
            out / "search_execution_log.csv",
            searches,
            [f.name for f in fields(SearchExecutionRecord)],
        )
        _write_csv(
            out / "screening_decisions.csv",
            screen,
            [f.name for f in fields(ScreeningDecision)],
        )
        excluded = [r for r in screen if str(r["decision"]).startswith("excluded") or r["decision"] == "duplicate"]
        _write_csv(
            out / "excluded_publications.csv",
            excluded,
            [f.name for f in fields(ScreeningDecision)],
        )
        _write_csv(
            out / "bibliographic_verification.csv",
            verif,
            [f.name for f in fields(BibliographicVerification)],
        )
        return {
            "sqlite": self._path.as_posix(),
            "csv": (out / "literature_corpus.csv").as_posix(),
            "json": (out / "literature_corpus.json").as_posix(),
        }
