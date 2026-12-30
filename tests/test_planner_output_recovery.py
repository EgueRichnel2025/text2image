import json
import unittest

from text2image.planner.output_recovery import recover_planner_output
from text2image.planner.contracts import validate_visual_plan


def valid_plan():
    return {
        "visual_brief": {
            "main_subject": "Candidat à un programme",
            "scene": "Une personne travaille devant un ordinateur",
            "actors_and_objects": ["une personne", "ordinateur"],
            "action": "préparer une candidature",
            "environment": "espace de travail neutre",
            "composition": "plan moyen horizontal",
            "visual_style": "illustration éditoriale 3D",
            "mood_and_lighting": "ambiance concentrée, lumière douce",
            "color_palette": "bleu, blanc et bois clair",
            "must_include": ["personne", "ordinateur"],
            "must_avoid": ["logo", "texte lisible"],
            "factual_basis": ["La candidature se fait en ligne."],
            "uncertainties": [],
        },
        "generation_prompt": (
            "Create a polished wide 16:9 editorial illustration of one applicant "
            "working at a laptop in a neutral study space, with a calm composition, "
            "soft natural light, blue and white colors, and no readable text or logos."
        ),
        "rendering_constraints": {
            "aspect_ratio": "16:9",
            "text_policy": "No readable text.",
            "logo_policy": "No generated logo.",
            "factual_policy": "Use only the source facts.",
        },
    }


class PlannerOutputRecoveryTests(unittest.TestCase):
    def test_extracts_valid_object_followed_by_extra_content(self):
        plan = valid_plan()
        raw = "```json\n" + json.dumps(plan, ensure_ascii=False) + "\n```\nextra output"
        recovered = recover_planner_output(raw)
        self.assertIsNotNone(recovered)
        self.assertEqual(recovered.strategy, "extracted_wrapped_object_with_trailing_content")
        self.assertEqual(validate_visual_plan(recovered.json_text), [])
        self.assertEqual(json.loads(recovered.json_text), plan)

    def test_merges_disjoint_root_fragments_from_adjacent_json_objects(self):
        plan = valid_plan()
        first = json.dumps({"visual_brief": plan["visual_brief"]}, ensure_ascii=False)
        second = json.dumps(
            {
                "generation_prompt": plan["generation_prompt"],
                "rendering_constraints": plan["rendering_constraints"],
            },
            ensure_ascii=False,
        )
        recovered = recover_planner_output(first + "\n" + second)
        self.assertIsNotNone(recovered)
        self.assertEqual(recovered.strategy, "merged_disjoint_root_fragments")
        self.assertEqual(json.loads(recovered.json_text), plan)

    def test_does_not_guess_when_required_fragment_is_missing(self):
        partial = json.dumps({"visual_brief": valid_plan()["visual_brief"]})
        self.assertIsNone(recover_planner_output(partial))

    def test_does_not_merge_conflicting_duplicate_root_keys(self):
        plan = valid_plan()
        conflicting = dict(plan["visual_brief"])
        conflicting["main_subject"] = "Sujet différent"
        raw = "\n".join(
            [
                json.dumps({"visual_brief": plan["visual_brief"]}, ensure_ascii=False),
                json.dumps({"visual_brief": conflicting}, ensure_ascii=False),
                json.dumps({"generation_prompt": plan["generation_prompt"]}, ensure_ascii=False),
                json.dumps({"rendering_constraints": plan["rendering_constraints"]}, ensure_ascii=False),
            ]
        )
        self.assertIsNone(recover_planner_output(raw))

    def test_rejects_objects_with_unrecognized_root_keys(self):
        plan = valid_plan()
        plan["unverified_extra"] = "do not silently remove me"
        self.assertIsNone(recover_planner_output(json.dumps(plan, ensure_ascii=False)))


if __name__ == "__main__":
    unittest.main()
