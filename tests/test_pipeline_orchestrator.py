import json
import tempfile
import unittest
from pathlib import Path

from text2image.pipeline import (
    PipelineExecutionError,
    build_planner_input,
    load_opportunity_record,
    normalize_opportunity,
    plan_opportunity,
)


def sample_opportunity():
    return {
        "opportunity_id": "TI-OPP-999",
        "source": "EventLink",
        "source_reference": "https://example.org/call",
        "title": "Concours d'innovation",
        "description": "Un concours destiné aux jeunes innovateurs africains.",
        "category": "Concours",
        "organizer": "Organisation de démonstration",
        "location": "En ligne",
        "start_date": None,
        "deadline": None,
        "target_audience": "Jeunes innovateurs",
        "language": "fr",
        "collection_date": "2026-12-28",
        "notes": "Ne pas inventer de prix.",
        "application_status": "open",
    }


def valid_plan():
    return {
        "visual_brief": {
            "main_subject": "Jeunes innovateurs participant à un concours",
            "scene": "Une équipe présente une idée à un petit groupe",
            "actors_and_objects": ["équipe", "prototype générique"],
            "action": "présenter une idée",
            "environment": "espace de démonstration non identifié",
            "composition": "plan large horizontal avec équipe au premier plan",
            "visual_style": "illustration éditoriale 3D semi-réaliste",
            "mood_and_lighting": "ambiance positive et lumière naturelle",
            "color_palette": "bleu profond et tons chauds",
            "must_include": ["équipe", "interaction"],
            "must_avoid": ["logo inventé", "prix non confirmé"],
            "factual_basis": ["concours destiné aux jeunes innovateurs africains"],
            "uncertainties": ["date de début non précisée", "prix non précisé"],
        },
        "generation_prompt": (
            "Create a wide 16:9 semi-realistic 3D editorial illustration. "
            "Show a small team of young innovators presenting a generic idea "
            "in a neutral demonstration space, with natural interaction, "
            "balanced lighting, deep blue and warm colors. Do not add logos, "
            "prizes, dates, sponsor marks or readable text."
        ),
        "rendering_constraints": {
            "aspect_ratio": "16:9",
            "text_policy": "no readable text",
            "logo_policy": "no invented logo",
            "factual_policy": "no unsupported facts",
        },
    }


class FakePlanner:
    model_id = "fake/planner"
    adapter_dir = Path("fake-adapter")

    def __init__(self, output):
        self.output = output
        self.received_input = None

    def generate_raw(self, user_input, **kwargs):
        self.received_input = user_input
        return self.output


class PipelineSourceTests(unittest.TestCase):
    def test_normalize_preserves_null_dates_and_extra_metadata(self):
        source = normalize_opportunity(sample_opportunity())
        self.assertIsNone(source["deadline"])
        self.assertEqual(source["notes"], "Ne pas inventer de prix.")

    def test_missing_required_field_is_rejected(self):
        source = sample_opportunity()
        del source["description"]
        with self.assertRaisesRegex(ValueError, "description"):
            normalize_opportunity(source)

    def test_planner_input_carries_source_and_non_invention_rules(self):
        text = build_planner_input(sample_opportunity())
        self.assertIn("Concours d'innovation", text)
        self.assertIn("https://example.org/call", text)
        self.assertIn("Ne pas inventer de prix.", text)
        self.assertIn("choisis une seule scène", text)
        self.assertIn("Ne déduis jamais le genre", text)
        self.assertIn("aucun logo dans must_include", text)
        self.assertIn("color_palette ne décrit que les couleurs", text)
        self.assertIn("Non indiqué dans la fiche source.", text)

    def test_dataset_loader_selects_exact_record(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "opportunities.json"
            path.write_text(json.dumps([sample_opportunity()]), encoding="utf-8")
            loaded = load_opportunity_record(path, "TI-OPP-999")
            self.assertEqual(loaded["title"], "Concours d'innovation")

    def test_dataset_loader_rejects_duplicate_ids(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "opportunities.json"
            path.write_text(
                json.dumps([sample_opportunity(), sample_opportunity()]),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "Duplicate"):
                load_opportunity_record(path, "TI-OPP-999")


class PipelineOrchestratorTests(unittest.TestCase):
    def test_success_writes_all_planner_artifacts_and_marks_fact_review_pending(self):
        planner = FakePlanner(json.dumps(valid_plan(), ensure_ascii=False))
        with tempfile.TemporaryDirectory() as tmp:
            result = plan_opportunity(
                sample_opportunity(),
                planner,
                output_dir=tmp,
                run_id="test-run",
            )
            self.assertEqual(result.manifest["pipeline_version"], "0.2.0")
            self.assertEqual(result.manifest["status"], "ready_for_factual_review")
            self.assertEqual(result.manifest["stages"]["structural_validation"], "passed")
            self.assertEqual(result.manifest["stages"]["semantic_validation"], "passed")
            self.assertEqual(result.manifest["stages"]["factual_review"], "pending")
            self.assertTrue(result.manifest["factual_review_required"])
            for filename in (
                "source.json",
                "planner_input.txt",
                "planner_output_raw.txt",
                "visual_plan_candidate.json",
                "semantic_validation.json",
                "visual_plan.json",
                "generation_prompt.txt",
                "z_image_prompts.json",
                "manifest.json",
            ):
                self.assertTrue((result.artifact_dir / filename).is_file(), filename)
            compatible = json.loads(
                (result.artifact_dir / "z_image_prompts.json").read_text(encoding="utf-8")
            )
            self.assertEqual(
                compatible["prompts"][0]["opportunity_id"],
                "TI-OPP-999",
            )
            self.assertEqual(
                compatible["prompts"][0]["z_image_turbo_prompt"],
                valid_plan()["generation_prompt"],
            )
            self.assertIn("Concours d'innovation", planner.received_input)
            self.assertIn("Ne déduis jamais le genre", planner.received_input)
            self.assertIn("choisis une seule scène", planner.received_input)
            self.assertIn("aucun logo dans must_include", planner.received_input)
            self.assertIn("color_palette ne décrit que les couleurs", planner.received_input)

    def test_invalid_planner_output_is_preserved_and_pipeline_is_blocked(self):
        planner = FakePlanner("{not valid json")
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(PipelineExecutionError) as raised:
                plan_opportunity(
                    sample_opportunity(),
                    planner,
                    output_dir=tmp,
                    run_id="bad-output",
                )
            artifact_dir = raised.exception.artifact_dir
            self.assertEqual(
                (artifact_dir / "planner_output_raw.txt").read_text(encoding="utf-8").strip(),
                "{not valid json",
            )
            manifest = json.loads(
                (artifact_dir / "manifest.json").read_text(encoding="utf-8")
            )
            self.assertEqual(manifest["status"], "blocked_invalid_planner_output")
            self.assertEqual(manifest["stages"]["structural_validation"], "failed")
            self.assertTrue(manifest["validation_errors"])

    def test_semantic_error_blocks_generation_artifacts_but_preserves_candidate(self):
        plan = valid_plan()
        plan["visual_brief"]["must_include"].append("logo BID")
        plan["rendering_constraints"]["text_policy"] = "No readable text or logos."
        plan["rendering_constraints"]["logo_policy"] = (
            "The official EventLink logo is added in a separate compositing step."
        )
        planner = FakePlanner(json.dumps(plan, ensure_ascii=False))
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(PipelineExecutionError) as raised:
                plan_opportunity(
                    sample_opportunity(), planner, output_dir=tmp, run_id="semantic-block"
                )
            artifact_dir = raised.exception.artifact_dir
            manifest = json.loads((artifact_dir / "manifest.json").read_text(encoding="utf-8"))
            semantic = json.loads(
                (artifact_dir / "semantic_validation.json").read_text(encoding="utf-8")
            )
            self.assertEqual(manifest["status"], "blocked_semantic_validation")
            self.assertEqual(manifest["stages"]["structural_validation"], "passed")
            self.assertEqual(manifest["stages"]["semantic_validation"], "failed")
            self.assertTrue((artifact_dir / "planner_output_raw.txt").is_file())
            self.assertTrue((artifact_dir / "visual_plan_candidate.json").is_file())
            self.assertFalse((artifact_dir / "visual_plan.json").exists())
            self.assertFalse((artifact_dir / "z_image_prompts.json").exists())
            self.assertIn(
                "required_logo_conflicts_with_rendering_policy",
                {issue["code"] for issue in semantic["issues"]},
            )

    def test_semantic_warnings_are_persisted_without_blocking_factual_review(self):
        plan = valid_plan()
        plan["visual_brief"]["color_palette"] = "bleu profond et lumière crue"
        planner = FakePlanner(json.dumps(plan, ensure_ascii=False))
        with tempfile.TemporaryDirectory() as tmp:
            result = plan_opportunity(
                sample_opportunity(), planner, output_dir=tmp, run_id="semantic-warning"
            )
            self.assertEqual(result.manifest["status"], "ready_for_factual_review")
            self.assertEqual(
                result.manifest["stages"]["semantic_validation"], "passed_with_warnings"
            )
            semantic = json.loads(
                (result.artifact_dir / "semantic_validation.json").read_text(encoding="utf-8")
            )
            self.assertIn(
                "lighting_descriptor_in_color_palette",
                {issue["code"] for issue in semantic["issues"]},
            )

    def test_nonpositive_generation_limit_is_rejected(self):
        planner = FakePlanner(json.dumps(valid_plan(), ensure_ascii=False))
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError, 'max_new_tokens'):
                plan_opportunity(
                    sample_opportunity(),
                    planner,
                    output_dir=tmp,
                    max_new_tokens=0,
                )

    def test_run_directory_is_not_silently_overwritten(self):
        planner = FakePlanner(json.dumps(valid_plan(), ensure_ascii=False))
        with tempfile.TemporaryDirectory() as tmp:
            plan_opportunity(
                sample_opportunity(), planner, output_dir=tmp, run_id="same-run"
            )
            with self.assertRaises(FileExistsError):
                plan_opportunity(
                    sample_opportunity(), planner, output_dir=tmp, run_id="same-run"
                )


if __name__ == "__main__":
    unittest.main()
