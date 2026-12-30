import json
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


    def test_kaggle_v06_scholarship_regression_blocks_unsupported_gender_and_french_prompt(self):
        plan = valid_plan()
        plan["visual_brief"]["main_subject"] = "Une étudiante ou un homme adulte prépare ses études"
        plan["generation_prompt"] = (
            "Illustrer une étudiante ou un homme adulte en préparation ou en cours d'étude "
            "universitaire dans un espace de formation technique ou de licence. Utiliser un "
            "ordinateur portable, des supports de cours et un environnement universitaire "
            "abstrait, sans imposer un ordinateur en cours de présentation ou de sélection, "
            "d'interface de candidature ou de texte lisible. Éclairage naturel doux et "
            "ambiance universitaire, composition trois-quarts, style éditorial 3D semi-réaliste."
        )
        issues = validate_visual_plan_semantics(
            plan,
            source={"description": "Scholarship programmes are open to citizens of member countries."},
        )
        codes = {issue["code"] for issue in issues}
        self.assertIn("unsupported_gender_attribute", codes)
        self.assertIn("generation_prompt_must_be_english", codes)

    def test_kaggle_v06_innovation_regression_blocks_readable_interface_request(self):
        plan = valid_plan()
        plan["generation_prompt"] = (
            "Create a polished 16:9 editorial illustration of a small innovation team. "
            "Use a laptop with a readable presentation interface and a neutral screen background."
        )
        codes = {
            issue["code"]
            for issue in validate_visual_plan_semantics(plan)
        }
        self.assertIn("prompt_requests_readable_text_conflicts_with_policy", codes)

    def test_kaggle_v06_hackathon_regression_blocks_readable_ui_and_positive_logo(self):
        plan = valid_plan()
        plan["visual_brief"]["actors_and_objects"] = [
            "four adult participants", "laptop", "presentation interface", "logos"
        ]
        plan["visual_brief"]["must_include"] = [
            "team of four", "laptop", "readable presentation interface", "logos"
        ]
        plan["generation_prompt"] = (
            "Create a polished 16:9 editorial illustration of four adults presenting a "
            "technical demonstration. Use a readable presentation interface on the laptop."
        )
        issues = validate_visual_plan_semantics(plan)
        codes = {issue["code"] for issue in issues}
        self.assertIn("prompt_requests_readable_text_conflicts_with_policy", codes)
        self.assertIn("required_logo_conflicts_with_rendering_policy", codes)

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

    def test_unsupported_australian_identity_is_blocking(self):
        plan = valid_plan()
        plan["generation_prompt"] = (
            "Create a polished wide 16:9 editorial illustration of an Australian "
            "participant working on a virtual hackathon project. Use neutral colors "
            "and soft lighting; do not include logos or readable text."
        )
        issues = validate_visual_plan_semantics(
            plan,
            source={"description": "A worldwide online hackathon for developers."},
        )
        issue = next(
            item for item in issues
            if item["code"] == "unsupported_country_or_nationality_attribute"
        )
        self.assertEqual(issue["severity"], "error")
        self.assertIn("generation_prompt", issue["fields"])

    def test_country_identity_is_allowed_when_source_names_it(self):
        plan = valid_plan()
        plan["generation_prompt"] = (
            "Create a polished wide 16:9 editorial illustration of an Australian "
            "participant working on a project, with neutral colors and soft lighting."
        )
        issues = validate_visual_plan_semantics(
            plan,
            source={"description": "An Australian innovation programme for developers."},
        )
        self.assertNotIn(
            "unsupported_country_or_nationality_attribute",
            {item["code"] for item in issues},
        )

    def test_plural_brand_logo_in_actor_list_conflicts_with_no_logos_policy(self):
        plan = valid_plan()
        plan["visual_brief"]["actors_and_objects"] = ["participant", "logos AI Solution Makers"]
        plan["rendering_constraints"]["text_policy"] = (
            "No readable text, titles, dates, logos, or names inside the generated image."
        )
        plan["rendering_constraints"]["logo_policy"] = (
            "The official logo must be added afterward by compositing."
        )
        issues = validate_visual_plan_semantics(plan)
        issue = next(
            item for item in issues
            if item["code"] == "required_logo_conflicts_with_rendering_policy"
        )
        self.assertEqual(issue["severity"], "error")
        self.assertIn("visual_brief.actors_and_objects", issue["fields"])

    def test_source_faithful_scholarship_plan_passes(self):
        plan = {
            "visual_brief": {
                "main_subject": "Un candidat à un programme de bourse de la Banque islamique de développement",
                "scene": "Une personne prépare en ligne une candidature à un programme de bourse depuis un espace de travail neutre.",
                "actors_and_objects": ["un candidat", "un ordinateur portable", "une interface abstraite illisible"],
                "action": "préparer une candidature en ligne",
                "environment": "espace de travail neutre avec un ordinateur portable",
                "composition": "plan moyen horizontal montrant un seul candidat devant son ordinateur",
                "visual_style": "illustration éditoriale 3D semi-réaliste",
                "mood_and_lighting": "ambiance concentrée, éclairage doux et naturel",
                "color_palette": "bleu profond, or discret et blanc",
                "must_include": ["un candidat", "un ordinateur portable", "une interface abstraite illisible"],
                "must_avoid": ["logo BID ou logo inventé", "texte lisible", "nom ou identité personnelle", "certificat d'admission", "insigne universitaire"],
                "factual_basis": [
                    "La BID ouvre ses programmes de bourses pour l'année académique 2027–2028 aux ressortissants de ses pays membres, dont le Bénin.",
                    "Les programmes annoncés couvrent les études de licence, la formation technique et professionnelle, le master ès sciences, les études doctorales et les recherches postdoctorales en hautes technologies.",
                    "La candidature se fait en ligne sur le portail officiel de la BID.",
                ],
                "uncertainties": ["Les modalités précises de prise en charge doivent être vérifiées dans les détails de chaque programme."],
            },
            "generation_prompt": (
                "Create a polished 16:9 semi-realistic 3D editorial illustration of one scholarship "
                "applicant preparing an online application at a laptop in a neutral study space. "
                "Show the person from a three-quarter rear view, with an abstract form represented "
                "only by unreadable interface blocks on the screen. Use a deep blue, restrained gold, "
                "and white palette with soft natural lighting. Do not include logos, legible text, names, "
                "certificates, institutional seals, or evidence of acceptance."
            ),
            "rendering_constraints": {
                "aspect_ratio": "16:9",
                "text_policy": "No readable text, names, or logos.",
                "logo_policy": "No generated logo; an official asset may be composited separately after review.",
                "factual_policy": "Use only the supplied source record; do not imply admission or selection.",
            },
        }
        source = {
            "title": "Bourses d’études de la Banque islamique de développement 2027–2028",
            "description": "La Banque islamique de développement ouvre ses programmes de bourses pour l’année académique 2027–2028 aux ressortissants de ses pays membres, dont le Bénin. Les programmes annoncés couvrent les études de licence et la formation technique et professionnelle, le master ès sciences, ainsi que les études doctorales et recherches postdoctorales en hautes technologies. La candidature se fait en ligne sur le portail officiel de la BID.",
            "organizer": "Banque islamique de développement (BID)",
            "location": "Candidats des pays membres, dont le Bénin ; études selon programme",
            "target_audience": "Ressortissants des pays membres de la BID ; candidats à la licence, formation technique et professionnelle, master, doctorat ou recherche postdoctorale selon les critères de chaque programme.",
            "notes": "Ne pas présenter cette bourse comme une prise en charge identique pour tous les niveaux.",
            "category": "Bourse",
        }
        codes = {item["code"] for item in validate_visual_plan_semantics(plan, source=source)}
        self.assertNotIn("unanchored_factual_basis_claim", codes)
        self.assertNotIn("residency_nationality_mismatch", codes)
        self.assertNotIn("unsupported_country_or_nationality_attribute", codes)
        self.assertNotIn("required_logo_conflicts_with_rendering_policy", codes)
        self.assertNotIn("generation_prompt_must_be_english", codes)

    def test_source_faithful_ai_hackathon_plan_passes(self):
        plan = {
            "visual_brief": {
                "main_subject": "Un participant préparant une démonstration d'intelligence artificielle",
                "scene": "Une personne construit puis présente une démonstration d'IA lors d'un hackathon virtuel.",
                "actors_and_objects": ["un participant", "un ordinateur portable", "une interface abstraite de démonstration", "une fenêtre de visioconférence représentant un panel"],
                "action": "présenter une démonstration technique à un panel en ligne",
                "environment": "espace de travail neutre évoquant un hackathon virtuel",
                "composition": "un participant au premier plan devant son ordinateur, avec le panel représenté dans une fenêtre vidéo à l'écran",
                "visual_style": "illustration éditoriale 3D semi-réaliste",
                "mood_and_lighting": "ambiance concentrée et collaborative, éclairage doux de bureau",
                "color_palette": "bleu nuit, vert et gris neutre",
                "must_include": ["un participant", "un ordinateur portable", "une interface abstraite", "une fenêtre vidéo du panel"],
                "must_avoid": ["logos et marques", "texte lisible", "données personnelles", "drapeaux", "prix ou frais inventés"],
                "factual_basis": [
                    "AI Solution Makers organise un hackathon virtuel de 72 heures autour de cinq axes techniques.",
                    "Les participants construisent une démonstration sur un problème concret et la présentent à un panel.",
                    "Deux sessions sont annoncées : du 6 au 8 janvier 2027 et du 5 au 7 février 2027.",
                    "Les candidatures sont acceptées au fil de l'eau jusqu'à ce que les places soient remplies.",
                ],
                "uncertainties": ["La fiche source ne précise pas de date limite fixe."],
            },
            "generation_prompt": (
                "Create a polished 16:9 semi-realistic 3D editorial illustration for a virtual AI hackathon. "
                "Show one participant at a laptop presenting an abstract AI demonstration to a small "
                "video-call panel displayed on a secondary screen. Keep every interface element as "
                "unreadable shapes without letters, numbers, logos, flags, or personal data. Use a "
                "midnight-blue, green, and neutral-gray palette with soft, even workspace lighting. "
                "The scene is a conceptual illustration, not a depiction of a participant's nationality."
            ),
            "rendering_constraints": {
                "aspect_ratio": "16:9",
                "text_policy": "No readable text, logos, flags, or personal data.",
                "logo_policy": "No generated logos; official assets require a separate approved compositing step.",
                "factual_policy": "Use only the supplied source record; do not invent participants' identities or nationalities.",
            },
        }
        source = {
            "title": "AI Solution Makers Hackathon – éditions janvier et février 2027",
            "description": "AI Solution Makers organise un hackathon virtuel de 72 heures autour de cinq axes techniques. Les participants travaillent seuls ou en équipe de quatre personnes maximum sur un problème concret, construisent une démonstration et la présentent à un panel. Deux sessions sont annoncées : du 6 au 8 janvier 2027 et du 5 au 7 février 2027. Les candidatures sont acceptées au fil de l’eau jusqu’à ce que les places soient remplies.",
            "organizer": "AI Solution Makers",
            "location": "En ligne ; participation annoncée worldwide",
            "target_audience": "Développeurs, chercheurs, professionnels et équipes interdisciplinaires",
            "notes": "La page n’indique pas de date limite fixe.",
            "category": "Hackathon",
        }
        codes = {item["code"] for item in validate_visual_plan_semantics(plan, source=source)}
        self.assertNotIn("unsupported_country_or_nationality_attribute", codes)
        self.assertNotIn("required_logo_conflicts_with_rendering_policy", codes)
        self.assertNotIn("prompt_requests_readable_text_conflicts_with_policy", codes)
        self.assertNotIn("lighting_descriptor_in_color_palette", codes)
        self.assertNotIn("ambiguous_composition_cardinality", codes)


    def test_model_input_embedded_source_json_enforces_nationality_residency_distinction(self):
        plan = valid_plan()
        plan["visual_brief"]["main_subject"] = "Un candidat résident d'un pays africain admissible"
        source_record = {
            "title": "Programme de bourse",
            "description": "Le programme est ouvert aux citoyens de pays africains admissibles.",
            "audience": "Citoyens de pays africains admissibles.",
            "deadline": "15 janvier 2027",
        }
        model_input = "Analyse cette fiche.\nFICHE SOURCE :\n" + json.dumps(source_record, ensure_ascii=False)
        issues = validate_visual_plan_semantics(plan, source={"model_input": model_input})
        self.assertIn("residency_nationality_mismatch", {issue["code"] for issue in issues})

    def test_language_name_in_text_instruction_is_not_applicant_nationality(self):
        plan = valid_plan()
        plan["generation_prompt"] = (
            "Create a wide 16:9 editorial illustration of an emerging African researcher. "
            "Do not add text; keep the text unreadable in French."
        )
        issues = validate_visual_plan_semantics(
            plan,
            source={"audience": "African early-career researchers with a relevant doctorate."},
        )
        self.assertNotIn(
            "unsupported_country_or_nationality_attribute",
            {issue["code"] for issue in issues},
        )

    def test_host_country_does_not_establish_applicant_nationality(self):
        plan = valid_plan()
        plan["visual_brief"]["main_subject"] = "Un étudiant mauricien préparant ses études"
        source_record = {
            "title": "Mauritius-Africa Scholarship Scheme",
            "description": "La bourse finance des études dans des établissements publics mauriciens.",
            "location": "Maurice",
            "audience": "Citoyens résidents des États membres actifs de l'Union africaine ou du Commonwealth.",
        }
        model_input = "FICHE SOURCE :\n" + json.dumps(source_record, ensure_ascii=False)
        issues = validate_visual_plan_semantics(plan, source={"model_input": model_input})
        self.assertIn(
            "unsupported_country_or_nationality_attribute",
            {issue["code"] for issue in issues},
        )

    def test_readable_documents_and_data_conflict_with_no_text_policy(self):
        plan = valid_plan()
        plan["generation_prompt"] = (
            "Create a wide 16:9 editorial illustration. Show readable documents and data "
            "on a laptop in a neutral research workspace, with soft daylight."
        )
        issues = validate_visual_plan_semantics(plan)
        self.assertIn(
            "prompt_requests_readable_text_conflicts_with_policy",
            {issue["code"] for issue in issues},
        )

    def test_positive_keep_text_readable_is_not_masked_by_earlier_negative_clause(self):
        plan = valid_plan()
        plan["generation_prompt"] = (
            "Create a wide illustration. Do not depict sensitive data, add a logo, "
            "and keep the text readable in French. Use a neutral workspace."
        )
        issues = validate_visual_plan_semantics(plan)
        self.assertIn(
            "prompt_requests_readable_text_conflicts_with_policy",
            {issue["code"] for issue in issues},
        )

    def test_open_scholarship_application_cannot_show_subject_as_awardee(self):
        plan = valid_plan()
        plan["visual_brief"]["main_subject"] = "Un étudiant africain recevant une bourse"
        source_record = {
            "title": "Scholarship 2027",
            "description": "Les candidatures à la bourse sont ouvertes jusqu'au 15 janvier 2027.",
            "audience": "Candidats étudiants.",
            "deadline": "15 janvier 2027",
        }
        model_input = "FICHE SOURCE :\n" + json.dumps(source_record, ensure_ascii=False)
        issues = validate_visual_plan_semantics(plan, source={"model_input": model_input})
        self.assertIn("unconfirmed_award_status", {issue["code"] for issue in issues})

if __name__ == "__main__":
    unittest.main()
