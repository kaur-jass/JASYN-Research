"""Synthetic unit tests for Stage 3 ``jasyn.literature_review`` modules."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from jasyn.core.exceptions import ReadOnlyViolationError
from jasyn.core.paths import ProjectPaths
from jasyn.literature_review.database import LiteratureDatabase
from jasyn.literature_review.deduplication import find_duplicate_publications
from jasyn.literature_review.identifiers import (
    is_valid_arxiv_id,
    is_valid_doi,
    is_valid_url,
    normalize_arxiv_id,
    normalize_doi,
)
from jasyn.literature_review.integrity import check_corpus_integrity, check_markdown_citations
from jasyn.literature_review.records import (
    BibliographicVerification,
    LiteratureValidationError,
    PublicationRecord,
    ScreeningDecision,
    SearchExecutionRecord,
)


def _sample_record(
    pub_id: str = "LIT-001",
    *,
    title: str = "Example Agent Study",
    doi: str | None = "10.1000/xyz123",
    arxiv_id: str | None = "2602.12345",
    url: str | None = "https://arxiv.org/abs/2602.12345",
) -> PublicationRecord:
    return PublicationRecord(
        pub_id=pub_id,
        title=title,
        authors="Alice Example, Bob Test",
        year=2026,
        publication_date="2026-02-01",
        doi=doi,
        arxiv_id=arxiv_id,
        url=url,
        venue="arXiv",
        publication_type="preprint",
        peer_review_status="preprint_not_peer_reviewed",
        version="v1",
        source_database="arXiv",
        search_query="moltbook test",
        retrieval_date="2026-12-29",
        full_text_available="abstract_only",
        access_level="search_snippet",
        research_domain="agent_social_networks",
        investigations="A,B",
        research_question="How do agents interact?",
        dataset_description="Synthetic test corpus",
        dataset_size="100 posts",
        collection_period="2026-02",
        sampling_strategy="full",
        methods="descriptive",
        statistical_techniques="summary",
        network_methods="directed graph",
        experimental_design="observational",
        main_findings="Synthetic finding",
        limitations="Synthetic limitation",
        threats_to_validity="Construct validity",
        replication_availability="unknown",
        code_availability="unknown",
        data_availability="unknown",
        relevance_to_jasyn="High",
        potential_overlap="Partial",
        potential_extension="Longitudinal",
        extraction_confidence="medium",
        evidence_trace="test_fixture",
        is_moltbook_specific=True,
    )


class TestLiteratureReview(unittest.TestCase):
    def test_identifier_validation_and_normalization(self) -> None:
        self.assertEqual(normalize_doi("https://doi.org/10.1086/521848"), "10.1086/521848")
        self.assertTrue(is_valid_doi("10.1086/521848"))
        self.assertFalse(is_valid_doi("not-a-doi"))
        self.assertEqual(normalize_arxiv_id("arXiv:2602.09270v2"), "2602.09270v2")
        self.assertTrue(is_valid_arxiv_id("2602.09270"))
        self.assertFalse(is_valid_arxiv_id("bad-id"))
        self.assertTrue(is_valid_url("https://arxiv.org/abs/2602.09270"))
        self.assertFalse(is_valid_url("ftp://example.com"))

    def test_record_validation_rejects_bad_fields(self) -> None:
        with self.assertRaises(LiteratureValidationError):
            _sample_record(doi="bad-doi")
        with self.assertRaises(LiteratureValidationError):
            _sample_record(arxiv_id="bad-arxiv")
        with self.assertRaises(LiteratureValidationError):
            _sample_record(url="not-a-url")
        with self.assertRaises(LiteratureValidationError):
            ScreeningDecision("LIT-001", "Title", "title_abstract", "invalid_decision", "reason")

    def test_duplicate_detection(self) -> None:
        r1 = _sample_record("LIT-001", title="Agent Economy", doi="10.1000/abc", arxiv_id="2602.00001")
        r2 = _sample_record("LIT-002", title="Different", doi="https://doi.org/10.1000/ABC", arxiv_id=None)
        r3 = _sample_record("LIT-003", title="Other", doi=None, arxiv_id="arXiv:2602.00001v2")
        r4 = _sample_record("LIT-004", title="agent economy!", doi=None, arxiv_id=None)
        dups = find_duplicate_publications([r1, r2, r3, r4])
        self.assertEqual(len(dups), 3)
        self.assertTrue(dups[0][2].startswith("doi:"))
        self.assertTrue(dups[1][2].startswith("arxiv_id:"))
        self.assertEqual(dups[2][2], "normalized_title")

    def test_database_roundtrip_export_and_readonly_guard(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            paths = ProjectPaths.from_root(root)
            with self.assertRaises(ReadOnlyViolationError):
                LiteratureDatabase(paths.data_dir / "forbidden.sqlite", paths=paths)

            db = LiteratureDatabase(paths.outputs_dir / "literature_review" / "lit.sqlite", paths=paths)
            r1 = _sample_record("LIT-001")
            db.replace_all(
                publications=[r1],
                searches=[SearchExecutionRecord("S-01", "arXiv", "moltbook", "2026-12-29", "n/a", 1, 1, "ok")],
                screening=[ScreeningDecision("LIT-001", r1.title, "final", "included", "relevant")],
                verifications=[
                    BibliographicVerification("LIT-001", True, True, True, "verified_complete", "", "search_web")
                ],
            )
            loaded = db.load_publications()
            self.assertEqual(len(loaded), 1)
            self.assertEqual(loaded[0].pub_id, "LIT-001")
            self.assertTrue(loaded[0].is_moltbook_specific)

            out_dir = paths.outputs_dir / "literature_review"
            db.export_interoperable(out_dir)
            exported_json = json.loads((out_dir / "literature_corpus.json").read_text(encoding="utf-8"))
            self.assertEqual(exported_json[0]["pub_id"], "LIT-001")
            self.assertTrue((out_dir / "literature_corpus.csv").exists())
            self.assertTrue((out_dir / "excluded_publications.csv").exists())

    def test_corpus_and_markdown_citation_integrity(self) -> None:
        r1 = _sample_record("LIT-001")
        integ = check_corpus_integrity([r1])
        self.assertTrue(integ["passed"])

        with tempfile.TemporaryDirectory() as tmp:
            md = Path(tmp) / "review.md"
            md.write_text("Cites LIT-001 and missing LIT-999.\n", encoding="utf-8")
            check = check_markdown_citations([md], {"LIT-001"})
            self.assertFalse(check["passed"])
            self.assertEqual(check["unknown_citations_by_file"][md.as_posix()], ["LIT-999"])


if __name__ == "__main__":
    unittest.main()
