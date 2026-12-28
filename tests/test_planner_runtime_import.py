import unittest

from text2image.planner.prompts import ACTIVE_SYSTEM_PROMPT, PROMPT_VERSIONS, SYSTEM_PROMPT_V0_2, SYSTEM_PROMPT_V0_3, SYSTEM_PROMPT_V0_3_1


class PlannerRuntimeImportTests(unittest.TestCase):
    def test_original_v02_prompt_is_registered(self):
        self.assertIn("original_v0.2", PROMPT_VERSIONS)
        self.assertIn("factual_basis est toujours une liste", SYSTEM_PROMPT_V0_3_1)
        self.assertIn("generation_prompt est uniquement en anglais", SYSTEM_PROMPT_V0_3_1)
        self.assertLess(len(SYSTEM_PROMPT_V0_3_1), len(SYSTEM_PROMPT_V0_3))
        self.assertLess(len(SYSTEM_PROMPT_V0_3_1), 2000)
        self.assertEqual(PROMPT_VERSIONS["original_v0.2"], SYSTEM_PROMPT_V0_2)

    def test_original_prompt_keeps_required_language_and_output_rules(self):
        self.assertIn("valeurs du brief doivent être rédigées en français", SYSTEM_PROMPT_V0_2)
        self.assertIn("generation_prompt doit être un prompt détaillé en anglais", SYSTEM_PROMPT_V0_2)
        self.assertIn("un seul objet JSON valide", SYSTEM_PROMPT_V0_2)

    def test_runtime_module_imports_without_loading_torch(self):
        from text2image.planner.inference import VisualPlannerRuntime, load_visual_planner
        self.assertTrue(callable(load_visual_planner))
        self.assertTrue(hasattr(VisualPlannerRuntime, "generate_raw"))
        self.assertTrue(hasattr(VisualPlannerRuntime, "generate_plan"))


class PlannerPromptVersionTests(unittest.TestCase):
    def test_v0_3_is_the_active_system_prompt(self):
        self.assertIs(ACTIVE_SYSTEM_PROMPT, SYSTEM_PROMPT_V0_3_1)
        self.assertIn("grounded_coherence_v0.3", PROMPT_VERSIONS)
        self.assertIn("grounded_coherence_v0.3.1", PROMPT_VERSIONS)
        self.assertIn("original_v0.2", PROMPT_VERSIONS)

    def test_v0_3_explicitly_covers_observed_failure_modes(self):
        prompt = SYSTEM_PROMPT_V0_3.casefold()
        for required in (
            "genre",
            "nationalité",
            "nombre de personnes",
            "must_include",
            "logo",
            "compositing",
            "color_palette",
            "mood_and_lighting",
            "répétitions",
            "16:9",
        ):
            with self.subTest(required=required):
                self.assertIn(required.casefold(), prompt)

    def test_v0_2_remains_available_as_historical_prompt(self):
        self.assertIn("exactement ces clés", SYSTEM_PROMPT_V0_2)
        self.assertNotEqual(SYSTEM_PROMPT_V0_2, SYSTEM_PROMPT_V0_3)


if __name__ == "__main__":
    unittest.main()
