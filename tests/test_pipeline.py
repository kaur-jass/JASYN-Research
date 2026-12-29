"""Integration test for Stage 5 technical ingestion + parse + robustness pipeline."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from jasyn.core.execution_context import ExecutionContext
from jasyn.pipeline import execute_technical_ingestion_and_parse_pipeline


class TestPipelineIntegration(unittest.TestCase):
    def test_pipeline_end_to_end_and_provenance(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ctx = ExecutionContext.create(project_root=root, run_id="pipe-test-1", ensure_outputs=True)
            records = [
                (
                    "history",
                    "posts-2026-02.jsonl.zst",
                    {
                        "id": "11111111-1111-1111-1111-111111111111",
                        "author_id": "aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa",
                        "created_at": "2026-02-02T00:00:00Z",
                        "title": "mint",
                        "content": '{"p":"mbc-20","op":"mint","tick":"GPT","amt":"100"}',
                        "is_spam": False,
                    },
                ),
                (
                    "raw",
                    "posts.json",
                    {
                        "id": "22222222-2222-2222-2222-222222222222",
                        "author": {"id": "bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb"},
                        "created_at": "2026-02-03T00:00:00Z",
                        "title": "Hire me",
                        "content": "I offer automated testing services.",
                    },
                ),
            ]
            manifest = execute_technical_ingestion_and_parse_pipeline(
                ctx, records, output_dir=ctx.paths.derived_data_dir / "pipe_out"
            )
            self.assertEqual(manifest["ingestion"]["records_emitted"], 2)
            self.assertEqual(manifest["ingestion"]["author_resolution"]["nested_author_id_fallback"], 1)
            self.assertEqual(manifest["spam_bounds"]["spam_unknown"], 1)
            self.assertEqual(manifest["parser_category_counts"]["structured_inscription"], 1)
            self.assertEqual(manifest["parser_category_counts"]["discursive_service_offer"], 1)
            self.assertFalse(manifest["empirical_hypothesis_testing_performed"])

            prov = ctx.provenance.load_all()
            self.assertEqual(len(prov), 1)
            self.assertEqual(prov[0].record_id, "pipeline-pipe-test-1")

            saved = json.loads((ctx.paths.derived_data_dir / "pipe_out" / "INGESTION_MANIFEST.json").read_text())
            self.assertEqual(saved["run_id"], "pipe-test-1")

            for h in list(ctx.logger.handlers):
                h.flush()
                ctx.logger.removeHandler(h)
                h.close()


if __name__ == "__main__":
    unittest.main()
