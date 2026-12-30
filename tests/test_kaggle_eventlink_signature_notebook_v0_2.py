import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK = ROOT / "notebooks/kaggle/generation/v0_2_0/Text2Image_EventLink_ZImage_Signature_V0_2.ipynb"


class KaggleEventLinkSignatureV02Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.notebook = json.loads(NOTEBOOK.read_text(encoding="utf-8"))
        cls.cells = cls.notebook["cells"]
        cls.code = ["".join(c.get("source", [])) for c in cls.cells if c.get("cell_type") == "code"]
        cls.source = "\n".join("".join(c.get("source", [])) for c in cls.cells)

    def test_code_cells_compile(self):
        for i, source in enumerate(self.code):
            compile(source, f"kaggle-eventlink-v0-2-cell-{i}", "exec")

    def test_kernel_metadata_points_to_the_v0_2_notebook(self):
        metadata_path = ROOT / "notebooks/kaggle/generation/v0_2_0/kernel-metadata.json"
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
        self.assertEqual(metadata["code_file"], NOTEBOOK.name)
        self.assertTrue((NOTEBOOK.parent / metadata["code_file"]).is_file())

    def test_isolated_output_and_seed(self):
        self.assertIn("text2image_eventlink_zimage_signature_v0_2", self.source)
        self.assertIn("20261233", self.source)
        self.assertIn("exist_ok=False", self.source)

    def test_prompt_explicitly_excludes_extra_characters_and_pseudotext(self):
        self.assertIn("exactly five human", self.source)
        self.assertIn("robot", self.source.lower())
        self.assertIn("pseudo-code", self.source)
        self.assertIn("abstract non-semantic shapes only", self.source)

    def test_prompt_revision_is_recorded_and_not_misrepresented(self):
        self.assertIn("v0.3.1-human-visual-revision", self.source)
        self.assertIn("research_baseline_not_approved", self.source)
        self.assertIn("publication_ready", self.source)

    def test_direct_zip_download_link_is_present(self):
        self.assertIn("FileLink", self.source)
        self.assertIn("FileLink(archive_path.name", self.source)
        self.assertIn("archive_path", self.source)
        self.assertIn("z.testzip()", self.source)


if __name__ == "__main__":
    unittest.main()
