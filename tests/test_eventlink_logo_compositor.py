from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image, ImageDraw

from text2image.composition.branding import (
    LogoCompositionError,
    compose_approved_artifact_logo,
    compose_eventlink_logo,
)
from text2image.pipeline.image_review import ImageReviewError as LogoCompositionReviewError
from text2image.pipeline import (
    plan_opportunity,
    record_factual_review,
    record_image_review,
    validate_image_review,
)

from text2image.pipeline.image_review import VISUAL_CHECK_KEYS


def sample_source() -> dict:
    return {
        "opportunity_id": "TI-OPP-997",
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


class LogoOverlayUnitTests(unittest.TestCase):
    def setUp(self):
        self.base = Image.new("RGB", (400, 225), (30, 45, 60))
        self.logo = Image.new("RGBA", (100, 50), (0, 0, 0, 0))
        draw = ImageDraw.Draw(self.logo)
        draw.rectangle((10, 5, 90, 45), fill=(255, 107, 26, 255))

    def test_default_composition_places_logo_at_bottom_right(self):
        output = compose_eventlink_logo(self.base, self.logo)
        self.assertEqual(output.mode, "RGB")
        changed = [
            (x, y)
            for y in range(output.height)
            for x in range(output.width)
            if output.getpixel((x, y)) != self.base.getpixel((x, y))
        ]
        self.assertTrue(changed)
        self.assertGreater(min(x for x, _ in changed), 300)
        self.assertGreater(min(y for _, y in changed), 175)
        self.assertLess(max(x for x, _ in changed), 400)
        self.assertLess(max(y for _, y in changed), 225)

    def test_bottom_left_position_is_supported(self):
        output = compose_eventlink_logo(self.base, self.logo, position="bottom-left")
        changed = [
            (x, y)
            for y in range(output.height)
            for x in range(output.width)
            if output.getpixel((x, y)) != self.base.getpixel((x, y))
        ]
        self.assertLess(max(x for x, _ in changed), 100)
        self.assertGreater(min(y for _, y in changed), 175)

    def test_logo_aspect_ratio_is_preserved(self):
        output = compose_eventlink_logo(
            self.base, self.logo, max_width_ratio=0.20, max_height_ratio=0.20
        )
        changed = [
            (x, y)
            for y in range(output.height)
            for x in range(output.width)
            if output.getpixel((x, y)) != self.base.getpixel((x, y))
        ]
        width = max(x for x, _ in changed) - min(x for x, _ in changed) + 1
        height = max(y for _, y in changed) - min(y for _, y in changed) + 1
        self.assertAlmostEqual(width / height, 2.0, delta=0.08)

    def test_opacity_is_applied_to_logo_alpha(self):
        opaque = compose_eventlink_logo(self.base, self.logo, opacity=1.0)
        translucent = compose_eventlink_logo(self.base, self.logo, opacity=0.5)
        opaque_pixel = max(
            (opaque.getpixel((x, y)) for y in range(225) for x in range(400)),
            key=lambda pixel: pixel[0],
        )
        translucent_pixel = max(
            (translucent.getpixel((x, y)) for y in range(225) for x in range(400)),
            key=lambda pixel: pixel[0],
        )
        self.assertGreater(opaque_pixel[0], translucent_pixel[0])

    def test_transparent_padding_is_cropped_before_scaling(self):
        padded = Image.new("RGBA", (200, 100), (0, 0, 0, 0))
        ImageDraw.Draw(padded).rectangle((80, 35, 120, 65), fill=(255, 107, 26, 255))
        output = compose_eventlink_logo(
            self.base, padded, max_width_ratio=0.20, max_height_ratio=0.20
        )
        changed = [
            (x, y)
            for y in range(output.height)
            for x in range(output.width)
            if output.getpixel((x, y)) != self.base.getpixel((x, y))
        ]
        width = max(x for x, _ in changed) - min(x for x, _ in changed) + 1
        height = max(y for _, y in changed) - min(y for _, y in changed) + 1
        self.assertAlmostEqual(width / height, 40 / 30, delta=0.1)

    def test_transparent_logo_is_rejected(self):
        blank = Image.new("RGBA", (20, 10), (0, 0, 0, 0))
        with self.assertRaisesRegex(LogoCompositionError, "no_visible_pixels"):
            compose_eventlink_logo(self.base, blank)

    def test_invalid_position_and_parameters_are_rejected(self):
        with self.assertRaisesRegex(LogoCompositionError, "position_must_be"):
            compose_eventlink_logo(self.base, self.logo, position="top-right")
        with self.assertRaisesRegex(LogoCompositionError, "max_width_ratio_out_of_range"):
            compose_eventlink_logo(self.base, self.logo, max_width_ratio=0.8)
        with self.assertRaisesRegex(LogoCompositionError, "opacity_must_be"):
            compose_eventlink_logo(self.base, self.logo, opacity=0)


class ApprovedArtifactLogoCompositionTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        self.artifact_dir = plan_opportunity(
            sample_source(),
            FakePlanner(),
            output_dir=self.root / "pipeline",
            run_id="logo-test",
        ).artifact_dir
        record_factual_review(
            self.artifact_dir,
            decision="approved",
            reviewer="Source Reviewer",
            notes="The source and plan were checked.",
            evidence_references=["https://example.org/call"],
        )

        self.image_dir = self.artifact_dir / "images"
        self.image_dir.mkdir()
        self.raw_path = self.image_dir / "TI-OPP-997.png"
        Image.new("RGB", (1024, 576), (30, 45, 60)).save(self.raw_path, format="PNG")
        self.metadata_path = self.raw_path.with_suffix(".json")
        manifest = json.loads((self.artifact_dir / "manifest.json").read_text())
        prompt = (self.artifact_dir / "generation_prompt.txt").read_text().rstrip("\n")
        metadata = {
            "opportunity_id": "TI-OPP-997",
            "model_id": "Tongyi-MAI/Z-Image-Turbo",
            "model_revision": "test-revision",
            "seed": 20261227,
            "width_actual": 1024,
            "height_actual": 576,
            "prompt": prompt,
            "output_path": str(self.raw_path.resolve()),
            "factual_review_sha256": manifest["factual_review_record"]["sha256"],
        }
        self.metadata_path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + "\n")
        manifest["status"] = "image_generated"
        manifest["stages"]["image_generation"] = "completed"
        manifest["image_generation"] = {
            "model_id": "Tongyi-MAI/Z-Image-Turbo",
            "images": [{
                "path": str(self.raw_path.resolve()),
                "sha256": hashlib.sha256(self.raw_path.read_bytes()).hexdigest(),
                "metadata_path": str(self.metadata_path.resolve()),
                "metadata_sha256": hashlib.sha256(self.metadata_path.read_bytes()).hexdigest(),
            }],
        }
        (self.artifact_dir / "manifest.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n"
        )
        self.logo_path = self.root / "official-eventlink-logo.png"
        create_logo(self.logo_path)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_approved_image_gets_separate_branded_output_and_manifest(self):
        raw_hash_before = hashlib.sha256(self.raw_path.read_bytes()).hexdigest()
        record = compose_approved_artifact_logo(
            self.artifact_dir, self.logo_path, position="bottom-left"
        )
        final_path = Path(record["images"][0]["path"])
        final_metadata_path = Path(record["images"][0]["metadata_path"])
        self.assertTrue(final_path.is_file())
        self.assertTrue(final_metadata_path.is_file())
        self.assertEqual(hashlib.sha256(self.raw_path.read_bytes()).hexdigest(), raw_hash_before)
        self.assertNotEqual(final_path, self.raw_path)

        manifest = json.loads((self.artifact_dir / "manifest.json").read_text())
        self.assertEqual(manifest["stages"]["image_composition"], "completed")
        self.assertEqual(manifest["image_composition"]["logo_position"], "bottom-left")
        self.assertEqual(record["source_image_sha256"], raw_hash_before)

        final_metadata = json.loads(final_metadata_path.read_text())
        self.assertTrue(final_metadata["logo_composited"])
        self.assertEqual(final_metadata["source_image_sha256"], raw_hash_before)
        expected_logo_hash = hashlib.sha256(self.logo_path.read_bytes()).hexdigest()
        self.assertEqual(final_metadata["logo_asset_sha256"], expected_logo_hash)
        with Image.open(final_path) as image:
            self.assertEqual(image.size, (1024, 576))

    def test_final_image_review_targets_composited_output(self):
        record = compose_approved_artifact_logo(self.artifact_dir, self.logo_path)
        final_path = Path(record["images"][0]["path"])
        review = record_image_review(
            self.artifact_dir,
            reviewer="Visual QA",
            factual_fidelity="pass",
            factual_notes="The image introduces no unsupported opportunity facts.",
            visual_quality="pass",
            visual_notes="The illustration and the official brand mark are clear.",
            visual_checks={key: True for key in VISUAL_CHECK_KEYS},
        )
        verified = validate_image_review(self.artifact_dir)
        self.assertEqual(review["image"]["path"], str(final_path))
        self.assertTrue(review["image"]["logo_composited"])
        self.assertTrue(verified["image"]["logo_composited"])
        self.assertEqual(
            verified["image"]["logo_asset_sha256"],
            hashlib.sha256(self.logo_path.read_bytes()).hexdigest(),
        )

    def test_changed_logo_invalidates_composited_image_review(self):
        compose_approved_artifact_logo(self.artifact_dir, self.logo_path)
        record_image_review(
            self.artifact_dir,
            reviewer="Visual QA",
            factual_fidelity="pass",
            factual_notes="No unsupported details.",
            visual_quality="pass",
            visual_notes="Clear composition.",
            visual_checks={key: True for key in VISUAL_CHECK_KEYS},
        )
        create_logo(self.logo_path)
        self.logo_path.write_bytes(self.logo_path.read_bytes() + b"changed")
        with self.assertRaisesRegex(LogoCompositionReviewError, "logo_asset_hash_mismatch"):
            validate_image_review(self.artifact_dir)

    def test_second_logo_composition_cannot_overwrite_first(self):
        compose_approved_artifact_logo(self.artifact_dir, self.logo_path)
        with self.assertRaisesRegex(LogoCompositionError, "already_recorded"):
            compose_approved_artifact_logo(self.artifact_dir, self.logo_path)

    def test_changed_raw_image_is_rejected(self):
        self.raw_path.write_bytes(b"tampered")
        with self.assertRaisesRegex(LogoCompositionError, "generated_image_hash_mismatch"):
            compose_approved_artifact_logo(self.artifact_dir, self.logo_path)

    def test_missing_logo_asset_is_rejected(self):
        with self.assertRaisesRegex(LogoCompositionError, "logo_asset_missing"):
            compose_approved_artifact_logo(self.artifact_dir, self.root / "missing.png")

    def test_non_16_9_source_is_rejected(self):
        Image.new("RGB", (800, 600), (0, 0, 0)).save(self.raw_path, format="PNG")
        manifest = json.loads((self.artifact_dir / "manifest.json").read_text())
        raw_hash = hashlib.sha256(self.raw_path.read_bytes()).hexdigest()
        manifest["image_generation"]["images"][0]["sha256"] = raw_hash
        (self.artifact_dir / "manifest.json").write_text(json.dumps(manifest))
        with self.assertRaisesRegex(LogoCompositionError, "must_be_landscape_16_9"):
            compose_approved_artifact_logo(self.artifact_dir, self.logo_path)


class LogoCompositionCliTests(unittest.TestCase):
    def test_cli_forwards_parameters(self):
        script = (
            Path(__file__).resolve().parents[1]
            / "scripts/pipeline/composite_eventlink_logo.py"
        )
        spec = importlib.util.spec_from_file_location("text2image_logo_cli_test", script)
        assert spec and spec.loader
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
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
                module,
                "compose_approved_artifact_logo",
                return_value={"status": "completed"},
            ) as compose:
                self.assertEqual(module.main(), 0)
        compose.assert_called_once_with(
            Path("/tmp/artifact"),
            Path("/tmp/logo.png"),
            position="bottom-left",
            max_width_ratio=0.18,
            max_height_ratio=0.12,
            margin_ratio=0.04,
            opacity=0.9,
        )

    def test_cli_rejects_top_position(self):
        script = (
            Path(__file__).resolve().parents[1]
            / "scripts/pipeline/composite_eventlink_logo.py"
        )
        spec = importlib.util.spec_from_file_location("text2image_logo_cli_parse_test", script)
        assert spec and spec.loader
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        with patch.object(sys, "argv", [
            "composite_eventlink_logo.py",
            "--artifact-dir", "/tmp/artifact",
            "--logo", "/tmp/logo.png",
            "--position", "top-right",
        ]):
            with self.assertRaises(SystemExit) as raised:
                module.parse_args()
        self.assertEqual(raised.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
