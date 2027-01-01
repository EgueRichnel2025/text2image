import unittest

from text2image.planner.prompts import (
    ACTIVE_SYSTEM_PROMPT,
    ACTIVE_SYSTEM_PROMPT_VERSION,
    PROMPT_VERSIONS,
    SYSTEM_PROMPT_V0_2,
    SYSTEM_PROMPT_V0_3,
    SYSTEM_PROMPT_V0_3_1,
    SYSTEM_PROMPT_V0_4,
    SYSTEM_PROMPT_V0_4_1,
    SYSTEM_PROMPT_V0_5,
    SYSTEM_PROMPT_V0_6,
    SYSTEM_PROMPT_V0_7,
    SYSTEM_PROMPT_V0_8,
    SYSTEM_PROMPT_V0_9,
    REPAIR_SYSTEM_PROMPT_V0_4_1,
    REPAIR_SYSTEM_PROMPT_V0_5,
    REPAIR_SYSTEM_PROMPT_V0_6,
    REPAIR_SYSTEM_PROMPT_V0_7,
    REPAIR_SYSTEM_PROMPT_V0_9,
)


class PlannerRuntimeImportTests(unittest.TestCase):
    def test_original_v02_prompt_is_registered(self):
        self.assertIn("original_v0.2", PROMPT_VERSIONS)
        self.assertEqual(PROMPT_VERSIONS["original_v0.2"], SYSTEM_PROMPT_V0_2)

    def test_original_prompt_keeps_required_language_and_output_rules(self):
        self.assertIn("valeurs du brief doivent être rédigées en français", SYSTEM_PROMPT_V0_2)
        self.assertIn("generation_prompt doit être un prompt détaillé en anglais", SYSTEM_PROMPT_V0_2)
        self.assertIn("un seul objet JSON valide", SYSTEM_PROMPT_V0_2)

    def test_active_prompt_restores_exact_json_object_contract(self):
        self.assertIs(ACTIVE_SYSTEM_PROMPT, SYSTEM_PROMPT_V0_9)
        self.assertEqual(ACTIVE_SYSTEM_PROMPT_VERSION, "event_specific_art_direction_v0.9")
        self.assertIn("IDENTITÉ EVENTLINK", ACTIVE_SYSTEM_PROMPT)
        self.assertIn("PAS DE STYLE UNIVERSEL", ACTIVE_SYSTEM_PROMPT)
        self.assertIn("SOBRIÉTÉ VISUELLE", ACTIVE_SYSTEM_PROMPT)
        self.assertIn("PROCESSUS DE DIRECTION ARTISTIQUE V0.9", ACTIVE_SYSTEM_PROMPT)
        self.assertIn("CONCEPT HÉRO", ACTIVE_SYSTEM_PROMPT)
        self.assertIn("AUTOCONTRÔLE DU BRIEF", ACTIVE_SYSTEM_PROMPT)
        for required_rule in (
            "ÉTAT DE LA BOURSE OU DE LA SÉLECTION",
            "IDENTITÉ ET DESTINATION",
            "TEXTE DANS L'IMAGE",
            "SCÈNE ANCRÉE DANS L'ACTIVITÉ",
            "FIDÉLITÉ DES FAITS",
            "ACTEURS ET RELATIONS",
            "COMPOSITION UNIQUE",
            "LOGOS ET TEXTE",
            "COULEURS ET LUMIÈRE",
            "CONTRAT JSON",
            "SQUELETTE À RESPECTER",
        ):
            self.assertIn(required_rule, SYSTEM_PROMPT_V0_6)
        self.assertIn('"text_policy"', SYSTEM_PROMPT_V0_6)
        self.assertIn('"logo_policy"', SYSTEM_PROMPT_V0_6)
        self.assertIn('"factual_policy"', SYSTEM_PROMPT_V0_6)
        self.assertIn("réparateur de sortie JSON", REPAIR_SYSTEM_PROMPT_V0_5)
        self.assertIn("bénéficiaire d'une bourse non encore attribuée", REPAIR_SYSTEM_PROMPT_V0_6)
        for repair_rule in (
            "generation_prompt doit être rédigé exclusivement en anglais",
            "readable interface",
            "Ne place aucun logo",
            "objet JSON complet",
            "sans Markdown",
        ):
            self.assertIn(repair_rule, REPAIR_SYSTEM_PROMPT_V0_6)

    def test_experimental_prompts_remain_registered_for_traceability(self):
        self.assertIn("grounded_coherence_v0.3", PROMPT_VERSIONS)
        self.assertIn("grounded_coherence_v0.3.1", PROMPT_VERSIONS)
        self.assertIn("grounded_coherence_v0.4", PROMPT_VERSIONS)
        self.assertIn("grounded_coherence_v0.4.1", PROMPT_VERSIONS)
        self.assertIn("grounded_coherence_v0.5", PROMPT_VERSIONS)
        self.assertIn("grounded_coherence_v0.6", PROMPT_VERSIONS)
        self.assertIn("grounded_coherence_v0.7", PROMPT_VERSIONS)
        self.assertIn("event_specific_campaign_v0.8", PROMPT_VERSIONS)
        self.assertIn("event_specific_art_direction_v0.9", PROMPT_VERSIONS)
        self.assertIn("RÉPARATION DE DIRECTION ARTISTIQUE V0.9", REPAIR_SYSTEM_PROMPT_V0_9)
        self.assertIn("color_palette : UNE SEULE CHAÎNE JSON NON VIDE", SYSTEM_PROMPT_V0_7)
        self.assertIn("Jamais un tableau", SYSTEM_PROMPT_V0_7)
        self.assertIn("color_palette est TOUJOURS une seule chaîne", REPAIR_SYSTEM_PROMPT_V0_7)
        self.assertIn("generation_prompt doit être entièrement réécrit en anglais", REPAIR_SYSTEM_PROMPT_V0_7)
        self.assertIn("factual_basis est toujours une liste", SYSTEM_PROMPT_V0_3_1)
        self.assertIn("generation_prompt est uniquement en anglais", SYSTEM_PROMPT_V0_3_1)
        self.assertLess(len(SYSTEM_PROMPT_V0_3_1), len(SYSTEM_PROMPT_V0_3))
        self.assertLess(len(SYSTEM_PROMPT_V0_3_1), 2000)

    def test_runtime_module_imports_without_loading_torch(self):
        from text2image.planner.inference import VisualPlannerRuntime, load_visual_planner

        self.assertTrue(callable(load_visual_planner))
        self.assertTrue(hasattr(VisualPlannerRuntime, "generate_raw"))
        self.assertTrue(hasattr(VisualPlannerRuntime, "generate_plan"))


if __name__ == "__main__":
    unittest.main()
