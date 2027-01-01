from __future__ import annotations

import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from PIL import Image, ImageDraw

from text2image.composition import LogoCompositionError
from text2image.composition.branding import DEFAULT_EVENTLINK_APP_ICON
from text2image.pipeline import (
    ApprovedVisualRunError,
    plan_opportunity,
    preflight_approved_visual_run,
    record_factual_review,
    record_image_review,
    run_approved_visual_pipeline,
    validate_image_review,
)

from text2image.pipeline.image_review import VISUAL_CHECK_KEYS


def sample_source() -> dict:
    return {
        "opportunity_id": "TI-OPP-996",
        "title": "Concours d'innovation",
        "description": "Un concours destiné aux jeunes innovateurs.",
        "category": "Concours",
        "organizer": "Organisation de démonstration",
        "location": "En ligne",
        "target_audience": "Jeunes innovateurs",
        "source_reference": "https://example.org/call",
        "deadline": None,
        "notes": "Ne pas inventer de prix.",
    }


def valid_plan() -> dict:
    return {
        "visual_brief": {
            "main_subject": "Équipe de jeunes innovateurs",
            "scene": "Une petite équipe présente une idée dans un espace neutre.",
            "actors_and_objects": ["équipe", "ordinateur portable"],
            "action": "présenter une idée",
            "environment": "espace de démonstration neutre",
            "composition": "plan large avec une équipe au premier plan",
            "visual_style": "illustration éditoriale 3D semi-réaliste",
            "mood_and_lighting": "lumière naturelle douce et ambiance collaborative",
            "color_palette": "bleu profond et tons chauds",
            "must_include": ["équipe", "ordinateur"],
            "must_avoid": ["logo inventé", "texte lisible"],
            "factual_basis": ["concours destiné aux jeunes innovateurs"],
            "uncertainties": [],
        },
        "generation_prompt": (
            "Create a polished semi-realistic 3D editorial illustration in a wide 16:9 frame. "
            "Show a small team of young adults presenting a generic idea in a neutral space, "
            "with a laptop, deep blue and warm colors, and soft natural daylight. "
            "Do not include logos, readable text, dates or unsupported details."
        ),
        "rendering_constraints": {
            "aspect_ratio": "16:9",
            "text_policy": "No readable text or logos.",
            "logo_policy": "Official logos are added separately only from approved source files.",
            "factual_policy": "Do not invent unsupported facts.",
        },
    }


class FakePlanner:
    model_id = "fake-planner"
    adapter_dir = "fake-adapter"

    def generate_raw(self, user_input, *, max_new_tokens):
        return json.dumps(valid_plan(), ensure_ascii=False)


def create_logo(path: Path) -> None:
    logo = Image.new("RGBA", (180, 90), (0, 0, 0, 0))
    draw = ImageDraw.Draw(logo)
    draw.rounded_rectangle((20, 15, 160, 75), radius=16, fill=(255, 107, 26, 255))
    draw.ellipse((36, 29, 62, 55), fill=(255, 255, 255, 255))
    logo.save(path, format="PNG")


class ApprovedVisualRunTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        self.artifact_dir = plan_opportunity(
            sample_source(),
            FakePlanner(),
            output_dir=self.root / "pipeline",
            run_id="approved-visual-run-test",
        ).artifact_dir
        record_factual_review(
            self.artifact_dir,
            decision="approved",
            reviewer="Source Reviewer",
            notes="The source and visual plan were checked.",
            evidence_references=["https://example.org/call"],
        )
        self.logo_path = self.root / "official-eventlink-logo.png"
        create_logo(self.logo_path)

    def tearDown(self):
        self.temp_dir.cleanup()

    def fake_generation_runner(self, returncode: int = 0):
        def runner(command, *, cwd, check):
            self.assertFalse(check)
            self.assertEqual(Path(cwd), Path(__file__).resolve().parents[1])
            self.assertIn("--approved-artifact-dir", command)
            artifact = Path(command[command.index("--approved-artifact-dir") + 1])
            if returncode != 0:
                return SimpleNamespace(returncode=returncode)

            width = int(command[command.index("--width") + 1])
            height = int(command[command.index("--height") + 1])
            if "--output-dir" in command:
                output_dir = Path(command[command.index("--output-dir") + 1])
            else:
                output_dir = artifact / "images"
            output_dir.mkdir(parents=True, exist_ok=True)
            image_path = output_dir / "TI-OPP-996.png"
            Image.new("RGB", (width, height), (35, 50, 70)).save(
                image_path, format="PNG"
            )
            manifest = json.loads((artifact / "manifest.json").read_text())
            prompt = (artifact / "generation_prompt.txt").read_text().rstrip("\n")
            metadata = {
                "opportunity_id": "TI-OPP-996",
                "model_id": "Tongyi-MAI/Z-Image-Turbo",
                "model_revision": "test-revision",
                "seed": 20262223,
                "width_actual": width,
                "height_actual": height,
                "prompt": prompt,
                "output_path": str(image_path.resolve()),
                "factual_review_sha256": manifest["factual_review_record"]["sha256"],
            }
            metadata_path = image_path.with_suffix(".json")
            metadata_path.write_text(
                json.dumps(metadata, ensure_ascii=False, indent=2) + "\n"
            )
            manifest["status"] = "image_generated"
            manifest["stages"]["image_generation"] = "completed"
            manifest["image_generation"] = {
                "model_id": "Tongyi-MAI/Z-Image-Turbo",
                "approval_sha256": manifest["factual_review_record"]["sha256"],
                "output_dir": str(output_dir.resolve()),
                "images": [{
                    "path": str(image_path.resolve()),
                    "sha256": hashlib.sha256(image_path.read_bytes()).hexdigest(),
                    "metadata_path": str(metadata_path.resolve()),
                    "metadata_sha256": hashlib.sha256(metadata_path.read_bytes()).hexdigest(),
                }],
            }
            (artifact / "manifest.json").write_text(
                json.dumps(manifest, ensure_ascii=False, indent=2) + "\n"
            )
            return SimpleNamespace(returncode=0)

        return runner

    def test_preflight_checks_approval_logo_and_dimensions_without_gpu(self):
        result = preflight_approved_visual_run(self.artifact_dir, self.logo_path)
        self.assertEqual(result["opportunity_id"], "TI-OPP-996")
        self.assertEqual(result["reviewer"], "Source Reviewer")
        self.assertEqual(result["width"], 1024)
        self.assertEqual(result["height"], 576)
        self.assertEqual(
            result["factual_review_sha256"],
            json.loads((self.artifact_dir / "manifest.json").read_text())[
                "factual_review_record"
            ]["sha256"],
        )

    def test_preflight_defaults_to_the_approved_eventlink_app_icon(self):
        result = preflight_approved_visual_run(self.artifact_dir)
        self.assertEqual(Path(result["logo_path"]), DEFAULT_EVENTLINK_APP_ICON.resolve())
        self.assertEqual(result["brand_asset_type"], "application_icon_signature")
        self.assertEqual(result["brand_asset_source"], "EventLink/assets/images/EventLink_app_icon.png")
        self.assertEqual(result["max_width_ratio"], 0.085)
        self.assertEqual(result["max_height_ratio"], 0.10)
        self.assertEqual(result["margin_ratio"], 0.03)

    def test_default_app_icon_signature_provenance_is_recorded(self):
        result = run_approved_visual_pipeline(
            self.artifact_dir,
            command_runner=self.fake_generation_runner(),
        )
        self.assertEqual(result["status"], "pending_human_image_review")
        self.assertEqual(result["brand_asset_type"], "application_icon_signature")
        self.assertEqual(result["brand_usage"], "illustration_signature")
        metadata = json.loads(Path(result["final_image"]["metadata_path"]).read_text())
        self.assertEqual(metadata["brand_asset_type"], "application_icon_signature")
        self.assertEqual(metadata["brand_asset_source"], "EventLink/assets/images/EventLink_app_icon.png")
        self.assertEqual(metadata["brand_usage"], "illustration_signature")

    def test_preflight_rejects_unapproved_artifact(self):
        manifest_path = self.artifact_dir / "manifest.json"
        manifest = json.loads(manifest_path.read_text())
        manifest["status"] = "ready_for_factual_review"
        manifest_path.write_text(json.dumps(manifest))
        with self.assertRaisesRegex(
            ApprovedVisualRunError, "artifact_not_ready_for_generation"
        ):
            preflight_approved_visual_run(self.artifact_dir, self.logo_path)

    def test_preflight_rejects_missing_logo(self):
        with self.assertRaisesRegex(
            ApprovedVisualRunError, "official_logo_asset_missing"
        ):
            preflight_approved_visual_run(
                self.artifact_dir, self.root / "not-a-logo.png"
            )

    def test_preflight_rejects_non_16_9_dimensions(self):
        with self.assertRaisesRegex(
            ApprovedVisualRunError, "image_dimensions_must_be_16_9"
        ):
            preflight_approved_visual_run(
                self.artifact_dir, self.logo_path, width=1024, height=640
            )

    def test_preflight_rejects_invalid_logo_placement_and_scale(self):
        with self.assertRaisesRegex(
            ApprovedVisualRunError, "logo_position_must_be"
        ):
            preflight_approved_visual_run(
                self.artifact_dir, self.logo_path, position="top-right"
            )
        with self.assertRaisesRegex(
            ApprovedVisualRunError, "max_width_ratio_out_of_range"
        ):
            preflight_approved_visual_run(
                self.artifact_dir, self.logo_path, max_width_ratio=0.9
            )

    def test_preflight_rejects_corrupted_logo_file(self):
        broken_logo = self.root / "broken-logo.png"
        broken_logo.write_bytes(b"not an image")
        with self.assertRaisesRegex(
            ApprovedVisualRunError, "official_logo_asset_is_not_a_readable_image"
        ):
            preflight_approved_visual_run(self.artifact_dir, broken_logo)

    def test_successful_run_generates_composes_and_waits_for_human_review(self):
        result = run_approved_visual_pipeline(
            self.artifact_dir,
            self.logo_path,
            position="bottom-left",
            seed=123456,
            revision="pinned-test-revision",
            command_runner=self.fake_generation_runner(),
        )
        self.assertEqual(result["status"], "pending_human_image_review")
        self.assertEqual(result["stages"]["image_generation"], "completed")
        self.assertEqual(result["stages"]["logo_composition"], "completed")
        self.assertEqual(result["stages"]["human_image_review"], "pending")
        self.assertEqual(result["settings"]["seed_override"], 123456)
        self.assertEqual(result["settings"]["model_revision"], "pinned-test-revision")
        self.assertIn("--seed", result["generation_command"])
        self.assertIn("--revision", result["generation_command"])

        manifest = json.loads((self.artifact_dir / "manifest.json").read_text())
        self.assertEqual(manifest["stages"]["visual_pipeline"], "pending_human_image_review")
        self.assertEqual(manifest["stages"]["image_composition"], "completed")
        self.assertEqual(manifest["stages"]["image_review"], "pending_human_review")
        history = json.loads(
            (self.artifact_dir / "visual_pipeline_runs.json").read_text()
        )
        self.assertEqual(len(history["runs"]), 1)
        self.assertEqual(history["runs"][0]["run_id"], result["run_id"])

        final_image = Path(result["final_image"]["path"])
        self.assertTrue(final_image.is_file())
        review = record_image_review(
            self.artifact_dir,
            reviewer="Visual QA",
            factual_fidelity="pass",
            factual_notes="No unsupported opportunity claims appear in the illustration.",
            visual_quality="pass",
            visual_notes="The composition is clear and the supplied EventLink logo is legible.",
            visual_checks={key: True for key in VISUAL_CHECK_KEYS},
        )
        self.assertEqual(review["decision"], "approved")
        validated = validate_image_review(self.artifact_dir)
        self.assertTrue(validated["image"]["logo_composited"])
        self.assertEqual(validated["image"]["path"], str(final_image.resolve()))

    def test_custom_output_directory_is_forwarded_to_generation(self):
        custom_output = self.root / "custom-render-directory"
        result = run_approved_visual_pipeline(
            self.artifact_dir,
            self.logo_path,
            output_dir=custom_output,
            command_runner=self.fake_generation_runner(),
        )
        self.assertEqual(result["status"], "pending_human_image_review")
        self.assertIn("--output-dir", result["generation_command"])
        self.assertEqual(
            Path(result["final_image"]["path"]).parent,
            custom_output.resolve(),
        )

    def test_generation_failure_is_recorded_and_can_be_retried(self):
        failed = run_approved_visual_pipeline(
            self.artifact_dir,
            self.logo_path,
            command_runner=self.fake_generation_runner(returncode=1),
        )
        self.assertEqual(failed["status"], "generation_failed")
        manifest = json.loads((self.artifact_dir / "manifest.json").read_text())
        self.assertEqual(manifest["stages"]["image_review"], "blocked_generation_failed")
        self.assertEqual(manifest["stages"]["image_generation"], "failed")

        succeeded = run_approved_visual_pipeline(
            self.artifact_dir,
            self.logo_path,
            command_runner=self.fake_generation_runner(),
        )
        self.assertEqual(succeeded["status"], "pending_human_image_review")
        history = json.loads(
            (self.artifact_dir / "visual_pipeline_runs.json").read_text()
        )
        self.assertEqual(len(history["runs"]), 2)
        self.assertEqual(history["runs"][0]["status"], "generation_failed")
        self.assertEqual(history["runs"][1]["status"], "pending_human_image_review")

    def test_composition_failure_preserves_generated_image_and_can_be_retried(self):
        with patch(
            "text2image.pipeline.approved_visual_run.compose_approved_artifact_logo",
            side_effect=LogoCompositionError("simulated logo decode failure"),
        ):
            failed = run_approved_visual_pipeline(
                self.artifact_dir,
                self.logo_path,
                command_runner=self.fake_generation_runner(),
            )
        self.assertEqual(failed["status"], "composition_failed")
        failed_manifest = json.loads((self.artifact_dir / "manifest.json").read_text())
        self.assertEqual(failed_manifest["stages"]["image_generation"], "completed")
        self.assertEqual(failed_manifest["stages"]["image_composition"], "failed")
        raw_image = self.artifact_dir / "images/TI-OPP-996.png"
        self.assertTrue(raw_image.is_file())
        self.assertFalse((self.artifact_dir / "images/TI-OPP-996_eventlink.png").exists())

        succeeded = run_approved_visual_pipeline(
            self.artifact_dir,
            self.logo_path,
            position="bottom-right",
            command_runner=self.fake_generation_runner(),
        )
        self.assertEqual(succeeded["status"], "pending_human_image_review")

    def test_modified_final_png_is_not_accepted_as_ready_for_review(self):
        from text2image.pipeline import approved_visual_run as runner_module

        original_composer = runner_module.compose_approved_artifact_logo

        def compose_then_tamper(*args, **kwargs):
            result = original_composer(*args, **kwargs)
            final_path = Path(result["images"][0]["path"])
            final_path.write_bytes(b"tampered after composition")
            return result

        with patch.object(
            runner_module,
            "compose_approved_artifact_logo",
            side_effect=compose_then_tamper,
        ):
            result = run_approved_visual_pipeline(
                self.artifact_dir,
                self.logo_path,
                command_runner=self.fake_generation_runner(),
            )
        self.assertEqual(result["status"], "composition_failed")
        self.assertEqual(
            result["error"]["code"],
            "eventlink_logo_composition_failed",
        )
        self.assertIn("final_composited_image_hash_mismatch", result["error"]["message"])
        self.assertFalse((self.artifact_dir / "image_review.json").exists())

    def test_existing_composition_blocks_a_second_run(self):
        run_approved_visual_pipeline(
            self.artifact_dir,
            self.logo_path,
            command_runner=self.fake_generation_runner(),
        )
        with self.assertRaisesRegex(
            ApprovedVisualRunError, "logo_composition_already_exists"
        ):
            run_approved_visual_pipeline(
                self.artifact_dir,
                self.logo_path,
                command_runner=self.fake_generation_runner(),
            )

    def test_existing_human_review_blocks_new_production_run(self):
        run_approved_visual_pipeline(
            self.artifact_dir,
            self.logo_path,
            command_runner=self.fake_generation_runner(),
        )
        record_image_review(
            self.artifact_dir,
            reviewer="Visual QA",
            factual_fidelity="pass",
            factual_notes="The illustration does not claim unsupported facts.",
            visual_quality="pass",
            visual_notes="The image is usable.",
            visual_checks={key: True for key in VISUAL_CHECK_KEYS},
        )
        with self.assertRaisesRegex(
            ApprovedVisualRunError, "image_review_already_recorded"
        ):
            run_approved_visual_pipeline(
                self.artifact_dir,
                self.logo_path,
                command_runner=self.fake_generation_runner(),
            )

    def test_runner_oserror_is_recorded_as_generation_failure(self):
        def runner(*args, **kwargs):
            raise FileNotFoundError("test executable missing")

        result = run_approved_visual_pipeline(
            self.artifact_dir,
            self.logo_path,
            command_runner=runner,
        )
        self.assertEqual(result["status"], "generation_failed")
        self.assertEqual(result["generation_exception"]["type"], "FileNotFoundError")




if __name__ == "__main__":
    unittest.main()
