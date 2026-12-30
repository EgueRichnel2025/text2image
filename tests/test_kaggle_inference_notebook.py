import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK_DIR = ROOT / "notebooks/kaggle/inference/v0_4_0"
NOTEBOOK_PATH = NOTEBOOK_DIR / "Text2Image_Visual_Planner_Inference_Kaggle_V0_4.ipynb"
METADATA_PATH = NOTEBOOK_DIR / "kernel-metadata.json"


class KaggleInferenceNotebookTests(unittest.TestCase):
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

    def test_notebook_cells_have_unique_stable_ids(self):
        cell_ids = [cell.get("id") for cell in self.notebook["cells"]]
        self.assertTrue(all(isinstance(cell_id, str) and cell_id for cell_id in cell_ids))
        self.assertEqual(len(cell_ids), len(set(cell_ids)))

    def test_notebook_code_cells_compile(self):
        for index, source in enumerate(self.code_cells):
            compile(source, f"kaggle-inference-cell-{index}", "exec")

    def test_kernel_is_private_and_requests_tesla_t4(self):
        self.assertEqual(self.metadata["is_private"], "true")
        self.assertEqual(self.metadata["enable_gpu"], "true")
        self.assertEqual(self.metadata["machine_shape"], "NvidiaTeslaT4")
        self.assertEqual(self.metadata["enable_internet"], "true")
        self.assertEqual(
            self.metadata["id"],
            "habiregue/text2image-visual-planner-gpu-inference-v0-4",
        )
        self.assertEqual(
            self.metadata["title"],
            "Text2Image Visual Planner GPU Inference v0-4",
        )

    def test_uses_development_records_without_holdout_reference(self):
        for opportunity_id in ("TI-OPP-001", "TI-OPP-004", "TI-OPP-009"):
            self.assertIn(opportunity_id, self.all_source)
        for forbidden in ("independent_holdout_reference", "reviewer_reference"):
            self.assertNotIn(forbidden, self.all_source)
        self.assertIn("load_visual_planner", self.all_source)
        self.assertIn("plan_opportunity", self.all_source)

    def test_notebook_uses_training_matched_prompt_and_records_its_fingerprint(self):
        self.assertIn("original_v0.2", self.all_source)
        self.assertIn("planner_system_prompt_sha256", self.all_source)
        self.assertIn("text2image_gpu_training_matched_v0_2", self.all_source)

    def test_final_cell_builds_and_verifies_recovery_archive(self):
        final_cell = "".join(self.notebook["cells"][-1]["source"])
        self.assertIn("recovery_manifest.json", final_cell)
        self.assertIn("ZipFile", final_cell)
        self.assertIn("testzip()", final_cell)
        self.assertIn("INTEGRITY: OK", final_cell)

    def test_notebook_does_not_train_or_mutate_adapter(self):
        self.assertIn('"training_performed": False', self.all_source)
        inference_source = (ROOT / "src/text2image/planner/inference.py").read_text(encoding="utf-8")
        self.assertIn("is_trainable=False", inference_source)
        self.assertNotIn("trainer.train(", self.all_source)


if __name__ == "__main__":
    unittest.main()
