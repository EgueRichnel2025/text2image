import importlib.util
import json
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch
from pathlib import Path

from text2image.pipeline import (
    FactualReviewError,
    plan_opportunity,
    record_factual_review,
    validate_factual_approval,
)


def sample_source():
    return {
        "opportunity_id": "TI-OPP-999",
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


def valid_plan():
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


class FactualReviewTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.output_root = Path(self.temp_dir.name) / "pipeline"
        self.result = plan_opportunity(
            sample_source(),
            FakePlanner(),
            output_dir=self.output_root,
            run_id="review-test",
        )
        self.artifact_dir = self.result.artifact_dir

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_approved_review_is_bound_to_source_plan_and_prompts(self):
        review = record_factual_review(
            self.artifact_dir,
            decision="approved",
            reviewer="Reviewer QA",
            notes="Source and visual plan checked; no unsupported details found.",
            evidence_references=["https://example.org/call"],
        )
        verified = validate_factual_approval(self.artifact_dir)
        manifest = json.loads((self.artifact_dir / "manifest.json").read_text())
        self.assertEqual(review["decision"], "approved")
        self.assertEqual(verified["reviewer"], "Reviewer QA")
        self.assertEqual(manifest["status"], "ready_for_image_generation")
        self.assertEqual(manifest["stages"]["factual_review"], "approved")

    def test_approval_requires_notes_and_source_evidence(self):
        with self.assertRaisesRegex(FactualReviewError, "notes_must_be_nonempty_string"):
            record_factual_review(
                self.artifact_dir,
                decision="approved",
                reviewer="Reviewer QA",
                evidence_references=["https://example.org/call"],
            )
        with self.assertRaisesRegex(FactualReviewError, "at_least_one_evidence_reference_is_required"):
            record_factual_review(
                self.artifact_dir,
                decision="approved",
                reviewer="Reviewer QA",
                notes="Reviewed the source.",
            )


    def test_changed_prompt_invalidates_approval(self):
        record_factual_review(
            self.artifact_dir,
            decision="approved",
            reviewer="Reviewer QA",
            notes="Checked source and plan.",
            evidence_references=["https://example.org/call"],
        )
        prompt_path = self.artifact_dir / "generation_prompt.txt"
        prompt_path.write_text(prompt_path.read_text() + " Add a red car.\n")
        with self.assertRaisesRegex(FactualReviewError, "approved_artifact_changed:generation_prompt_sha256"):
            validate_factual_approval(self.artifact_dir)

    def test_rejected_review_blocks_image_generation(self):
        record_factual_review(
            self.artifact_dir,
            decision="rejected",
            reviewer="Reviewer QA",
            notes="The visual claims do not match the source.",
            evidence_references=["https://example.org/call"],
        )
        manifest = json.loads((self.artifact_dir / "manifest.json").read_text())
        self.assertEqual(manifest["status"], "rejected_factual_review")
        with self.assertRaisesRegex(FactualReviewError, "factual_review_not_approved"):
            validate_factual_approval(self.artifact_dir)

    def test_blocked_semantic_plan_cannot_be_approved(self):
        manifest_path = self.artifact_dir / "manifest.json"
        manifest = json.loads(manifest_path.read_text())
        manifest["status"] = "blocked_semantic_validation"
        manifest_path.write_text(json.dumps(manifest))
        with self.assertRaisesRegex(FactualReviewError, "artifact_not_ready_for_factual_review"):
            record_factual_review(
                self.artifact_dir,
                decision="approved",
                reviewer="Reviewer QA",
                notes="Attempt to approve a blocked plan.",
                evidence_references=["https://example.org/call"],
            )

    def test_second_review_record_cannot_overwrite_first(self):
        record_factual_review(
            self.artifact_dir,
            decision="approved",
            reviewer="Reviewer QA",
            notes="Checked source and plan.",
            evidence_references=["https://example.org/call"],
        )
        with self.assertRaisesRegex(FactualReviewError, "already_recorded"):
            record_factual_review(
                self.artifact_dir,
                decision="rejected",
                reviewer="Reviewer QA",
                notes="Attempt to overwrite an immutable review.",
                evidence_references=["https://example.org/call"],
            )


class ApprovedImageGenerationCliTests(unittest.TestCase):
    def test_approved_pipeline_artifact_is_the_only_prompt_source(self):
        source = sample_source()
        with tempfile.TemporaryDirectory() as tmp:
            result = plan_opportunity(
                source,
                FakePlanner(),
                output_dir=Path(tmp) / "pipeline",
                run_id="approved-cli-test",
            )
            artifact_dir = result.artifact_dir
            record_factual_review(
                artifact_dir,
                decision="approved",
                reviewer="Reviewer QA",
                notes="Reviewed source and plan before generation.",
                evidence_references=["https://example.org/call"],
            )

            script_path = Path(__file__).resolve().parents[1] / "scripts/generation/generate_zimage_turbo.py"
            spec = importlib.util.spec_from_file_location("text2image_zimage_cli_test", script_path)
            module = importlib.util.module_from_spec(spec)
            assert spec and spec.loader
            spec.loader.exec_module(module)

            fake_torch = SimpleNamespace(cuda=SimpleNamespace(empty_cache=lambda: None))

            def fake_generate_one(*, torch, pipe, dtype_name, entry, args):
                args.output_dir.mkdir(parents=True, exist_ok=True)
                image_path = args.output_dir / f"{entry['opportunity_id']}.png"
                metadata_path = image_path.with_suffix(".json")
                image_path.write_bytes(b"fake-png-content")
                metadata_path.write_text(json.dumps({"fake": True}), encoding="utf-8")
                return {
                    "opportunity_id": entry["opportunity_id"],
                    "output_path": str(image_path),
                    "factual_review_sha256": args.factual_review_sha256,
                }

            with patch.object(sys, "argv", ["generate_zimage_turbo.py", "--approved-artifact-dir", str(artifact_dir)]):
                with patch.dict(sys.modules, {"torch": fake_torch}):
                    with patch.object(module, "build_pipeline", return_value=(object(), "fake-dtype")):
                        with patch.object(module, "generate_one", side_effect=fake_generate_one):
                            self.assertEqual(module.main(), 0)

            manifest = json.loads((artifact_dir / "manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["status"], "image_generated")
            self.assertEqual(manifest["stages"]["image_generation"], "completed")
            self.assertEqual(len(manifest["image_generation"]["images"]), 1)


    def test_existing_image_from_different_approval_cannot_be_reused(self):
        script_path = Path(__file__).resolve().parents[1] / "scripts/generation/generate_zimage_turbo.py"
        spec = importlib.util.spec_from_file_location("text2image_zimage_cli_reuse_test", script_path)
        module = importlib.util.module_from_spec(spec)
        assert spec and spec.loader
        spec.loader.exec_module(module)
        with tempfile.TemporaryDirectory() as tmp:
            output_dir = Path(tmp)
            image_path = output_dir / "TI-OPP-999.png"
            metadata_path = image_path.with_suffix(".json")
            image_path.write_bytes(b"previous-png")
            metadata_path.write_text(
                json.dumps({"opportunity_id": "TI-OPP-999", "factual_review_sha256": "old-approval"}),
                encoding="utf-8",
            )
            args = SimpleNamespace(
                output_dir=output_dir,
                seed=None,
                opportunity_id="TI-OPP-999",
                factual_review_sha256="new-approval",
                overwrite=False,
            )
            with self.assertRaisesRegex(FileExistsError, "different review context"):
                module.generate_one(
                    torch=None,
                    pipe=None,
                    dtype_name="unused",
                    entry={"opportunity_id": "TI-OPP-999", "z_image_turbo_prompt": "A verified prompt"},
                    args=args,
                )

    def test_unapproved_generation_requires_explicit_research_mode(self):
        script_path = Path(__file__).resolve().parents[1] / "scripts/generation/generate_zimage_turbo.py"
        spec = importlib.util.spec_from_file_location("text2image_zimage_cli_parse_test", script_path)
        module = importlib.util.module_from_spec(spec)
        assert spec and spec.loader
        spec.loader.exec_module(module)
        with patch.object(sys, "argv", ["generate_zimage_turbo.py", "--opportunity-id", "TI-OPP-001"]):
            with self.assertRaises(SystemExit) as raised:
                module.parse_args()
        self.assertEqual(raised.exception.code, 2)
        with patch.object(sys, "argv", ["generate_zimage_turbo.py", "--opportunity-id", "TI-OPP-001", "--research-mode"]):
            args = module.parse_args()
        self.assertTrue(args.research_mode)
        self.assertEqual(args.opportunity_id, "TI-OPP-001")



if __name__ == "__main__":
    unittest.main()
