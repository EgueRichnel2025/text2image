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
            "logo_policy": "The official EventLink logo is added in a separate compositing step.",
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


class RepairingFakePlanner(FakePlanner):
    def __init__(self, initial_output, repair_outputs):
        super().__init__(initial_output)
        self.repair_outputs = list(repair_outputs)
        self.repair_calls = []

    def repair_raw(self, user_input, previous_output, validation_errors, **kwargs):
        self.repair_calls.append({
            "user_input": user_input,
            "previous_output": previous_output,
            "validation_errors": list(validation_errors),
            "kwargs": kwargs,
        })
        if not self.repair_outputs:
            raise RuntimeError("no repair response configured")
        return self.repair_outputs.pop(0)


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
        self.assertIn("Ne déduis pas qu'un candidat est sélectionné", text)
        self.assertIn("Représente visuellement le type réel d'opportunité", text)
        self.assertIn("pas de texte lisible ni de logo inventé", text)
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
            self.assertEqual(result.manifest["pipeline_version"], "0.3.0")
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
            self.assertIn("Ne déduis pas qu'un candidat est sélectionné", planner.received_input)
            self.assertIn("Représente visuellement le type réel d'opportunité", planner.received_input)
            self.assertIn("pas de texte lisible ni de logo inventé", planner.received_input)

    def test_wrapped_valid_json_is_recovered_without_calling_model_repair(self):
        wrapped = "```json\n" + json.dumps(valid_plan(), ensure_ascii=False) + "\n```\nextra commentary"
        planner = FakePlanner(wrapped)
        with tempfile.TemporaryDirectory() as tmp:
            result = plan_opportunity(
                sample_opportunity(), planner, output_dir=tmp, run_id="wrapped-json"
            )
            self.assertEqual(result.manifest["status"], "ready_for_factual_review")
            self.assertEqual(result.manifest["output_recovery"]["status"], "recovered")
            self.assertFalse(result.manifest["output_recovery"]["model_called"])
            self.assertTrue((result.artifact_dir / "planner_output_normalized.json").is_file())
            self.assertEqual(
                json.loads((result.artifact_dir / "visual_plan.json").read_text()),
                valid_plan(),
            )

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

    def test_invalid_json_is_repaired_once_and_every_attempt_is_preserved(self):
        invalid = '{"visual_brief": [broken'
        repaired = json.dumps(valid_plan(), ensure_ascii=False)
        planner = RepairingFakePlanner(invalid, [repaired])
        with tempfile.TemporaryDirectory() as tmp:
            result = plan_opportunity(
                sample_opportunity(),
                planner,
                output_dir=tmp,
                run_id="repair-json",
            )
            self.assertEqual(result.manifest["status"], "ready_for_factual_review")
            recovery = result.manifest["structural_recovery"]
            self.assertTrue(recovery["recovered"])
            self.assertEqual(len(recovery["attempts"]), 1)
            self.assertTrue(recovery["attempts"][0]["accepted"])
            self.assertEqual(len(planner.repair_calls), 1)
            self.assertEqual(
                (result.artifact_dir / "planner_output_raw.txt").read_text().strip(),
                invalid,
            )
            self.assertTrue((result.artifact_dir / "planner_output_repair_1.txt").is_file())
            accepted = json.loads(
                (result.artifact_dir / "planner_output_accepted.txt").read_text()
            )
            self.assertEqual(accepted["rendering_constraints"]["aspect_ratio"], "16:9")
            self.assertEqual(result.visual_plan, valid_plan())

    def test_repair_that_still_breaks_contract_remains_blocked(self):
        invalid_initial = "{broken"
        invalid_repair = json.dumps({
            "visual_brief": valid_plan()["visual_brief"],
            "generation_prompt": valid_plan()["generation_prompt"],
            "rendering_constraints": ["16:9"],
        }, ensure_ascii=False)
        planner = RepairingFakePlanner(invalid_initial, [invalid_repair])
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(PipelineExecutionError) as raised:
                plan_opportunity(
                    sample_opportunity(), planner, output_dir=tmp, run_id="repair-still-invalid"
                )
            manifest = json.loads((raised.exception.artifact_dir / "manifest.json").read_text())
            self.assertEqual(manifest["status"], "blocked_invalid_planner_output")
            self.assertFalse(manifest["structural_recovery"]["recovered"])
            self.assertTrue(manifest["validation_errors"])
            self.assertTrue((raised.exception.artifact_dir / "planner_output_repair_1.txt").is_file())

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

    def test_semantic_error_is_repaired_once_and_revalidated_before_export(self):
        invalid_plan = valid_plan()
        invalid_plan["visual_brief"]["must_include"].append("logo sponsor")
        repaired_plan = valid_plan()
        planner = RepairingFakePlanner(
            json.dumps(invalid_plan, ensure_ascii=False),
            [json.dumps(repaired_plan, ensure_ascii=False)],
        )
        with tempfile.TemporaryDirectory() as tmp:
            result = plan_opportunity(
                sample_opportunity(),
                planner,
                output_dir=tmp,
                run_id="semantic-repair-success",
                max_semantic_repair_attempts=1,
            )
            self.assertEqual(result.manifest["status"], "ready_for_factual_review")
            recovery = result.manifest["semantic_recovery"]
            self.assertTrue(recovery["recovered"])
            self.assertEqual(len(recovery["attempts"]), 1)
            self.assertTrue(recovery["attempts"][0]["accepted"])
            self.assertEqual(len(planner.repair_calls), 1)
            self.assertTrue((result.artifact_dir / "planner_output_raw.txt").is_file())
            self.assertTrue((result.artifact_dir / "planner_output_semantic_repair_1.txt").is_file())
            self.assertTrue((result.artifact_dir / "planner_output_semantically_accepted.txt").is_file())
            self.assertFalse(result.visual_plan["visual_brief"]["must_include"][-1].lower().startswith("logo"))

    def test_semantic_repair_recovers_json_wrapped_in_markdown_before_revalidation(self):
        invalid_plan = valid_plan()
        invalid_plan["visual_brief"]["must_include"].append("logo sponsor")
        repaired_plan = valid_plan()
        wrapped_repair = (
            "Voici la correction :\n```json\n"
            + json.dumps(repaired_plan, ensure_ascii=False, indent=2)
            + "\n```\nFin de la réponse."
        )
        planner = RepairingFakePlanner(
            json.dumps(invalid_plan, ensure_ascii=False),
            [wrapped_repair],
        )
        with tempfile.TemporaryDirectory() as tmp:
            result = plan_opportunity(
                sample_opportunity(),
                planner,
                output_dir=tmp,
                run_id="semantic-repair-wrapped-json",
                max_semantic_repair_attempts=1,
            )
            self.assertEqual(result.manifest["status"], "ready_for_factual_review")
            attempt = result.manifest["semantic_recovery"]["attempts"][0]
            self.assertTrue(attempt["accepted"])
            self.assertEqual(attempt["output_recovery"]["status"], "recovered")
            self.assertEqual(
                attempt["output_recovery"]["strategy"],
                "extracted_wrapped_object_with_trailing_content",
            )
            artifact_dir = result.artifact_dir
            raw_path = artifact_dir / "planner_output_semantic_repair_1.txt"
            normalized_path = artifact_dir / "planner_output_semantic_repair_1_normalized.json"
            self.assertIn("```json", raw_path.read_text(encoding="utf-8"))
            self.assertEqual(json.loads(normalized_path.read_text(encoding="utf-8")), repaired_plan)
            self.assertEqual(result.visual_plan, repaired_plan)

    def test_incomplete_markdown_wrapped_semantic_repair_is_not_guessed(self):
        invalid_plan = valid_plan()
        invalid_plan["visual_brief"]["must_include"].append("logo sponsor")
        truncated_json = json.dumps(valid_plan(), ensure_ascii=False, indent=2)[:-1]
        planner = RepairingFakePlanner(
            json.dumps(invalid_plan, ensure_ascii=False),
            ["```json\n" + truncated_json + "\n```"],
        )
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(PipelineExecutionError) as raised:
                plan_opportunity(
                    sample_opportunity(),
                    planner,
                    output_dir=tmp,
                    run_id="semantic-repair-truncated-json",
                    max_semantic_repair_attempts=1,
                )
            artifact_dir = raised.exception.artifact_dir
            manifest = json.loads((artifact_dir / "manifest.json").read_text(encoding="utf-8"))
            attempt = manifest["semantic_recovery"]["attempts"][0]
            self.assertEqual(manifest["status"], "blocked_semantic_validation")
            self.assertEqual(
                attempt["output_recovery"]["status"],
                "not_recoverable_without_changing_content",
            )
            self.assertTrue(attempt["structural_validation_errors"])
            self.assertFalse(
                (artifact_dir / "visual_plan_candidate_semantic_repair_1.json").exists()
            )

    def test_semantic_repair_that_still_fails_remains_blocked(self):
        invalid_plan = valid_plan()
        invalid_plan["visual_brief"]["must_include"].append("logo sponsor")
        still_invalid = valid_plan()
        still_invalid["visual_brief"]["actors_and_objects"].append("logo sponsor")
        planner = RepairingFakePlanner(
            json.dumps(invalid_plan, ensure_ascii=False),
            ["```json\n" + json.dumps(still_invalid, ensure_ascii=False) + "\n```"],
        )
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(PipelineExecutionError) as raised:
                plan_opportunity(
                    sample_opportunity(),
                    planner,
                    output_dir=tmp,
                    run_id="semantic-repair-still-invalid",
                    max_semantic_repair_attempts=1,
                )
            artifact_dir = raised.exception.artifact_dir
            manifest = json.loads((artifact_dir / "manifest.json").read_text(encoding="utf-8"))
            semantic = json.loads((artifact_dir / "semantic_validation.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["status"], "blocked_semantic_validation")
            self.assertFalse(manifest["semantic_recovery"]["recovered"])
            self.assertEqual(
                manifest["semantic_recovery"]["attempts"][0]["output_recovery"]["status"],
                "recovered",
            )
            self.assertTrue((artifact_dir / "visual_plan_candidate_semantic_repair_1.json").is_file())
            self.assertFalse((artifact_dir / "z_image_prompts.json").exists())
            self.assertIn("required_logo_conflicts_with_rendering_policy", {item["code"] for item in semantic["issues"]})


    def test_two_pass_semantic_repair_closes_truncated_json_and_normalizes_palette_type(self):
        invalid_plan = valid_plan()
        invalid_plan["visual_brief"]["must_include"].append("logo sponsor")
        invalid_plan["rendering_constraints"]["text_policy"] = "No readable text or logos."
        invalid_plan["rendering_constraints"]["logo_policy"] = (
            "The official logo is added afterward by separate compositing."
        )

        first_repair = json.loads(json.dumps(invalid_plan, ensure_ascii=False))
        first_repair["visual_brief"]["color_palette"] = ["bleu profond", "ivoire", "bois naturel"]
        # Simulate the exact Kaggle failure mode: all content is present, but
        # the final root-object brace is missing.
        first_repair_raw = json.dumps(first_repair, ensure_ascii=False)[:-1]
        second_repair = valid_plan()
        planner = RepairingFakePlanner(
            json.dumps(invalid_plan, ensure_ascii=False),
            [first_repair_raw, json.dumps(second_repair, ensure_ascii=False)],
        )

        with tempfile.TemporaryDirectory() as tmp:
            result = plan_opportunity(
                sample_opportunity(), planner, output_dir=tmp,
                run_id="two-pass-safe-semantic-repair",
                max_semantic_repair_attempts=2,
            )
            recovery = result.manifest["semantic_recovery"]
            self.assertEqual(result.manifest["status"], "ready_for_factual_review")
            self.assertEqual(len(recovery["attempts"]), 2)
            self.assertFalse(recovery["attempts"][0]["accepted"])
            self.assertEqual(
                recovery["attempts"][0]["output_recovery"]["strategy"],
                "closed_missing_trailing_containers",
            )
            self.assertEqual(
                recovery["attempts"][0]["schema_normalizations"],
                ["visual_brief.color_palette:list[str]->string_joined_with_comma"],
            )
            self.assertTrue(recovery["attempts"][1]["accepted"])
            self.assertIn(
                "required_logo_conflicts_with_rendering_policy",
                "\n".join(planner.repair_calls[1]["validation_errors"]),
            )
            self.assertEqual(result.visual_plan, second_repair)
            self.assertTrue((result.artifact_dir / "planner_output_semantic_repair_1_normalized.json").is_file())
            self.assertTrue((result.artifact_dir / "planner_output_semantic_repair_2_normalized.json").is_file())
            self.assertEqual(
                json.loads((result.artifact_dir / "planner_output_semantically_accepted.txt").read_text()),
                second_repair,
            )

    def test_semantic_repair_retries_english_and_readable_text_failures(self):
        invalid_plan = valid_plan()
        invalid_plan["generation_prompt"] = (
            "Illustrer une personne devant une interface lisible, avec du texte visible et un logo. "
            "Créer une scène détaillée dans un espace de travail neutre et professionnel."
        )
        invalid_plan["visual_brief"]["must_include"].append("logo officiel")
        invalid_plan["rendering_constraints"]["text_policy"] = "No readable text or logos."
        invalid_plan["rendering_constraints"]["logo_policy"] = (
            "The official logo is added afterward by separate compositing."
        )
        first_repair = json.loads(json.dumps(invalid_plan, ensure_ascii=False))
        first_repair["generation_prompt"] = (
            "Créer une illustration avec une interface lisible et un logo, sans texte visible. "
            "Cette scène présente un adulte dans un environnement de travail professionnel."
        )
        planner = RepairingFakePlanner(
            json.dumps(invalid_plan, ensure_ascii=False),
            [json.dumps(first_repair, ensure_ascii=False), json.dumps(valid_plan(), ensure_ascii=False)],
        )
        with tempfile.TemporaryDirectory() as tmp:
            result = plan_opportunity(
                sample_opportunity(), planner, output_dir=tmp,
                run_id="two-pass-language-text-repair",
                max_semantic_repair_attempts=2,
            )
            self.assertEqual(result.manifest["status"], "ready_for_factual_review")
            self.assertEqual(len(result.manifest["semantic_recovery"]["attempts"]), 2)
            self.assertFalse(result.manifest["semantic_recovery"]["attempts"][0]["accepted"])
            first_codes = {item["code"] for item in result.manifest["semantic_recovery"]["attempts"][0]["output_semantic_issues"]}
            self.assertIn("generation_prompt_must_be_english", first_codes)
            self.assertTrue(result.manifest["semantic_recovery"]["attempts"][1]["accepted"])

    def test_semantic_repair_attempt_limit_is_bounded(self):
        planner = FakePlanner(json.dumps(valid_plan(), ensure_ascii=False))
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError, "max_semantic_repair_attempts"):
                plan_opportunity(
                    sample_opportunity(), planner, output_dir=tmp,
                    max_semantic_repair_attempts=3,
                )

    def test_invalid_palette_contract_blocks_factual_review(self):
        plan = valid_plan()
        plan["visual_brief"]["color_palette"] = "bleu profond et lumière crue"
        planner = FakePlanner(json.dumps(plan, ensure_ascii=False))
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(PipelineExecutionError) as raised:
                plan_opportunity(
                    sample_opportunity(), planner, output_dir=tmp, run_id="semantic-palette-block"
                )
            artifact_dir = raised.exception.artifact_dir
            manifest = json.loads((artifact_dir / "manifest.json").read_text(encoding="utf-8"))
            semantic = json.loads((artifact_dir / "semantic_validation.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["status"], "blocked_semantic_validation")
            self.assertEqual(manifest["stages"]["semantic_validation"], "failed")
            issue = next(item for item in semantic["issues"] if item["code"] == "lighting_descriptor_in_color_palette")
            self.assertEqual(issue["severity"], "error")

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
