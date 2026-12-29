"""Tests for working-directory-independent path discovery and separation."""

from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from jasyn.core.exceptions import PathResolutionError, ReadOnlyViolationError
from jasyn.core.paths import PROJECT_ROOT_ENV_VAR, ProjectPaths, discover_project_root


class TestPaths(unittest.TestCase):
    def _create_mock_project(self, root: Path) -> None:
        root.mkdir(parents=True, exist_ok=True)
        (root / "pyproject.toml").write_text("[project]\nname='jasyn'\n", encoding="utf-8")
        pkg = root / "src" / "jasyn"
        pkg.mkdir(parents=True)
        (pkg / "__init__.py").write_text("", encoding="utf-8")

    def test_discover_root_from_nested_subdirectory(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "project"
            self._create_mock_project(root)
            nested = root / "a" / "b" / "c"
            nested.mkdir(parents=True)
            discovered = discover_project_root(nested)
            self.assertEqual(discovered, root.resolve())

    def test_discover_root_independent_of_cwd(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            original_cwd = Path.cwd()
            try:
                os.chdir(tmp)
                env = {k: v for k, v in os.environ.items() if k != PROJECT_ROOT_ENV_VAR}
                with mock.patch.dict(os.environ, env, clear=True):
                    discovered = discover_project_root()
                self.assertTrue((discovered / "pyproject.toml").exists())
                self.assertTrue((discovered / "src" / "jasyn" / "__init__.py").exists())
            finally:
                os.chdir(original_cwd)

    def test_discover_root_uses_env_var(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "env_proj"
            self._create_mock_project(root)
            with mock.patch.dict(os.environ, {PROJECT_ROOT_ENV_VAR: str(root)}):
                self.assertEqual(discover_project_root(), root.resolve())

    def test_discover_root_invalid_env_var_raises(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with mock.patch.dict(os.environ, {PROJECT_ROOT_ENV_VAR: tmp}):
                with self.assertRaises(PathResolutionError):
                    discover_project_root()

    def test_discover_root_missing_markers_raises(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, self.assertRaises(PathResolutionError):
            discover_project_root(Path(tmp))

    def test_read_only_vs_writable_separation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "jasyn_test"
            self._create_mock_project(root)
            paths = ProjectPaths.from_root(root)

            self.assertTrue(paths.is_read_only_path(paths.data_dir / "raw" / "posts.json"))
            self.assertFalse(paths.is_read_only_path(paths.derived_data_dir / "result.csv"))

            with self.assertRaises(ReadOnlyViolationError):
                paths.assert_writable(paths.data_dir / "processed" / "forbidden.csv")

            resolved = paths.assert_writable(paths.derived_data_dir / "ok.csv")
            self.assertEqual(resolved, (paths.derived_data_dir / "ok.csv").resolve())

    def test_ensure_output_directories_does_not_create_data_dir(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "jasyn_out"
            self._create_mock_project(root)
            paths = ProjectPaths.from_root(root)
            paths.ensure_output_directories()

            self.assertTrue(paths.derived_data_dir.is_dir())
            self.assertTrue(paths.logs_dir.is_dir())
            self.assertTrue(paths.provenance_dir.is_dir())
            self.assertFalse(paths.data_dir.exists())


if __name__ == "__main__":
    unittest.main()
