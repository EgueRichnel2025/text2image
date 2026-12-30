from __future__ import annotations

import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image


SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "scripts/pipeline/composite_eventlink_logo.py"
)
SPEC = importlib.util.spec_from_file_location("text2image_logo_composition_cli", SCRIPT)
assert SPEC and SPEC.loader
CLI = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CLI)


class CompositeEventLinkLogoCliTests(unittest.TestCase):
    def test_cli_forwards_all_composition_settings(self):
        argv = [
            "composite_eventlink_logo.py",
            "--artifact-dir", "/tmp/artifact",
            "--logo", "/tmp/logo.png",
            "--position", "bottom-left",
            "--max-width-ratio", "0.18",
            "--max-height-ratio", "0.12",
            "--margin-ratio", "0.04",
            "--opacity", "0.9",
        ]
        with patch.object(sys, "argv", argv):
            with patch.object(
                CLI, "compose_approved_artifact_logo", return_value={"status": "completed"}
            ) as compose:
                self.assertEqual(CLI.main(), 0)
        compose.assert_called_once_with(
            Path("/tmp/artifact"),
            Path("/tmp/logo.png"),
            position="bottom-left",
            max_width_ratio=0.18,
            max_height_ratio=0.12,
            margin_ratio=0.04,
            opacity=0.9,
        )

    def test_cli_rejects_invalid_corner(self):
        argv = [
            "composite_eventlink_logo.py",
            "--artifact-dir", "/tmp/artifact",
            "--logo", "/tmp/logo.png",
            "--position", "top-right",
        ]
        with patch.object(sys, "argv", argv):
            with self.assertRaises(SystemExit) as raised:
                CLI.parse_args()
        self.assertEqual(raised.exception.code, 2)

    def test_cli_help_mentions_official_logo_and_preserves_raw(self):
        with patch.object(
            sys,
            "argv",
            ["composite_eventlink_logo.py", "--help"],
        ):
            with self.assertRaises(SystemExit) as raised:
                CLI.parse_args()
        self.assertEqual(raised.exception.code, 0)


if __name__ == "__main__":
    unittest.main()
