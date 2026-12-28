import unittest

from text2image.planner.prompts import (
    ACTIVE_SYSTEM_PROMPT,
    ACTIVE_SYSTEM_PROMPT_VERSION,
    PROMPT_VERSIONS,
    SYSTEM_PROMPT_V0_2,
    SYSTEM_PROMPT_V0_3,
    SYSTEM_PROMPT_V0_3_1,
)


class PlannerRuntimeImportTests(unittest.TestCase):
    def test_original_v02_prompt_is_registered(self):
        self.assertIn("original_v0.2", PROMPT_VERSIONS)
        self.assertEqual(PROMPT_VERSIONS["original_v0.2"], SYSTEM_PROMPT_V0_2)

    def test_original_prompt_keeps_required_language_and_output_rules(self):
        self.assertIn("valeurs du brief doivent être rédigées en français", SYSTEM_PROMPT_V0_2)
        self.assertIn("generation_prompt doit être un prompt détaillé en anglais", SYSTEM_PROMPT_V0_2)
        self.assertIn("un seul objet JSON valide", SYSTEM_PROMPT_V0_2)

    def test_active_system_prompt_matches_the_adapter_training_version(self):
        self.assertIs(ACTIVE_SYSTEM_PROMPT, SYSTEM_PROMPT_V0_2)
        self.assertEqual(ACTIVE_SYSTEM_PROMPT_VERSION, "original_v0.2")

    def test_experimental_prompts_remain_registered_for_traceability(self):
        self.assertIn("grounded_coherence_v0.3", PROMPT_VERSIONS)
        self.assertIn("grounded_coherence_v0.3.1", PROMPT_VERSIONS)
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
