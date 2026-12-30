from __future__ import annotations

import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image


class ApprovedVisualRunCliTests(unittest.TestCase):
    def setUp(self):
        script = (
            Path(__file__).resolve().parents[1]
            / "scripts/pipeline/run_approved_visual_pipeline.py"
        )
        spec = importlib.util.spec_from_file_location(
            "text2image_approved_visual_run_cli", script
        )
        assert spec and spec.loader
        self.module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.module)

    def test_cli_preflight_only_does_not_start_generation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            artifact = root / "artifact"
            artifact.mkdir()
            logo = root / "logo.png"
            Image.new("RGBA", (100, 50), (255, 107, 26, 255)).save(logo)
            with patch.object(
                self.module,
                "preflight_approved_visual_run",
                return_value={"opportunity_id": "TI-OPP-996"},
            ) as preflight:
                with patch.object(
                    self.module,
                    "run_approved_visual_pipeline",
                ) as run:
                    with patch.object(
                        sys,
                        "argv",
                        [
                            "run_approved_visual_pipeline.py",
                            "--artifact-dir", str(artifact),
                            "--logo", str(logo),
                            "--preflight-only",
                        ],
                    ):
                        self.assertEqual(self.module.main(), 0)
            preflight.assert_called_once()
            run.assert_not_called()

    def test_cli_passes_logo_and_composition_options(self):
        with patch.object(
            self.module,
            "run_approved_visual_pipeline",
            return_value={"status": "pending_human_image_review"},
        ) as run:
            with patch.object(
                sys,
                "argv",
                [
                    "run_approved_visual_pipeline.py",
                    "--artifact-dir", "/tmp/artifact",
                    "--logo", "/tmp/logo.png",
                    "--position", "bottom-left",
                    "--seed", "55",
                ],
            ):
                self.assertEqual(self.module.main(), 0)
        run.assert_called_once_with(
            Path("/tmp/artifact"),
            Path("/tmp/logo.png"),
            position="bottom-left",
            max_width_ratio=0.16,
            max_height_ratio=0.14,
            margin_ratio=0.035,
            opacity=1.0,
            width=1024,
            height=576,
            seed=55,
            revision=None,
            output_dir=None,
        )

    def test_cli_returns_failure_for_generation_or_composition_failure(self):
        with patch.object(
            self.module,
            "run_approved_visual_pipeline",
            return_value={"status": "composition_failed"},
        ):
            with patch.object(
                sys,
                "argv",
                [
                    "run_approved_visual_pipeline.py",
                    "--artifact-dir", "/tmp/artifact",
                    "--logo", "/tmp/logo.png",
                ],
            ):
                self.assertEqual(self.module.main(), 2)


if __name__ == "__main__":
    unittest.main()
