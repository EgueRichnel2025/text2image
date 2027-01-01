from __future__ import annotations

import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from text2image.pipeline import (
    ImageReviewError,
    plan_opportunity,
    record_factual_review,
    record_image_review,
    validate_image_review,
)

from text2image.pipeline.image_review import VISUAL_CHECK_DESCRIPTIONS, VISUAL_CHECK_KEYS


def sample_source() -> dict:
    return {
        "opportunity_id": "TI-OPP-998",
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


class ImageReviewTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.artifact_dir = plan_opportunity(
            sample_source(),
            FakePlanner(),
            output_dir=Path(self.temp_dir.name) / "pipeline",
            run_id="image-review-test",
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
        self.image_path = self.image_dir / "TI-OPP-998.png"
        self.metadata_path = self.image_path.with_suffix(".json")
        png_header = (
            b"\x89PNG\r\n\x1a\n"
            + (13).to_bytes(4, "big")
            + b"IHDR"
            + (1024).to_bytes(4, "big")
            + (576).to_bytes(4, "big")
        )
        self.image_path.write_bytes(png_header + b"fake-image-payload")

        manifest = json.loads((self.artifact_dir / "manifest.json").read_text(encoding="utf-8"))
        prompt_path = self.artifact_dir / "generation_prompt.txt"
        prompt = prompt_path.read_text(encoding="utf-8").rstrip("\n")
        metadata = {
            "opportunity_id": "TI-OPP-998",
            "model_id": "Tongyi-MAI/Z-Image-Turbo",
            "model_revision": "test-revision",
            "seed": 20261227,
            "width_actual": 1024,
            "height_actual": 576,
            "prompt": prompt,
            "output_path": str(self.image_path.resolve()),
            "factual_review_sha256": manifest["factual_review_record"]["sha256"],
        }
        self.metadata_path.write_text(
            json.dumps(metadata, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        manifest["status"] = "image_generated"
        manifest["stages"]["image_generation"] = "completed"
        manifest["image_generation"] = {
            "model_id": "Tongyi-MAI/Z-Image-Turbo",
            "images": [{
                "path": str(self.image_path.resolve()),
                "sha256": hashlib.sha256(self.image_path.read_bytes()).hexdigest(),
                "metadata_path": str(self.metadata_path.resolve()),
                "metadata_sha256": hashlib.sha256(self.metadata_path.read_bytes()).hexdigest(),
            }],
        }
        (self.artifact_dir / "manifest.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

    def tearDown(self):
        self.temp_dir.cleanup()

    def record(self, factual="pass", visual="pass"):
        return record_image_review(
            self.artifact_dir,
            reviewer="Visual QA",
            factual_fidelity=factual,
            factual_notes="The image does not introduce unsupported opportunity claims.",
            visual_quality=visual,
            visual_notes="The subject is clear and the composition is usable.",
            visual_checks={key: True for key in VISUAL_CHECK_KEYS},
        )

    def test_both_pass_produces_approved_review(self):
        review = self.record()
        verified = validate_image_review(self.artifact_dir)
        manifest = json.loads((self.artifact_dir / "manifest.json").read_text())
        self.assertEqual(review["decision"], "approved")
        self.assertEqual(review["visual_check_descriptions"]["no_text_or_pseudo_text"], VISUAL_CHECK_DESCRIPTIONS["no_text_or_pseudo_text"])
        self.assertEqual(verified["image"]["sha256"], review["image"]["sha256"])
        self.assertEqual(manifest["stages"]["image_review"], "approved")
        self.assertEqual(review["image"]["aspect_ratio"], 1.777778)

    def test_partial_rating_requests_revision(self):
        review = self.record(factual="pass", visual="partial")
        self.assertEqual(review["decision"], "needs_revision")
        self.assertEqual(validate_image_review(self.artifact_dir)["decision"], "needs_revision")

    def test_any_fail_rejects_image(self):
        review = self.record(factual="fail", visual="pass")
        self.assertEqual(review["decision"], "rejected")
        self.assertEqual(validate_image_review(self.artifact_dir)["decision"], "rejected")

    def test_failed_art_direction_check_blocks_approval(self):
        checks = {key: True for key in VISUAL_CHECK_KEYS}
        checks["no_text_or_pseudo_text"] = False
        review = record_image_review(
            self.artifact_dir,
            reviewer="Visual QA",
            factual_fidelity="pass",
            factual_notes="No unsupported facts were observed.",
            visual_quality="pass",
            visual_notes="The illustration is attractive but contains pseudo-text.",
            visual_checks=checks,
        )
        self.assertEqual(review["decision"], "needs_revision")
        self.assertEqual(review["failed_visual_checks"], ["no_text_or_pseudo_text"])
        self.assertEqual(validate_image_review(self.artifact_dir)["decision"], "needs_revision")

    def test_missing_art_direction_check_is_rejected(self):
        checks = {key: True for key in VISUAL_CHECK_KEYS}
        checks.pop("typography_safe_area")
        with self.assertRaisesRegex(ImageReviewError, "visual_checks_missing:typography_safe_area"):
            record_image_review(
                self.artifact_dir,
                reviewer="Visual QA",
                factual_fidelity="pass",
                factual_notes="Factual review passed.",
                visual_quality="pass",
                visual_notes="Visual review performed.",
                visual_checks=checks,
            )

    def test_visual_check_values_must_be_booleans(self):
        checks = {key: True for key in VISUAL_CHECK_KEYS}
        checks["event_specific_hero"] = "yes"
        with self.assertRaisesRegex(ImageReviewError, "visual_checks_must_be_boolean:event_specific_hero"):
            record_image_review(
                self.artifact_dir,
                reviewer="Visual QA",
                factual_fidelity="pass",
                factual_notes="Factual review passed.",
                visual_quality="pass",
                visual_notes="Visual review performed.",
                visual_checks=checks,
            )

    def test_review_cannot_be_overwritten(self):
        self.record()
        with self.assertRaisesRegex(ImageReviewError, "already_recorded"):
            self.record(factual="fail")

    def test_modified_image_invalidates_review(self):
        self.record()
        self.image_path.write_bytes(b"changed image payload")
        with self.assertRaisesRegex(ImageReviewError, "generated_image_hash_mismatch"):
            validate_image_review(self.artifact_dir)

    def test_modified_image_metadata_invalidates_review(self):
        self.record()
        metadata = json.loads(self.metadata_path.read_text())
        metadata["seed"] = 7
        self.metadata_path.write_text(json.dumps(metadata), encoding="utf-8")
        with self.assertRaisesRegex(ImageReviewError, "generated_image_metadata_hash_mismatch"):
            validate_image_review(self.artifact_dir)

    def test_modified_source_invalidates_review(self):
        self.record()
        source_path = self.artifact_dir / "source.json"
        source = json.loads(source_path.read_text())
        source["title"] = "Changed source"
        source_path.write_text(json.dumps(source), encoding="utf-8")
        with self.assertRaisesRegex(ImageReviewError, "factual_approval_invalid"):
            validate_image_review(self.artifact_dir)

    def test_prompt_mismatch_blocks_review_recording(self):
        metadata = json.loads(self.metadata_path.read_text())
        metadata["prompt"] += " Add an unsupported trophy."
        self.metadata_path.write_text(json.dumps(metadata), encoding="utf-8")
        manifest = json.loads((self.artifact_dir / "manifest.json").read_text())
        record = manifest["image_generation"]["images"][0]
        record["metadata_sha256"] = hashlib.sha256(self.metadata_path.read_bytes()).hexdigest()
        (self.artifact_dir / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
        with self.assertRaisesRegex(ImageReviewError, "prompt_does_not_match"):
            self.record()

    def test_invalid_rating_is_rejected(self):
        with self.assertRaisesRegex(ImageReviewError, "invalid_visual_quality_rating"):
            self.record(visual="excellent")


if __name__ == "__main__":
    unittest.main()
