from __future__ import annotations

import importlib.util
import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
GENERATOR = ROOT / "scripts/notebooks/create_kaggle_opportunity_poster_notebook_v0_3.py"
SPEC = importlib.util.spec_from_file_location("poster_notebook_generator", GENERATOR)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class KaggleOpportunityPosterNotebookTests(unittest.TestCase):
    def test_generated_notebook_has_valid_python_cells(self):
        notebook = MODULE.notebook()
        self.assertEqual(notebook["nbformat"], 4)
        self.assertEqual(len(notebook["cells"]), 13)
        cell_ids = [cell.get("id") for cell in notebook["cells"]]
        self.assertEqual(len(cell_ids), len(set(cell_ids)))
        self.assertTrue(all(cell_ids))
        code_cells = [
            cell for cell in notebook["cells"] if cell["cell_type"] == "code"
        ]
        self.assertEqual(len(code_cells), 7)
        for index, cell in enumerate(code_cells):
            compile("".join(cell["source"]), f"poster-notebook-cell-{index}", "exec")

    def test_notebook_is_pinned_to_merged_poster_compositor_commit(self):
        code = "\n".join(
            "".join(cell.get("source", []))
            for cell in MODULE.notebook()["cells"]
        )
        self.assertIn(MODULE.EXPECTED_COMMIT, code)
        self.assertEqual(
            MODULE.EXPECTED_COMMIT,
            "078ce117cdead6ff9f55d49fef279b8bc0b3fc4f",
        )

    def test_notebook_uses_t4_safe_offload_and_allocator_configuration(self):
        notebook = MODULE.notebook()
        code_cells = [
            "".join(cell["source"])
            for cell in notebook["cells"]
            if cell["cell_type"] == "code"
        ]
        code = "\n".join(code_cells)
        self.assertIn('os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")', code)
        self.assertIn('"--revision", MODEL_REVISION', code)
        self.assertIn('"cpu_offload_mode": artwork_metadata["cpu_offload_mode"]', code)
        self.assertIn('"dtype": artwork_metadata["dtype"]', code)
        self.assertIn('"image_quality_gate": artwork_metadata["image_quality_gate"]', code)
        self.assertIn("ImageStat.Stat(artwork_rgb).stddev", code)
        self.assertIn('poster_sidecar["typography"]["font_file"]', code)
        self.assertIn('poster_sidecar["detail_values_truncated_with_ellipsis"]', code)
        self.assertIn('"image_quality_gate"', code)
        self.assertIn('"image_quality_gate": artwork_metadata["image_quality_gate"]', code)
        self.assertNotIn("torch.float16", code)
        self.assertNotIn("sélectionne FP16", code)
        self.assertIn('f"{OPPORTUNITY_ID}_layout_preview.png"', code)
        self.assertIn('f"{OPPORTUNITY_ID}_artwork.png"', code)
        self.assertIn('f"{OPPORTUNITY_ID}_eventlink_poster.png"', code)
        self.assertNotIn("{{OPPORTUNITY_ID}}", code)
        self.assertNotIn("{{key:", code)
        self.assertIn('run_record = {', code)
        self.assertIn('source_record_sha256 = preview_metadata.get("source_record_sha256")', code)
        self.assertLess(code.index('PYTORCH_CUDA_ALLOC_CONF'), code.index('import torch'))
        self.assertIn('scripts/environment/ensure_poster_fonts.py', code)
        self.assertLess(code.index('ensure_poster_fonts.py'), code.index('MODEL_REVISION = model_info'))

    def test_kernel_metadata_is_private_t4_gpu_with_internet(self):
        metadata = json.loads(
            (ROOT / "notebooks/kaggle/generation/v0_3_0/kernel-metadata.json").read_text()
        )
        self.assertEqual(
            metadata["id"],
            "habiregue/text2image-eventlink-opportunity-poster-v0-3",
        )
        self.assertEqual(metadata["is_private"], "true")
        self.assertEqual(metadata["enable_gpu"], "true")
        self.assertEqual(metadata["enable_internet"], "true")
        self.assertEqual(metadata["machine_shape"], "NvidiaTeslaT4")

    def test_large_model_cache_uses_kaggle_scratch_not_persistent_working_disk(self):
        code = "\n".join(
            "".join(cell.get("source", []))
            for cell in MODULE.notebook()["cells"]
        )
        self.assertIn('SCRATCH_ROOT = Path("/kaggle/tmp/text2image_v0_3")', code)
        self.assertIn('os.environ["HF_HUB_CACHE"] = str(HF_HUB_CACHE)', code)
        self.assertIn('os.environ["HF_XET_CACHE"] = str(HF_XET_CACHE)', code)
        self.assertIn('shutil.disk_usage(SCRATCH_ROOT).free', code)
        self.assertIn('if scratch_free_gib < 36.0:', code)
        self.assertIn('if working_free_gib < 2.0:', code)
        self.assertNotIn('if free_disk_gib < 36.0:', code)

    def test_notebook_only_runs_preview_pipeline(self):
        code = "\n".join(
            "".join(cell.get("source", []))
            for cell in MODULE.notebook()["cells"]
        )
        self.assertIn('OPPORTUNITY_ID = "TI-OPP-009"', code)
        self.assertIn('"--seed", "20261239"', code)
        self.assertIn('"--revision", MODEL_REVISION', code)
        self.assertIn('"publication_allowed": False', code)
        self.assertNotIn("trainer.train(", code)
        self.assertNotIn("SFTTrainer(", code)
        self.assertNotIn("PeftModel.from_pretrained", code)

    def test_documented_run_uses_exact_kernel_slug(self):
        document = (
            ROOT / "docs/composition/KAGGLE_OPPORTUNITY_POSTER_V0.3.md"
        ).read_text(encoding="utf-8")
        self.assertIn(
            "habiregue/text2image-eventlink-opportunity-poster-v0-3",
            document,
        )
        self.assertIn("--no-run", document)
        self.assertIn("preview_not_approved", document)

    def test_colab_notebook_blocks_composition_until_explicit_visual_approval(self):
        path = ROOT / "notebooks/colab/generation/Text2Image_EventLink_Opportunity_Poster_Colab_V0_3.ipynb"
        notebook = json.loads(path.read_text(encoding="utf-8"))
        code = "\n".join(
            "".join(cell.get("source", []))
            for cell in notebook["cells"]
            if cell["cell_type"] == "code"
        )
        self.assertIn("FAIL-CLOSED ART-DIRECTION REVIEW", code)
        self.assertIn("ARTWORK_REVIEW_CHECKS", code)
        self.assertIn("source_grounded_concept", code)
        self.assertIn("no_text_or_pseudo_text", code)
        self.assertIn("professional_render_finish", code)
        self.assertIn("artwork_visual_review_record", code)
        self.assertIn("artwork_review_path.write_text", code)
        self.assertIn("rejected_archive_path", code)
        self.assertIn("drive_rejected_archive", code)
        self.assertIn("rejected_artifacts", code)
        self.assertIn('"artwork_sha256": artwork_sha256', code)
        self.assertIn('else "rejected"', code)
        self.assertIn('visual_decision == "APPROVE_ARTWORK"', code)
        self.assertLess(code.index("artwork_review_path.write_text"), code.index("final_poster_path ="))
        self.assertLess(code.index("shutil.copy2(rejected_archive_path"), code.index("final_poster_path ="))
        self.assertIn("Aucun poster final ne sera créé", code)
        self.assertIn('EXPECTED_COMMIT = "c2c070e098bfa2977f53dee906d896e2d7acd52f"', code)

    def test_artwork_prompt_stays_visual_and_avoids_layout_bait(self):
        source = (ROOT / "src/text2image/composition/opportunity_poster.py").read_text(encoding="utf-8")
        start = source.index("def build_poster_artwork_prompt(")
        end = source.index("\n\ndef _font(", start)
        prompt_builder = source[start:end].casefold()
        self.assertIn("one unmistakable event-specific idea", prompt_builder)
        self.assertIn("no text, letters, numbers", prompt_builder)
        self.assertIn("one uninterrupted physical scene", prompt_builder)
        self.assertNotIn("screens", prompt_builder)
        self.assertNotIn("dashboard", prompt_builder)
        self.assertNotIn("panel", prompt_builder)
        self.assertNotIn("collage", prompt_builder)
        self.assertIn('ARTWORK_PROMPT_VERSION = "source_grounded_campaign_v1.1"', source)


if __name__ == "__main__":
    unittest.main()
