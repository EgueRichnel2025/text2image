import unittest

from text2image.planner.prompts import PROMPT_VERSIONS, SYSTEM_PROMPT_V0_2


class PlannerRuntimeImportTests(unittest.TestCase):
    def test_original_v02_prompt_is_registered(self):
        self.assertIn("original_v0.2", PROMPT_VERSIONS)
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


if __name__ == "__main__":
    unittest.main()
