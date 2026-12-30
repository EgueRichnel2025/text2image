from __future__ import annotations

import csv
import json
import tempfile
import unittest
from pathlib import Path

from PIL import Image

from text2image.evaluation.visual_gallery import (
    VisualGalleryError,
    build_visual_review_gallery,
)


def reference(image_path: str = "assets/example.png", **overrides) -> dict:
    payload = {
        "reference_id": "TI-OPP-001-RAW",
        "opportunity_id": "TI-OPP-001",
        "title": "Image de référence <ancienne>",
        "image_path": image_path,
        "origin": "Ancien test",
        "production_status": "reference_only_not_approved",
        "prior_assessment": "Sujet cohérent, mais pseudo-texte.",
        "limitation": "Prompt historique, ne pas publier.",
    }
    payload.update(overrides)
    return payload


class VisualReviewGalleryTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        (self.root / "assets").mkdir()
        (self.root / "data/reviews").mkdir(parents=True)
        self.image_path = self.root / "assets/example.png"
        Image.new("RGB", (1280, 720), (40, 70, 100)).save(self.image_path)
        self.manifest_path = self.root / "data/reviews/manifest.json"
        self.output_html = self.root / "artifacts/gallery.html"
        self.output_csv = self.root / "benchmark/reviews.csv"
        self.write_manifest([reference()])

    def tearDown(self):
        self.temp_dir.cleanup()

    def write_manifest(self, references):
        self.manifest_path.write_text(
            json.dumps(
                {
                    "schema_version": "1.0",
                    "title": "Galerie de test",
                    "warning": "Aucune image n'est approuvée.",
                    "references": references,
                },
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )

    def build(self):
        return build_visual_review_gallery(
            self.manifest_path,
            repo_root=self.root,
            output_html=self.output_html,
            output_csv=self.output_csv,
        )

    def test_builds_gallery_and_csv_for_verified_reference(self):
        result = self.build()
        self.assertEqual(result["status"], "created")
        self.assertEqual(result["reference_count"], 1)
        self.assertTrue(self.output_html.is_file())
        self.assertTrue(self.output_csv.is_file())
        html_text = self.output_html.read_text(encoding="utf-8")
        self.assertIn("../assets/example.png", html_text)
        self.assertIn("RÉFÉRENCE UNIQUEMENT", html_text)
        self.assertIn("référence uniquement", html_text.lower())
        self.assertIn("Image de référence &lt;ancienne&gt;", html_text)
        self.assertNotIn("<ancienne>", html_text)

        with self.output_csv.open(encoding="utf-8", newline="") as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["reference_id"], "TI-OPP-001-RAW")
        self.assertEqual(rows[0]["opportunity_id"], "TI-OPP-001")
        self.assertEqual(rows[0]["reviewer_id"], "")

    def test_records_exact_image_hash_and_dimensions(self):
        result = self.build()
        self.assertEqual(result["references"][0]["width"], 1280)
        self.assertEqual(result["references"][0]["height"], 720)
        self.assertEqual(len(result["references"][0]["sha256"]), 64)

    def test_rejects_path_traversal(self):
        self.write_manifest([reference("../../outside.png")])
        with self.assertRaisesRegex(
            VisualGalleryError, "must_be_repo_relative|escapes_repo_root"
        ):
            self.build()

    def test_rejects_absolute_image_path(self):
        self.write_manifest([reference(str(self.image_path))])
        with self.assertRaisesRegex(
            VisualGalleryError, "must_be_repo_relative"
        ):
            self.build()

    def test_rejects_missing_image(self):
        self.write_manifest([reference("assets/missing.png")])
        with self.assertRaisesRegex(VisualGalleryError, "missing_or_empty"):
            self.build()

    def test_rejects_unapproved_production_status(self):
        self.write_manifest([
            reference(production_status="approved")
        ])
        with self.assertRaisesRegex(
            VisualGalleryError, "must_be_marked_reference_only_not_approved"
        ):
            self.build()

    def test_rejects_duplicate_reference_ids(self):
        self.write_manifest([reference(), reference()])
        with self.assertRaisesRegex(VisualGalleryError, "duplicate_reference_id"):
            self.build()

    def test_rejects_output_path_that_would_overwrite_reference_image(self):
        with self.assertRaisesRegex(
            VisualGalleryError,
            "must_not_overwrite_manifest_or_reference_images",
        ):
            build_visual_review_gallery(
                self.manifest_path,
                repo_root=self.root,
                output_html=self.image_path,
                output_csv=self.output_csv,
            )
        self.assertEqual(self.image_path.read_bytes()[:8], b"\x89PNG\r\n\x1a\n")

    def test_rejects_output_path_that_would_overwrite_manifest(self):
        with self.assertRaisesRegex(
            VisualGalleryError,
            "must_not_overwrite_manifest_or_reference_images",
        ):
            build_visual_review_gallery(
                self.manifest_path,
                repo_root=self.root,
                output_html=self.output_html,
                output_csv=self.manifest_path,
            )
        self.assertTrue(self.manifest_path.is_file())

    def test_rejects_output_paths_outside_repo(self):
        with self.assertRaisesRegex(
            VisualGalleryError, "outputs_must_be_inside_repo_root"
        ):
            build_visual_review_gallery(
                self.manifest_path,
                repo_root=self.root,
                output_html=self.root.parent / "gallery.html",
                output_csv=self.output_csv,
            )

    def test_does_not_overwrite_existing_human_review_csv(self):
        self.output_csv.parent.mkdir(parents=True)
        self.output_csv.write_text("reviewer_id,comments\nQA,keep this\n", encoding="utf-8")
        with self.assertRaisesRegex(
            VisualGalleryError, "review_csv_already_exists_refusing_to_overwrite"
        ):
            self.build()
        self.assertEqual(
            self.output_csv.read_text(encoding="utf-8"),
            "reviewer_id,comments\nQA,keep this\n",
        )
        self.assertFalse(self.output_html.exists())

    def test_rejects_corrupt_image(self):
        self.image_path.write_bytes(b"not a png")
        with self.assertRaisesRegex(VisualGalleryError, "image_invalid"):
            self.build()


if __name__ == "__main__":
    unittest.main()
