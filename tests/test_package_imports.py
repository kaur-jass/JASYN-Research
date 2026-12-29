"""Tests for package imports and absence of circular import issues."""

from __future__ import annotations

import os
import subprocess
import sys
import unittest
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parents[1] / "src"


class TestPackageImports(unittest.TestCase):
    def test_imports_in_isolated_orders(self) -> None:
        modules = [
            "jasyn",
            "jasyn.core",
            "jasyn.core.execution_context",
            "jasyn.configuration",
            "jasyn.storage",
        ]
        env = os.environ.copy()
        env["PYTHONPATH"] = str(SRC_DIR)
        for module in modules:
            with self.subTest(module=module):
                proc = subprocess.run(
                    [sys.executable, "-c", f"import {module}"],
                    env=env,
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(
                    proc.returncode,
                    0,
                    msg=f"Failed importing {module}: stdout={proc.stdout!r}, stderr={proc.stderr!r}",
                )

    def test_version_exposed(self) -> None:
        import jasyn

        self.assertIsInstance(jasyn.__version__, str)
        self.assertTrue(jasyn.__version__)


if __name__ == "__main__":
    unittest.main()
