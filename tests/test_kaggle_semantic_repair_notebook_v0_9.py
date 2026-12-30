import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK_DIR = ROOT / "notebooks/kaggle/inference/v0_9_0"
NOTEBOOK_PATH = NOTEBOOK_DIR / "Text2Image_Visual_Planner_Inference_Kaggle_V0_9.ipynb"
METADATA_PATH = NOTEBOOK_DIR / "kernel-metadata.json"


class KaggleSemanticGuardrailsV09NotebookTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.notebook = json.loads(NOTEBOOK_PATH.read_text(encoding="utf-8"))
        cls.metadata = json.loads(METADATA_PATH.read_text(encoding="utf-8"))
        cls.cells = cls.notebook["cells"]
        cls.code_cells = ["".join(cell["source"]) for cell in cls.cells if cell["cell_type"] == "code"]
        cls.all_source = "\n".join("".join(cell.get("source", [])) for cell in cls.cells)

    def test_code_cells_compile_and_ids_are_unique(self):
        ids = [cell.get("id") for cell in self.cells]
        self.assertEqual(len(ids), len(set(ids)))
        for index, source in enumerate(self.code_cells):
            compile(source, f"kaggle-semantic-repair-v0.9-cell-{index}", "exec")

    def test_kernel_metadata_is_private_gpu_and_unique(self):
        self.assertEqual(self.metadata["id"], "habiregue/text2image-visual-planner-semantic-repair-v0-9")
        self.assertEqual(self.metadata["title"], "Text2Image Visual Planner Semantic Repair V0-9")
        self.assertEqual(self.metadata["is_private"], "true")
        self.assertEqual(self.metadata["enable_gpu"], "true")
        self.assertEqual(self.metadata["enable_internet"], "true")
        self.assertEqual(self.metadata["machine_shape"], "NvidiaTeslaT4")

    def test_uses_active_prompt_and_bounded_recovery(self):
        self.assertIn("grounded_coherence_v0.6", self.all_source)
        self.assertIn("huggingface-hub>=2.4.0,<3.0", self.all_source)
        self.assertIn("pillow>=10.0.1,<13.0", self.all_source)
        self.assertNotIn("huggingface-hub>=0.34.0,<2.0", self.all_source)
        self.assertIn("text2image_semantic_repair_v0_9_artifacts.zip", self.all_source)
        self.assertIn("max_repair_attempts=2", self.all_source)
        self.assertIn("max_semantic_repair_attempts=1", self.all_source)
        self.assertIn("text2image_semantic_repair_v0_9_artifacts.zip", self.all_source)

    def test_inference_only_same_adapter_and_development_cases(self):
        self.assertIn('"adapter_version": "0.2.1"', self.all_source)
        self.assertIn('"training_performed": False', self.all_source)
        self.assertIn('"holdout_loaded": False', self.all_source)
        self.assertIn('"max_semantic_repair_attempts": 1', self.all_source)
        self.assertNotIn("trainer.train(", self.all_source)
        for opportunity_id in ("TI-OPP-001", "TI-OPP-004", "TI-OPP-009"):
            self.assertIn(opportunity_id, self.all_source)


if __name__ == "__main__":
    unittest.main()
