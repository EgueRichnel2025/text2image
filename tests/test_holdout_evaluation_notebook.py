import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK_PATH = (
    ROOT
    / "notebooks/colab/evaluation/Text2Image_Visual_Planner_Independent_Holdout_Evaluation_V0_1.ipynb"
)
BUILDER_PATH = ROOT / "scripts/notebooks/create_holdout_evaluation_notebook_v0_1.py"


class IndependentHoldoutNotebookTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.notebook = json.loads(NOTEBOOK_PATH.read_text(encoding="utf-8"))
        cls.cells = cls.notebook["cells"]
        cls.code_cells = [
            "".join(cell.get("source", []))
            for cell in cls.cells
            if cell.get("cell_type") == "code"
        ]
        cls.code_source = "\n".join(cls.code_cells)

    def test_notebook_code_cells_compile(self):
        for index, source in enumerate(self.code_cells):
            if source.lstrip().startswith("%"):
                continue
            compile(source, f"holdout-notebook-cell-{index}", "exec")

    def test_reviewer_reference_never_enters_executable_cells(self):
        self.assertNotIn("independent_holdout_reference_v0.1.json", self.code_source)
        self.assertNotIn("reviewer_reference", self.code_source)
        self.assertIn("independent_holdout_inputs_v0.1.json", self.code_source)
        self.assertIn('"reference_file_loaded": False', self.code_source)

    def test_checkpoint_is_bound_to_inputs_adapter_and_prompt(self):
        self.assertIn("predictions_checkpoint.json", self.code_source)
        self.assertIn("run_manifest.json", self.code_source)
        self.assertIn("input_sha256", self.code_source)
        self.assertIn("adapter_file_sha256", self.code_source)
        self.assertIn("system_prompt_sha256", self.code_source)
        self.assertIn("generation_config", self.code_source)
        self.assertIn('"runtime": {"gpu": gpu_name, "compute_dtype": str(COMPUTE_DTYPE)}', self.code_source)
        self.assertIn('run_manifest.get("status") != "in_progress"', self.code_source)

    def test_each_prediction_is_persisted_before_the_next_iteration(self):
        generation_cell = next(
            source for source in self.code_cells if "for index, case in enumerate(pending_cases" in source
        )
        self.assertLess(
            generation_cell.index("raw_results.append(record)"),
            generation_cell.index("atomic_write_json(CHECKPOINT_PATH, checkpoint)"),
        )
        self.assertIn("completed_test_ids", generation_cell)
        self.assertIn("pending_cases", generation_cell)

    def test_model_is_loaded_only_when_predictions_remain(self):
        model_cell = next(source for source in self.code_cells if "if pending_cases:" in source)
        self.assertIn("PeftModel.from_pretrained", model_cell)
        self.assertIn("is_trainable=False", model_cell)
        self.assertIn("aucun modèle GPU à charger", model_cell)

    def test_final_output_requires_all_five_exact_ids_and_refuses_overwrite(self):
        final_cell = next(source for source in self.code_cells if "ordered_results =" in source)
        self.assertIn("len(raw_results) != len(cases)", final_cell)
        self.assertIn("set(results_by_id) != set(expected_run_identity[\"test_ids\"])", final_cell)
        self.assertIn("if FINAL_OUTPUT_PATH.exists()", final_cell)
        self.assertIn('run_manifest["status"] = "completed"', final_cell)

    def test_builder_defaults_to_the_active_colab_notebook(self):
        source = BUILDER_PATH.read_text(encoding="utf-8")
        self.assertIn(
            'DEFAULT_OUT = R / "notebooks/colab/evaluation/Text2Image_Visual_Planner_Independent_Holdout_Evaluation_V0_1.ipynb"',
            source,
        )
        self.assertIn('_parser.add_argument("--force", action="store_true"', source)

    def test_builder_supports_safe_explicit_output_and_overwrite_guard(self):
        with tempfile.TemporaryDirectory() as temporary_dir:
            output_path = Path(temporary_dir) / "holdout.ipynb"
            command = [sys.executable, str(BUILDER_PATH), "--output", str(output_path)]
            first = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, check=False)
            self.assertEqual(first.returncode, 0, first.stderr)
            generated = json.loads(output_path.read_text(encoding="utf-8"))
            self.assertEqual(generated["nbformat"], 4)

            second = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, check=False)
            self.assertNotEqual(second.returncode, 0)
            self.assertIn("Refusing to overwrite", second.stderr)

            forced = subprocess.run(
                command + ["--force"], cwd=ROOT, capture_output=True, text=True, check=False
            )
            self.assertEqual(forced.returncode, 0, forced.stderr)


if __name__ == "__main__":
    unittest.main()
