"""Tests for structured logging, file handlers, and sensitive-field redaction."""

from __future__ import annotations

import io
import json
import tempfile
import unittest
from pathlib import Path

from jasyn.core.logging import REDACTED_VALUE, configure_logging, get_logger, redact_value


class TestLogging(unittest.TestCase):
    def test_redact_nested_mapping_and_inline_tokens(self) -> None:
        payload = {
            "event": "review_loaded",
            "reviewer_id": "SECRET_REVIEWER_42",
            "nested": {"unblinding_key": "KEY_XYZ", "safe_count": 10},
            "note": "reviewer_name=Alice token=abc123 ok=yes",
        }
        redacted = redact_value(payload)
        self.assertEqual(redacted["reviewer_id"], REDACTED_VALUE)
        self.assertEqual(redacted["nested"]["unblinding_key"], REDACTED_VALUE)
        self.assertEqual(redacted["nested"]["safe_count"], 10)
        self.assertNotIn("Alice", redacted["note"])
        self.assertNotIn("abc123", redacted["note"])
        self.assertIn("ok=yes", redacted["note"])

    def test_json_file_and_console_logging_with_redaction(self) -> None:
        stream = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp:
            log_file = Path(tmp) / "logs" / "run.jsonl"
            logger = configure_logging(
                level="DEBUG",
                log_file=log_file,
                json_format=True,
                run_id="run-test-001",
                logger_name="jasyn_test_logger",
                console_stream=stream,
            )
            logger.info(
                "Loaded reviewer_id=SENSITIVE_ID",
                extra={"context": {"reviewer_email": "hidden@example.com", "records": 5}},
            )
            # Flush and close handlers cleanly for Windows temp cleanup.
            for handler in list(logger.handlers):
                handler.flush()
                logger.removeHandler(handler)
                handler.close()

            console_payload = json.loads(stream.getvalue().strip())
            file_payload = json.loads(log_file.read_text(encoding="utf-8").strip())
            for payload in (console_payload, file_payload):
                self.assertEqual(payload["run_id"], "run-test-001")
                self.assertEqual(payload["level"], "INFO")
                self.assertNotIn("SENSITIVE_ID", payload["message"])
                self.assertNotIn("hidden@example.com", json.dumps(payload))
                self.assertEqual(payload["context"]["records"], 5)

    def test_get_logger_namespaces_under_jasyn(self) -> None:
        self.assertEqual(get_logger("storage.sqlite").name, "jasyn.storage.sqlite")
        self.assertEqual(get_logger("jasyn.core").name, "jasyn.core")

    def test_invalid_level_raises(self) -> None:
        with self.assertRaises(ValueError):
            configure_logging(level="NOT_A_LEVEL", logger_name="jasyn_bad_level")


if __name__ == "__main__":
    unittest.main()
