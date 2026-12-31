import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK_DIR = ROOT / "notebooks/kaggle/inference/v0_10_0"
NOTEBOOK_PATH = NOTEBOOK_DIR / "Text2Image_Visual_Planner_Inference_Kaggle_V0_10.ipynb"
METADATA_PATH = NOTEBOOK_DIR / "kernel-metadata.json"


class KaggleSemanticRecoveryV010NotebookTests(unittest.TestCase):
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
            compile(source, f"kaggle-semantic-recovery-v0.10-cell-{index}", "exec")

    def test_kernel_metadata_is_private_gpu_and_unique(self):
        self.assertEqual(self.metadata["id"], "habiregue/text2image-visual-planner-semantic-recovery-v0-10")
        self.assertEqual(self.metadata["title"], "Text2Image Visual Planner Semantic Recovery V0-10")
        self.assertEqual(self.metadata["is_private"], "true")
        self.assertEqual(self.metadata["enable_gpu"], "true")
        self.assertEqual(self.metadata["enable_internet"], "true")
        self.assertEqual(self.metadata["machine_shape"], "NvidiaTeslaT4")

    def test_uses_v07_prompt_two_passes_and_compatible_dependencies(self):
        self.assertIn("grounded_coherence_v0.7", self.all_source)
        self.assertIn("max_semantic_repair_attempts=2", self.all_source)
        self.assertIn('"max_semantic_repair_attempts": 2', self.all_source)
        self.assertIn("huggingface-hub>=2.4.0,<3.0", self.all_source)
        self.assertIn("pillow>=10.0.1,<13.0", self.all_source)
        self.assertIn("text2image_semantic_recovery_v0_10_artifacts.zip", self.all_source)
        self.assertIn("TI-OPP-001", self.all_source)
        self.assertIn("TI-OPP-004", self.all_source)
        self.assertIn("TI-OPP-009", self.all_source)

    def test_inference_only_and_same_adapter(self):
        self.assertIn('"adapter_version": "0.2.1"', self.all_source)
        self.assertIn('"training_performed": False', self.all_source)
        self.assertIn('"holdout_loaded": False', self.all_source)
        self.assertNotIn("trainer.train(", self.all_source)


if __name__ == "__main__":
    unittest.main()
