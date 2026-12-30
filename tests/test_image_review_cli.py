from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/pipeline/record_image_review.py"
SPEC = importlib.util.spec_from_file_location("text2image_record_image_review_cli", SCRIPT)
assert SPEC and SPEC.loader
CLI = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CLI)


class RecordImageReviewCliTests(unittest.TestCase):
    def test_cli_forwards_ratings_and_notes_to_review_service(self):
        expected = {"decision": "approved", "reviewer": "QA"}
        argv = [
            "record_image_review.py",
            "--artifact-dir", "/tmp/artifact",
            "--reviewer", "QA",
            "--factual-fidelity", "pass",
            "--factual-notes", "No unsupported claims.",
            "--visual-quality", "pass",
            "--visual-notes", "Clear usable composition.",
        ]
        with patch.object(sys, "argv", argv):
            with patch.object(CLI, "record_image_review", return_value=expected) as record:
                self.assertEqual(CLI.main(), 0)
        record.assert_called_once_with(
            Path("/tmp/artifact"),
            reviewer="QA",
            factual_fidelity="pass",
            factual_notes="No unsupported claims.",
            visual_quality="pass",
            visual_notes="Clear usable composition.",
        )

    def test_cli_requires_both_independent_ratings(self):
        argv = [
            "record_image_review.py",
            "--artifact-dir", "/tmp/artifact",
            "--reviewer", "QA",
            "--factual-fidelity", "pass",
            "--factual-notes", "No unsupported claims.",
            "--visual-quality", "invalid",
            "--visual-notes", "Not usable.",
        ]
        with patch.object(sys, "argv", argv):
            with self.assertRaises(SystemExit) as raised:
                CLI.parse_args()
        self.assertEqual(raised.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
