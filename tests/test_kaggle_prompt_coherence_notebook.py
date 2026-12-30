import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK_DIR = ROOT / "notebooks/kaggle/inference/v0_5_0"
NOTEBOOK_PATH = NOTEBOOK_DIR / "Text2Image_Visual_Planner_Inference_Kaggle_V0_5.ipynb"
METADATA_PATH = NOTEBOOK_DIR / "kernel-metadata.json"


class KagglePromptCoherenceNotebookTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.notebook = json.loads(NOTEBOOK_PATH.read_text(encoding="utf-8"))
        cls.metadata = json.loads(METADATA_PATH.read_text(encoding="utf-8"))
        cls.code_cells = [
            "".join(cell["source"])
            for cell in cls.notebook["cells"]
            if cell["cell_type"] == "code"
        ]
        cls.all_source = "\n".join(
            "".join(cell.get("source", [])) for cell in cls.notebook["cells"]
        )

    def test_notebook_cells_have_unique_ids_and_compile(self):
        cell_ids = [cell.get("id") for cell in self.notebook["cells"]]
        self.assertTrue(all(isinstance(cell_id, str) and cell_id for cell_id in cell_ids))
        self.assertEqual(len(cell_ids), len(set(cell_ids)))
        for index, source in enumerate(self.code_cells):
            compile(source, f"kaggle-prompt-coherence-cell-{index}", "exec")

    def test_kernel_is_private_and_targets_the_expected_t4_account_slug(self):
        self.assertEqual(self.metadata["id"], "habiregue/text2image-visual-planner-prompt-v0-4")
        self.assertEqual(self.metadata["title"], "Text2Image Visual Planner Prompt V0-4")
        self.assertEqual(self.metadata["is_private"], "true")
        self.assertEqual(self.metadata["enable_gpu"], "true")
        self.assertEqual(self.metadata["enable_internet"], "true")
        self.assertEqual(self.metadata["machine_shape"], "NvidiaTeslaT4")

    def test_uses_only_the_three_development_records(self):
        for opportunity_id in ("TI-OPP-001", "TI-OPP-004", "TI-OPP-009"):
            self.assertIn(opportunity_id, self.all_source)
        for forbidden in ("independent_holdout_reference", "reviewer_reference"):
            self.assertNotIn(forbidden, self.all_source)

    def test_records_prompt_fingerprint_and_separate_artifact_names(self):
        self.assertIn("ACTIVE_SYSTEM_PROMPT_VERSION", self.all_source)
        self.assertIn("planner_system_prompt_sha256", self.all_source)
        self.assertIn("visual_planner_prompt_coherence_v0.4", self.all_source)
        self.assertIn("text2image_prompt_coherence_v0_4_artifacts.zip", self.all_source)
        self.assertNotIn("text2image_gpu_training_matched_v0_2_artifacts.zip", self.all_source)

    def test_notebook_is_inference_only_and_builds_verified_archive(self):
        self.assertIn('"training_performed": False', self.all_source)
        self.assertIn('"holdout_loaded": False', self.all_source)
        self.assertNotIn("trainer.train(", self.all_source)
        final_cell = "".join(self.notebook["cells"][-1]["source"])
        self.assertIn("recovery_manifest.json", final_cell)
        self.assertIn("ZipFile", final_cell)
        self.assertIn("testzip()", final_cell)
        self.assertIn("INTEGRITY: OK", final_cell)


if __name__ == "__main__":
    unittest.main()
