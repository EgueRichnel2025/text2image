import unittest

from text2image.planner.semantic_validation import validate_visual_plan_semantics


def valid_plan():
    return {
        "visual_brief": {
            "main_subject": "Jeunes innovateurs",
            "scene": "Une petite équipe présente un projet dans un espace neutre.",
            "actors_and_objects": ["équipe", "ordinateur portable"],
            "action": "présenter une idée",
            "environment": "espace de démonstration neutre",
            "composition": "plan large avec une équipe au premier plan",
            "visual_style": "illustration éditoriale 3D semi-réaliste",
            "mood_and_lighting": "ambiance positive et lumière naturelle",
            "color_palette": "bleu profond et tons chauds",
            "must_include": ["équipe", "ordinateur"],
            "must_avoid": ["logo inventé"],
            "factual_basis": ["concours destiné aux jeunes innovateurs"],
            "uncertainties": [],
        },
        "generation_prompt": (
            "Create a wide 16:9 semi-realistic 3D editorial illustration. "
            "Show a small team presenting a generic idea in a neutral space, "
            "with natural daylight, deep blue and warm colors. Do not add logos."
        ),
        "rendering_constraints": {
            "aspect_ratio": "16:9",
            "text_policy": "No readable text or logos.",
            "logo_policy": "The EventLink logo is added in a separate compositing step.",
            "factual_policy": "Do not invent unsupported facts.",
        },
    }


class VisualPlanSemanticTests(unittest.TestCase):
    def test_french_generation_prompt_is_blocking(self):
        plan = valid_plan()
        plan["generation_prompt"] = (
            "Créez une illustration éditoriale. Un candidat travaille dans un environnement "
            "universitaire avec une équipe et une lumière douce. Évitez le texte lisible."
        )
        issues = validate_visual_plan_semantics(plan)
        self.assertIn("generation_prompt_must_be_english", {issue["code"] for issue in issues})

    def test_negative_readable_text_instruction_is_not_a_conflict(self):
        plan = valid_plan()
        plan["generation_prompt"] = (
            "Create a wide editorial illustration. Show a small team in a neutral workspace. "
            "Do not show an invented logo, title, caption, or readable text."
        )
        issues = validate_visual_plan_semantics(plan)
        self.assertNotIn(
            "prompt_requests_readable_text_conflicts_with_policy",
            {issue["code"] for issue in issues},
        )


    def test_positive_readable_caption_conflicts_with_no_text_policy(self):
        plan = valid_plan()
        plan["generation_prompt"] = (
            "Create a wide editorial illustration. Show a team and include a readable English caption. "
            "Use natural daylight and a neutral room without added logos."
        )
        issues = validate_visual_plan_semantics(plan)
        self.assertIn(
            "prompt_requests_readable_text_conflicts_with_policy",
            {issue["code"] for issue in issues},
        )


    def test_consistent_plan_has_no_issues(self):
        self.assertEqual(validate_visual_plan_semantics(valid_plan()), [])

    def test_unsupported_gender_is_blocking(self):
        plan = valid_plan()
        plan["visual_brief"]["main_subject"] = "Un étudiant masculin prépare son projet"
        plan["visual_brief"]["actors_and_objects"] = ["adult male student", "ordinateur"]
        plan["generation_prompt"] = (
            "Create a wide 16:9 editorial illustration. Depict an adult male student "
            "working on a generic project at a desk in a neutral room, with soft daylight."
        )
        issues = validate_visual_plan_semantics(
            plan,
            source={"description": "Un concours pour les étudiants."},
        )
        self.assertIn("unsupported_gender_attribute", {issue["code"] for issue in issues})
        self.assertEqual(
            next(
                issue for issue in issues
                if issue["code"] == "unsupported_gender_attribute"
            )["severity"],
            "error",
        )

    def test_gender_is_allowed_when_source_states_it(self):
        plan = valid_plan()
        plan["visual_brief"]["main_subject"] = "Un groupe de femmes entrepreneures"
        plan["visual_brief"]["actors_and_objects"] = ["femmes", "ordinateur"]
        plan["generation_prompt"] = (
            "Create a wide 16:9 editorial illustration. Show a group of women "
            "presenting a project in a neutral workspace with natural daylight."
        )
        issues = validate_visual_plan_semantics(
            plan,
            source={"description": "Le programme cible les femmes entrepreneures."},
        )
        self.assertNotIn("unsupported_gender_attribute", {issue["code"] for issue in issues})

    def test_logo_requirement_conflicts_with_separate_compositing_policy(self):
        plan = valid_plan()
        plan["visual_brief"]["must_include"].append("logo BID")
        issues = validate_visual_plan_semantics(plan)
        self.assertIn(
            "required_logo_conflicts_with_rendering_policy",
            {issue["code"] for issue in issues},
        )

    def test_negative_logo_instruction_is_not_misread_as_a_logo_request(self):
        plan = valid_plan()
        plan["generation_prompt"] = (
            "Create a wide 16:9 editorial illustration. Show a team presenting an idea "
            "in a neutral room with daylight. Do not show a logo or readable text."
        )
        issues = validate_visual_plan_semantics(plan)
        self.assertNotIn(
            "prompt_logo_conflicts_with_rendering_policy",
            {issue["code"] for issue in issues},
        )

    def test_positive_logo_request_in_prompt_is_blocking(self):
        plan = valid_plan()
        plan["generation_prompt"] = (
            "Create a wide 16:9 editorial illustration. Show a team presenting an idea "
            "and include the official sponsor logo in the scene, with natural daylight."
        )
        issues = validate_visual_plan_semantics(plan)
        self.assertIn(
            "prompt_logo_conflicts_with_rendering_policy",
            {issue["code"] for issue in issues},
        )

    def test_generic_repetition_is_not_reported_as_prompt_noise(self):
        plan = valid_plan()
        plan["generation_prompt"] = (
            "Create a wide 16:9 editorial illustration. Show a specific project in a "
            "neutral space and avoid a specific sponsor or place."
        )
        issues = validate_visual_plan_semantics(plan)
        self.assertNotIn("repeated_prompt_phrases", {issue["code"] for issue in issues})

    def test_single_person_brief_conflicts_with_group_prompt(self):
        plan = valid_plan()
        plan["visual_brief"]["composition"] = "plan moyen avec une seule personne visible"
        issues = validate_visual_plan_semantics(plan)
        self.assertIn(
            "composition_prompt_cardinality_conflict",
            {issue["code"] for issue in issues},
        )

    def test_individual_or_team_alternative_in_prompt_is_blocking(self):
        plan = valid_plan()
        plan["generation_prompt"] = (
            "Create a 16:9 editorial illustration. Depict a developer or a small team "
            "of four working on an AI demonstration in a neutral workspace. "
            "Use natural daylight and no logos or readable text."
        )
        issues = validate_visual_plan_semantics(plan)
        issue = next(
            item for item in issues
            if item["code"] == "ambiguous_composition_cardinality"
        )
        self.assertEqual(issue["severity"], "error")
        self.assertIn("generation_prompt", issue["fields"])

    def test_individual_or_team_alternative_in_french_brief_is_blocking(self):
        plan = valid_plan()
        plan["visual_brief"]["main_subject"] = "Un développeur ou une équipe de quatre personnes"
        issues = validate_visual_plan_semantics(plan)
        codes = {item["code"] for item in issues}
        self.assertIn("ambiguous_composition_cardinality", codes)

    def test_group_selected_without_alternative_is_not_ambiguous(self):
        plan = valid_plan()
        plan["visual_brief"]["main_subject"] = "Une équipe de quatre jeunes développeurs"
        plan["visual_brief"]["scene"] = "Quatre développeurs collaborent autour d'un ordinateur."
        plan["visual_brief"]["actors_and_objects"] = ["quatre développeurs", "ordinateur"]
        plan["visual_brief"]["composition"] = "Plan large montrant les quatre personnes."
        plan["generation_prompt"] = (
            "Create a wide 16:9 editorial illustration showing four developers "
            "collaborating around one laptop in a neutral workspace, with natural daylight. "
            "Do not show logos or readable text."
        )
        issues = validate_visual_plan_semantics(plan)
        self.assertNotIn("ambiguous_composition_cardinality", {item["code"] for item in issues})

    def test_lighting_in_palette_and_opposing_lighting_are_warnings(self):
        plan = valid_plan()
        plan["visual_brief"]["color_palette"] = "bleu profond et lumière crue"
        issues = validate_visual_plan_semantics(plan)
        codes = {issue["code"] for issue in issues}
        self.assertIn("lighting_descriptor_in_color_palette", codes)
        self.assertIn("lighting_description_conflict", codes)
        self.assertTrue(all(issue["severity"] == "warning" for issue in issues))

    def test_common_instruction_bigrams_are_not_repetition_warnings(self):
        plan = valid_plan()
        plan["generation_prompt"] = (
            "Create a wide 16:9 editorial illustration. Show a neutral team and use a "
            "balanced view. Do not show a logo. Do not add text. Show a main subject and "
            "use a clear scene. Review a draft and avoid a stage."
        )
        issues = validate_visual_plan_semantics(plan)
        self.assertNotIn("repeated_prompt_phrases", {issue["code"] for issue in issues})


    def test_repeated_prompt_phrase_is_a_warning(self):
        plan = valid_plan()
        plan["generation_prompt"] = plan["generation_prompt"].replace(
            "Do not add logos.", "Do not add logos or readable text, readable text."
        )
        issues = validate_visual_plan_semantics(plan)
        self.assertIn("repeated_prompt_phrases", {issue["code"] for issue in issues})


if __name__ == "__main__":
    unittest.main()
