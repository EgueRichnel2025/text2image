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
        plan["visual_brief"]["factual_basis"] = ["Le programme cible les femmes entrepreneures."]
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

    def test_lighting_in_palette_is_blocking_but_opposing_lighting_is_warning(self):
        plan = valid_plan()
        plan["visual_brief"]["color_palette"] = "bleu profond et lumière crue"
        issues = validate_visual_plan_semantics(plan)
        codes = {issue["code"] for issue in issues}
        self.assertIn("lighting_descriptor_in_color_palette", codes)
        self.assertIn("lighting_description_conflict", codes)
        palette_issue = next(issue for issue in issues if issue["code"] == "lighting_descriptor_in_color_palette")
        lighting_conflict = next(issue for issue in issues if issue["code"] == "lighting_description_conflict")
        self.assertEqual(palette_issue["severity"], "error")
        self.assertEqual(lighting_conflict["severity"], "warning")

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

    def test_unanchored_factual_basis_claim_is_blocking(self):
        plan = valid_plan()
        plan["visual_brief"]["factual_basis"] = [
            "la reconnaissance internationale des diplômes et qualifications"
        ]
        source = {
            "title": "Bourses d’études BID",
            "description": "Programmes de bourses pour licence, master et doctorat.",
            "target_audience": "Ressortissants des pays membres.",
        }
        issues = validate_visual_plan_semantics(plan, source=source)
        issue = next(item for item in issues if item["code"] == "unanchored_factual_basis_claim")
        self.assertEqual(issue["severity"], "error")
        self.assertIn("visual_brief.factual_basis[0]", issue["fields"])

    def test_source_grounded_factual_basis_is_allowed(self):
        plan = valid_plan()
        plan["visual_brief"]["factual_basis"] = [
            "Le concours invite les jeunes innovateurs à proposer une solution d'IA."
        ]
        source = {
            "description": "Le concours invite les jeunes innovateurs à proposer une solution d'intelligence artificielle."
        }
        issues = validate_visual_plan_semantics(plan, source=source)
        self.assertNotIn("unanchored_factual_basis_claim", {item["code"] for item in issues})

    def test_nationality_cannot_be_rewritten_as_residency(self):
        plan = valid_plan()
        plan["visual_brief"]["main_subject"] = "Étudiants résidents des pays membres"
        plan["visual_brief"]["must_include"] = ["étudiant résident", "ordinateur"]
        plan["visual_brief"]["factual_basis"] = ["Bourses pour les ressortissants des pays membres"]
        source = {
            "description": "La bourse est ouverte aux ressortissants des pays membres, dont le Bénin."
        }
        codes = {item["code"] for item in validate_visual_plan_semantics(plan, source=source)}
        self.assertIn("residency_nationality_mismatch", codes)

    def test_unsupported_mentor_or_guide_relationship_is_blocking(self):
        plan = valid_plan()
        plan["visual_brief"]["scene"] = "Un adulte guide une jeune personne dans un atelier."
        plan["visual_brief"]["action"] = "Un mentor accompagne le jeune candidat."
        plan["generation_prompt"] = (
            "Create a wide 16:9 editorial illustration. An adult guides a young applicant "
            "through a workshop, with a laptop and natural daylight. Do not show logos or text."
        )
        source = {"description": "Les jeunes Africains présentent une idée ou une jeune entreprise."}
        codes = {item["code"] for item in validate_visual_plan_semantics(plan, source=source)}
        self.assertIn("unsupported_actor_relationship", codes)

    def test_logo_in_actors_and_objects_is_blocking(self):
        plan = valid_plan()
        plan["visual_brief"]["actors_and_objects"] = ["participant", "ordinateur", "logo AI Solution Makers"]
        codes = {item["code"] for item in validate_visual_plan_semantics(plan)}
        self.assertIn("required_logo_conflicts_with_rendering_policy", codes)

    def test_action_cannot_keep_individual_or_team_alternative(self):
        plan = valid_plan()
        plan["visual_brief"]["action"] = "travailler seul ou en équipe de quatre personnes"
        codes = {item["code"] for item in validate_visual_plan_semantics(plan)}
        self.assertIn("ambiguous_composition_cardinality", codes)

    def test_palette_contract_blocks_lighting_terms(self):
        plan = valid_plan()
        plan["visual_brief"]["color_palette"] = "bleu profond, vert nature et lumière douce"
        codes = {item["code"] for item in validate_visual_plan_semantics(plan)}
        self.assertIn("lighting_descriptor_in_color_palette", codes)


if __name__ == "__main__":
    unittest.main()
