from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/environment/ensure_poster_fonts.py"
SPEC = importlib.util.spec_from_file_location("ensure_poster_fonts_test", SCRIPT)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class EnsurePosterFontsTests(unittest.TestCase):
    def test_existing_four_style_font_family_is_accepted_without_install(self):
        with tempfile.TemporaryDirectory() as tmp:
            font_file = Path(tmp) / "font.ttf"
            font_file.write_bytes(b"test-font-placeholder")
            fake_font = SimpleNamespace(path=str(font_file))
            with (
                patch.object(MODULE, "_font", return_value=fake_font),
                patch.object(MODULE, "_install_system_fonts") as install,
            ):
                result = MODULE.ensure_poster_fonts()
            self.assertEqual(set(result), {"regular", "bold", "italic", "bold_italic"})
            self.assertTrue(all(value == str(font_file.resolve()) for value in result.values()))
            install.assert_not_called()

    def test_missing_fonts_trigger_system_font_install_then_revalidation(self):
        with tempfile.TemporaryDirectory() as tmp:
            font_file = Path(tmp) / "font.ttf"
            font_file.write_bytes(b"test-font-placeholder")
            fake_font = SimpleNamespace(path=str(font_file))
            with (
                patch.object(
                    MODULE, "_font",
                    side_effect=[MODULE.PosterCompositionError("missing") for _ in range(4)]
                    + [fake_font for _ in range(4)],
                ),
                patch.object(MODULE, "_install_system_fonts") as install,
            ):
                result = MODULE.ensure_poster_fonts()
            install.assert_called_once()
            self.assertEqual(set(result), {"regular", "bold", "italic", "bold_italic"})

    def test_font_install_failure_stops_before_model_execution_with_clear_error(self):
        with (
            patch.object(MODULE, "_font", side_effect=MODULE.PosterCompositionError("missing")),
            patch.object(MODULE, "_install_system_fonts", side_effect=PermissionError("no root")),
        ):
            with self.assertRaisesRegex(RuntimeError, "font setup failed before model download"):
                MODULE.ensure_poster_fonts()


if __name__ == "__main__":
    unittest.main()
