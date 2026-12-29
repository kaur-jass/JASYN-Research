"""Comprehensive synthetic unit tests for Stage 2 ``jasyn.data_quality`` modules."""

from __future__ import annotations

import gzip
import json
import sqlite3
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from jasyn.core.exceptions import DataFormatError, DataProtectionError, ReadOnlyViolationError
from jasyn.core.paths import ProjectPaths
from jasyn.data_quality.archive_inventory import audit_jsonl_archive
from jasyn.data_quality.audit_metrics import (
    AuditCheckpointLog,
    AuditRunRecord,
    parse_iso_timestamp,
    stream_json_array,
)
from jasyn.data_quality.dataset_completeness import (
    detect_csv_numeric_inconsistencies,
    profile_csv_file,
    profile_json_file,
    profile_sqlite_file,
)
from jasyn.data_quality.duplicate_detection import DuplicateTracker, compute_cross_period_overlap
from jasyn.data_quality.entity_linkage_readiness import assess_identifier_column, is_valid_uuid
from jasyn.data_quality.interaction_coverage import audit_interactions_database
from jasyn.data_quality.referential_integrity import (
    reconcile_id_sets,
    summarize_numeric_reconciliation,
)
from jasyn.data_quality.research_sufficiency import (
    InvestigationSufficiency,
    summarize_sufficiency_counts,
)
from jasyn.data_quality.schema_drift import SchemaAccumulator, compare_schemas, detect_drift_series
from jasyn.data_quality.temporal_coverage import (
    TemporalAccumulator,
    build_monthly_coverage_matrix,
    classify_month_coverage,
    find_missing_months,
)


class TestDataQualityFoundation(unittest.TestCase):
    def test_timestamp_parsing_and_temporal_aggregation(self) -> None:
        cutoff = datetime(2026, 12, 22, 12, 0, 0, tzinfo=timezone.utc)
        acc = TemporalAccumulator(collection_cutoff_utc=cutoff)
        self.assertEqual(acc.observe("2026-02-01T10:00:00Z"), "2026-02")
        self.assertEqual(acc.observe("2026-02-01T09:00:00+00:00"), "2026-02")  # out of order
        self.assertEqual(acc.observe("2026-12-25T00:00:00Z"), "2026-12")  # future dated
        self.assertIsNone(acc.observe("not-a-timestamp"))
        self.assertIsNone(acc.observe(""))
        self.assertIsNone(acc.observe(None))

        summary = acc.summary()
        self.assertEqual(summary["valid_timestamps"], 3)
        self.assertEqual(summary["missing_timestamps"], 2)
        self.assertEqual(summary["invalid_timestamps"], 1)
        self.assertEqual(summary["future_dated_timestamps"], 1)
        self.assertEqual(summary["out_of_order_transitions"], 1)
        self.assertEqual(summary["monthly_counts"], {"2026-02": 2, "2026-12": 1})
        self.assertIsNotNone(parse_iso_timestamp("2026-05-10"))

    def test_missing_months_and_coverage_classification(self) -> None:
        self.assertEqual(find_missing_months(["2026-02", "2026-03", "2026-06"]), ["2026-04", "2026-05"])
        self.assertEqual(
            classify_month_coverage(
                has_archive_file=True, archive_inspected=False, archive_count=None, raw_count=10
            ),
            "archive_present_not_inspected",
        )
        self.assertEqual(
            classify_month_coverage(
                has_archive_file=False, archive_inspected=False, archive_count=None, raw_count=10
            ),
            "raw_only_missing_archive",
        )
        matrix = build_monthly_coverage_matrix(
            months=["2026-01", "2026-02", "2026-03"],
            series={"archive_posts": {"2026-02": 100}, "raw_posts": {"2026-01": 5}},
            archive_months_present={"2026-02", "2026-03"},
            archive_months_inspected={"2026-02"},
        )
        self.assertEqual(matrix[0]["coverage_status"], "raw_only_missing_archive")
        self.assertEqual(matrix[1]["coverage_status"], "archived_only")
        self.assertEqual(matrix[2]["coverage_status"], "archive_present_not_inspected")

    def test_schema_accumulator_and_drift_detection(self) -> None:
        acc_a = SchemaAccumulator()
        acc_a.observe({"id": "1", "score": 5, "body": "hi"})
        acc_a.observe({"id": "2", "score": 10, "body": None})
        acc_b = SchemaAccumulator()
        acc_b.observe({"id": "3", "score": "15", "extra": True})

        sum_a = acc_a.summary()
        sum_b = acc_b.summary()
        drift = compare_schemas("2026-02", sum_a["field_types"], "2026-03", sum_b["field_types"])
        self.assertTrue(drift.has_drift)
        self.assertEqual(drift.added_fields, ("extra",))
        self.assertEqual(drift.removed_fields, ("body",))
        self.assertIn("score", drift.type_changes)

        series = detect_drift_series([("m1", sum_a["field_types"]), ("m2", sum_b["field_types"])])
        self.assertEqual(len(series), 1)
        self.assertTrue(series[0].has_drift)

    def test_duplicate_tracker_exact_digest_cap_and_overlap(self) -> None:
        tracker = DuplicateTracker(max_unique=2, use_digest=False)
        self.assertFalse(tracker.observe("id-1"))
        self.assertTrue(tracker.observe("id-1"))
        self.assertFalse(tracker.observe(None))
        self.assertFalse(tracker.observe("id-2"))
        self.assertFalse(tracker.observe("id-3"))  # triggers cap
        s = tracker.summary()
        self.assertEqual(s["duplicate_records_detected"], 1)
        self.assertEqual(s["missing_id_records"], 1)
        self.assertTrue(s["capped"])
        self.assertEqual(s["metric_status"], "estimated")

        overlap = compute_cross_period_overlap({"2026-02": {"a", "b"}, "2026-03": {"b", "c"}})
        self.assertEqual(overlap["global_unique_count"], 3)
        self.assertEqual(overlap["cross_period_duplicate_count"], 1)

    def test_stream_json_array_across_chunk_boundaries(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "arr.json"
            items = [{"id": f"p-{i}", "text": "x" * 40} for i in range(25)]
            path.write_text(json.dumps(items), encoding="utf-8")
            streamed = list(stream_json_array(path, chunk_size=64))
            self.assertEqual(streamed, items)

            bad = Path(tmp) / "bad.json"
            bad.write_text('[{"id": 1}, {"id": ', encoding="utf-8")
            with self.assertRaises(DataFormatError):
                list(stream_json_array(bad, chunk_size=16))

    def test_archive_audit_gzip_empty_truncated_malformed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            # Valid + malformed + duplicate + out-of-month
            gz = root / "posts-2026-02.jsonl.gz"
            with gzip.open(gz, "wt", encoding="utf-8") as fh:
                fh.write('{"id":"p1","author_id":"a1","content":"hello","created_at":"2026-02-10T00:00:00Z"}\n')
                fh.write("{not valid json\n")
                fh.write('{"id":"p1","author_id":"","content":"","created_at":"2026-03-01T00:00:00Z"}\n')

            res = audit_jsonl_archive(gz, project_root=root, use_digest_for_ids=False)
            self.assertEqual(res.status, "completed")
            self.assertTrue(res.reached_eof)
            self.assertEqual(res.records_parsed, 2)
            self.assertEqual(res.malformed_json_lines, 1)
            self.assertEqual(res.duplicate_id_records, 1)
            self.assertEqual(res.missing_author_id, 1)
            self.assertEqual(res.missing_text_records, 1)
            self.assertEqual(res.out_of_expected_month_records, 1)

            # Empty archive
            empty_gz = root / "posts-2026-03.jsonl.gz"
            with gzip.open(empty_gz, "wt", encoding="utf-8"):
                pass
            empty_res = audit_jsonl_archive(empty_gz, project_root=root)
            self.assertEqual(empty_res.status, "empty")
            self.assertTrue(empty_res.reached_eof)

            # Truncated gzip archive
            trunc_gz = root / "posts-2026-04.jsonl.gz"
            trunc_gz.write_bytes(gz.read_bytes()[:20])
            trunc_res = audit_jsonl_archive(trunc_gz, project_root=root)
            self.assertFalse(trunc_res.reached_eof)
            self.assertIn(trunc_res.status, {"partial", "failed"})
            self.assertTrue(trunc_res.errors)

            # Protected archive blocked
            secret = root / "data" / "processed" / "checkpoints" / "phase10_unblinding_key_231.csv"
            secret.parent.mkdir(parents=True)
            secret.write_text("k,v\n", encoding="utf-8")
            with self.assertRaises(DataProtectionError):
                audit_jsonl_archive(secret, project_root=root)

    def test_zst_archive_audit_if_zstandard_installed(self) -> None:
        try:
            import zstandard
        except ImportError:
            self.skipTest("zstandard not installed")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            zst_path = root / "posts-2026-05.jsonl.zst"
            cctx = zstandard.ZstdCompressor()
            # Write two concatenated frames to verify read_across_frames=True.
            f1 = cctx.compress(
                b'{"id":"1","author_id":"a","content":"one","created_at":"2026-05-01T00:00:00Z"}\n'
            )
            f2 = cctx.compress(
                b'{"id":"2","author_id":"b","content":"two","created_at":"2026-05-02T00:00:00Z"}\n'
            )
            zst_path.write_bytes(f1 + f2)
            res = audit_jsonl_archive(zst_path, project_root=root, use_digest_for_ids=False)
            self.assertEqual(res.status, "completed")
            self.assertEqual(res.records_parsed, 2)
            self.assertTrue(res.reached_eof)

    def test_csv_json_and_sqlite_profilers(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            csv_path = root / "metrics.csv"
            csv_path.write_text("id,score\na,10\nb,-2\nc,bad\nd,\n", encoding="utf-8")
            prof = profile_csv_file(csv_path, project_root=root)
            self.assertEqual(prof.record_count, 4)
            self.assertEqual(prof.null_or_empty_counts, {"score": 1})
            num = detect_csv_numeric_inconsistencies(csv_path, ["score"])
            self.assertEqual(num["score"], {"valid": 2, "empty": 1, "non_numeric": 1, "negative": 1})

            json_path = root / "items.json"
            json_path.write_text('[{"id": "1"}, {"id": null}]', encoding="utf-8")
            jprof = profile_json_file(json_path, project_root=root)
            self.assertEqual(jprof.record_count, 2)
            self.assertEqual(jprof.null_or_empty_counts["id"], 1)

            db_path = root / "inter.sqlite"
            conn = sqlite3.connect(db_path)
            conn.executescript(
                """
                CREATE TABLE global_edges (
                    source_id TEXT NOT NULL, target_id TEXT NOT NULL, self_loop INTEGER NOT NULL,
                    total_weight INTEGER NOT NULL, post_comment_weight INTEGER NOT NULL,
                    comment_reply_weight INTEGER NOT NULL, deleted_count INTEGER NOT NULL,
                    active_months INTEGER NOT NULL, first_ts TEXT, last_ts TEXT,
                    PRIMARY KEY (source_id, target_id)
                ) WITHOUT ROWID;
                CREATE TABLE monthly_edges (
                    month TEXT NOT NULL, source_id TEXT NOT NULL, target_id TEXT NOT NULL,
                    interaction_type TEXT NOT NULL, self_loop INTEGER NOT NULL,
                    weight INTEGER NOT NULL, deleted_count INTEGER NOT NULL,
                    first_ts TEXT, last_ts TEXT,
                    PRIMARY KEY (month, source_id, target_id, interaction_type)
                ) WITHOUT ROWID;
                CREATE TABLE weekly_edges (
                    iso_week TEXT NOT NULL, source_id TEXT NOT NULL, target_id TEXT NOT NULL,
                    interaction_type TEXT NOT NULL, self_loop INTEGER NOT NULL, weight INTEGER NOT NULL,
                    PRIMARY KEY (iso_week, source_id, target_id, interaction_type)
                ) WITHOUT ROWID;
                CREATE TABLE node_degrees (
                    agent_id TEXT PRIMARY KEY, out_degree INTEGER NOT NULL, in_degree INTEGER NOT NULL,
                    out_weight INTEGER NOT NULL, in_weight INTEGER NOT NULL, self_loop_weight INTEGER NOT NULL
                ) WITHOUT ROWID;
                INSERT INTO global_edges VALUES ('a','b',0,3,2,1,0,1,'2026-02-01T00:00:00Z','2026-02-02T00:00:00Z');
                INSERT INTO monthly_edges VALUES ('2026-02','a','b','post_comment',0,2,0,'2026-02-01T00:00:00Z','2026-02-01T00:00:00Z');
                INSERT INTO monthly_edges VALUES ('2026-02','a','b','comment_reply',0,1,0,'2026-02-02T00:00:00Z','2026-02-02T00:00:00Z');
                INSERT INTO weekly_edges VALUES ('2026-W05','a','b','post_comment',0,2);
                INSERT INTO weekly_edges VALUES ('2026-W06','a','b','comment_reply',0,1);
                INSERT INTO node_degrees VALUES ('a',1,0,3,0,0),('b',0,1,0,3,0);
                """
            )
            conn.commit()
            conn.close()

            sprof = profile_sqlite_file(db_path, project_root=root)
            self.assertEqual(sprof.table_counts["global_edges"], 1)
            inter = audit_interactions_database(db_path, project_root=root)
            self.assertTrue(inter["reconciliation"]["global_eq_monthly_events"])
            self.assertTrue(inter["reconciliation"]["global_eq_weekly_events"])
            self.assertTrue(inter["reconciliation"]["node_out_eq_in_weight"])
            self.assertEqual(inter["reconciliation"]["node_total_vs_global_events_diff"], 0)

    def test_referential_integrity_entity_linkage_and_sufficiency(self) -> None:
        rec = reconcile_id_sets("test", "src", ["a", "b", "c"], "tgt", ["b", "c", "d"])
        self.assertEqual(rec.matched_count, 2)
        self.assertEqual(rec.source_only_count, 1)
        self.assertEqual(rec.target_only_count, 1)

        num = summarize_numeric_reconciliation("counts", "raw", 10, "cleaned", 8, explanation="filtered")
        self.assertEqual(num["difference"], -2)
        self.assertEqual(num["status"], "difference_observed")

        uuid_ok = "12345678-1234-5678-1234-567812345678"
        self.assertTrue(is_valid_uuid(uuid_ok))
        self.assertFalse(is_valid_uuid("not-a-uuid"))
        id_prof = assess_identifier_column("agents", "agent_id", [uuid_ok, uuid_ok, "", "bad"], expect_uuid=True)
        self.assertEqual(id_prof.duplicate_rows, 1)
        self.assertEqual(id_prof.missing_rows, 1)
        self.assertEqual(id_prof.valid_uuid_rows, 2)
        self.assertEqual(id_prof.invalid_uuid_rows, 1)

        item = InvestigationSufficiency(
            area_code="A",
            area_name="Independent agent economies",
            category="primary",
            classification="PARTIALLY SUFFICIENT",
            research_objective="Test objective",
            required_evidence=("tx",),
            available_datasets=("posts",),
            relevant_fields=("id",),
            temporal_coverage="2026-02..2026-10",
            entity_linkage_readiness="partial",
            data_quality_limitations=("no ledger",),
            missing_evidence=("settlement",),
            enabled_methods=("descriptive",),
            supported_claims=("advertised offers",),
            unsupported_claims=("completed sales",),
            required_external_evidence=("on-chain receipts",),
            evidentiary_rationale="Offers exist without settlement proof.",
        )
        self.assertEqual(summarize_sufficiency_counts([item])["PARTIALLY SUFFICIENT"], 1)

    def test_checkpoint_log_recovery_and_readonly_guard(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            paths = ProjectPaths.from_root(root)
            ckpt = AuditCheckpointLog(paths.outputs_dir / "data_audit" / "ckpt.jsonl", paths=paths)
            ckpt.record(
                AuditRunRecord(
                    relative_path="data/raw/a.csv",
                    status="completed",
                    records_processed=10,
                    reached_eof=True,
                )
            )
            reloaded = AuditCheckpointLog(ckpt.path, paths=paths)
            self.assertTrue(reloaded.is_completed("data/raw/a.csv"))
            self.assertFalse(reloaded.is_completed("data/raw/b.csv"))

            with self.assertRaises(ReadOnlyViolationError):
                AuditCheckpointLog(paths.data_dir / "forbidden.jsonl", paths=paths)


if __name__ == "__main__":
    unittest.main()
