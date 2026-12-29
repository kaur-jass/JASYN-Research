"""Tests for ExecutionContext assembly and metadata."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from jasyn.core.execution_context import ExecutionContext


class TestExecutionContext(unittest.TestCase):
    def test_create_context_with_temp_project_root(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ctx = ExecutionContext.create(
                project_root=root,
                run_id="ctx-test-1",
                enable_file_logging=True,
                ensure_outputs=True,
            )
            self.assertEqual(ctx.run_id, "ctx-test-1")
            self.assertTrue(ctx.paths.derived_data_dir.is_dir())
            self.assertTrue(ctx.paths.logs_dir.is_dir())
            self.assertTrue(ctx.paths.provenance_dir.is_dir())
            self.assertFalse(ctx.paths.data_dir.exists())

            meta = ctx.metadata()
            self.assertEqual(meta["run_id"], "ctx-test-1")
            self.assertEqual(meta["environment"], "development")

            for handler in list(ctx.logger.handlers):
                handler.flush()
                ctx.logger.removeHandler(handler)
                handler.close()


if __name__ == "__main__":
    unittest.main()
