import json
import unittest
from pathlib import Path

from text2image.planner.contracts import validate_visual_plan
from text2image.planner.output_recovery import (
    normalize_visual_plan_schema_shapes,
    recover_planner_candidate,
)
from text2image.planner.semantic_validation import validate_visual_plan_semantics

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests/fixtures/kaggle_v0_9_repair_failures"
EXPECTED_ISSUES = {
    "TI-OPP-001": {"unsupported_gender_attribute", "generation_prompt_must_be_english"},
    "TI-OPP-004": {"prompt_requests_readable_text_conflicts_with_policy"},
    "TI-OPP-009": {
        "prompt_requests_readable_text_conflicts_with_policy",
        "required_logo_conflicts_with_rendering_policy",
    },
}


class KaggleV09FailureRegressionTests(unittest.TestCase):
    def test_actual_kaggle_repair_outputs_are_safely_recovered_and_structurally_normalized(self):
        for opportunity_id in EXPECTED_ISSUES:
            with self.subTest(opportunity_id=opportunity_id):
                source = json.loads((FIXTURES / f"{opportunity_id}_source.json").read_text(encoding="utf-8"))
                raw = (FIXTURES / f"{opportunity_id}_planner_output_semantic_repair_1.txt").read_text(encoding="utf-8")
                recovered = recover_planner_candidate(raw)
                self.assertIsNotNone(recovered)
                normalized = normalize_visual_plan_schema_shapes(recovered.json_text)
                self.assertEqual(validate_visual_plan(normalized.json_text), [])
                plan = json.loads(normalized.json_text)
                issues = validate_visual_plan_semantics(plan, source=source)
                issue_codes = {issue["code"] for issue in issues if issue["severity"] == "error"}
                self.assertEqual(issue_codes, EXPECTED_ISSUES[opportunity_id])
                self.assertIn(
                    "visual_brief.color_palette:list[str]->string_joined_with_comma",
                    normalized.normalizations,
                )

    def test_hackathon_repair_uses_only_missing_closing_delimiter_recovery(self):
        raw = (FIXTURES / "TI-OPP-009_planner_output_semantic_repair_1.txt").read_text(encoding="utf-8")
        recovered = recover_planner_candidate(raw)
        self.assertIsNotNone(recovered)
        self.assertEqual(recovered.strategy, "closed_missing_trailing_containers")


if __name__ == "__main__":
    unittest.main()
