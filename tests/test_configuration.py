"""Tests for typed configuration loading, precedence, and validation."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from jasyn.configuration.settings import load_settings
from jasyn.core.exceptions import ConfigurationError


class TestConfiguration(unittest.TestCase):
    def _make_root(self, tmp: str) -> Path:
        root = Path(tmp) / "proj"
        root.mkdir(parents=True)
        return root

    def test_default_settings_valid(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = self._make_root(tmp)
            settings = load_settings(project_root=root, environ={})
            self.assertEqual(settings.environment, "development")
            self.assertEqual(settings.logging.level, "INFO")
            self.assertTrue(settings.storage.sqlite_immutable)
            self.assertEqual(settings.paths.data_dir, (root / "data").resolve())
            self.assertEqual(settings.paths.outputs_dir, (root / "outputs").resolve())

    def test_json_config_and_env_override_precedence(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = self._make_root(tmp)
            cfg_file = root / "config.json"
            cfg_file.write_text(
                json.dumps(
                    {
                        "environment": "research",
                        "logging": {"level": "DEBUG", "json_format": True},
                        "storage": {"allow_malformed_jsonl": True},
                    }
                ),
                encoding="utf-8",
            )
            settings = load_settings(
                project_root=root,
                config_file=cfg_file,
                environ={"JASYN_LOG_LEVEL": "WARNING"},
            )
            self.assertEqual(settings.environment, "research")
            self.assertEqual(settings.logging.level, "WARNING")
            self.assertTrue(settings.logging.json_format)
            self.assertTrue(settings.storage.allow_malformed_jsonl)

    def test_toml_config_loading(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = self._make_root(tmp)
            cfg_file = root / "settings.toml"
            cfg_file.write_text(
                'environment = "testing"\n[logging]\nlevel = "ERROR"\n',
                encoding="utf-8",
            )
            settings = load_settings(project_root=root, config_file=cfg_file, environ={})
            self.assertEqual(settings.environment, "testing")
            self.assertEqual(settings.logging.level, "ERROR")

    def test_invalid_environment_and_level_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = self._make_root(tmp)
            with self.assertRaises(ConfigurationError):
                load_settings(project_root=root, environ={"JASYN_ENVIRONMENT": "bogus"})
            with self.assertRaises(ConfigurationError):
                load_settings(project_root=root, environ={"JASYN_LOG_LEVEL": "TRACE"})

    def test_outputs_inside_data_dir_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = self._make_root(tmp)
            with self.assertRaises(ConfigurationError):
                load_settings(
                    project_root=root,
                    environ={"JASYN_OUTPUTS_DIR": "data/derived_bad"},
                )

    def test_missing_config_file_and_unknown_section_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = self._make_root(tmp)
            with self.assertRaises(ConfigurationError):
                load_settings(project_root=root, config_file=root / "missing.json", environ={})
            bad_cfg = root / "bad.json"
            bad_cfg.write_text(json.dumps({"unknown_section": {}}), encoding="utf-8")
            with self.assertRaises(ConfigurationError):
                load_settings(project_root=root, config_file=bad_cfg, environ={})

    def test_invalid_boolean_and_encoding_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = self._make_root(tmp)
            with self.assertRaises(ConfigurationError):
                load_settings(project_root=root, environ={"JASYN_LOG_JSON": "maybe"})
            with self.assertRaises(ConfigurationError):
                load_settings(
                    project_root=root,
                    environ={},
                    overrides={"storage": {"csv_encoding": "not-a-real-codec"}},
                )

    def test_invalid_chunk_size_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = self._make_root(tmp)
            with self.assertRaises(ConfigurationError):
                load_settings(
                    project_root=root,
                    environ={},
                    overrides={"storage": {"jsonl_chunk_size_bytes": 0}},
                )


if __name__ == "__main__":
    unittest.main()
