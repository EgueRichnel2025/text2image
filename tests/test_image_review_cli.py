from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from text2image.pipeline.image_review import VISUAL_CHECK_KEYS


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
        with tempfile.TemporaryDirectory() as tmp:
            checks_path = Path(tmp) / "checks.json"
            checks = {key: True for key in VISUAL_CHECK_KEYS}
            checks_path.write_text(json.dumps(checks), encoding="utf-8")
            argv.extend(["--visual-checks-json", str(checks_path)])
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
            visual_checks=checks,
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
            "--visual-checks-json", "/tmp/checks.json",
        ]
        with patch.object(sys, "argv", argv):
            with self.assertRaises(SystemExit) as raised:
                CLI.parse_args()
        self.assertEqual(raised.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
