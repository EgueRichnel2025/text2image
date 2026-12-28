import json
import unittest

from text2image.planner.contracts import validate_visual_plan


def valid_plan():
    return {
        "visual_brief": {
            "main_subject": "Jeunes innovateurs",
            "scene": "Un espace de travail générique",
            "actors_and_objects": ["deux innovateurs", "ordinateur"],
            "action": "échanger des idées",
            "environment": "espace de travail",
            "composition": "plan moyen horizontal",
            "visual_style": "illustration éditoriale 3D semi-réaliste",
            "mood_and_lighting": "lumière naturelle",
            "color_palette": "bleu et tons chauds",
            "must_include": ["innovateurs"],
            "must_avoid": ["logo inventé"],
            "factual_basis": ["défi africain"],
            "uncertainties": [],
        },
        "generation_prompt": "A detailed semi-realistic 3D editorial illustration. " * 4,
        "rendering_constraints": {
            "aspect_ratio": "16:9",
            "text_policy": "no readable text",
            "logo_policy": "no invented logo",
            "factual_policy": "no unsupported facts",
        },
    }


class VisualPlanContractTests(unittest.TestCase):
    def test_valid_object_passes(self):
        self.assertEqual(validate_visual_plan(valid_plan()), [])

    def test_valid_json_string_passes(self):
        self.assertEqual(validate_visual_plan(json.dumps(valid_plan())), [])

    def test_invalid_json_is_reported(self):
        errors = validate_visual_plan("{broken")
        self.assertTrue(any(error.startswith("invalid_json:") for error in errors))

    def test_list_field_must_be_list(self):
        plan = valid_plan()
        plan["visual_brief"]["actors_and_objects"] = "a laptop"
        self.assertIn(
            "visual_brief.actors_and_objects_must_be_list",
            validate_visual_plan(plan),
        )

    def test_wrong_aspect_ratio_fails(self):
        plan = valid_plan()
        plan["rendering_constraints"]["aspect_ratio"] = "1:1"
        self.assertIn(
            "rendering_constraints.aspect_ratio_must_be_16:9",
            validate_visual_plan(plan),
        )

    def test_missing_uncertainty_key_fails(self):
        plan = valid_plan()
        del plan["visual_brief"]["uncertainties"]
        self.assertTrue(any("visual_brief_missing_keys" in x for x in validate_visual_plan(plan)))


if __name__ == "__main__":
    unittest.main()
