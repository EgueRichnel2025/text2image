import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK_PATH = ROOT / "notebooks/kaggle/generation/v0_1_0/Text2Image_EventLink_ZImage_Signature_V0_1.ipynb"
EXPECTED_COMMIT = "d570e179524af05fb6724986f93c3e164e3e0429"


class KaggleEventLinkSignatureNotebookTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.notebook = json.loads(NOTEBOOK_PATH.read_text(encoding="utf-8"))
        cls.cells = cls.notebook["cells"]
        cls.code_cells = [
            "".join(cell.get("source", []))
            for cell in cls.cells
            if cell.get("cell_type") == "code"
        ]
        cls.all_source = "\n".join(
            "".join(cell.get("source", [])) for cell in cls.cells
        )

    def test_all_code_cells_compile(self):
        for index, source in enumerate(self.code_cells):
            compile(source, f"eventlink-signature-cell-{index}", "exec")

    def test_repository_setup_reuses_existing_git_checkout(self):
        setup = self.code_cells[0]
        self.assertIn("REPO_DIR.exists()", setup)
        self.assertIn("(REPO_DIR / '.git').exists()", setup)
        self.assertIn("git', '-C', str(REPO_DIR), 'fetch'", setup)
        self.assertNotIn("raise FileExistsError(REPO_DIR)", setup)

    def test_repository_commit_is_pinned_to_workflow_reference(self):
        self.assertIn(EXPECTED_COMMIT, self.all_source)
        self.assertIn("git', '-C', str(REPO_DIR), 'checkout', '--detach', 'FETCH_HEAD'", self.all_source)

    def test_notebook_preserves_raw_and_branded_outputs(self):
        self.assertIn("raw_image_sha256", self.all_source)
        self.assertIn("branded_image_sha256", self.all_source)
        self.assertIn("application_icon_signature", self.all_source)
        self.assertIn("research_baseline_not_approved", self.all_source)
        self.assertIn("publication_ready", self.all_source)

    def test_final_cell_verifies_archive_and_exposes_direct_download_link(self):
        final_cell = "".join(self.cells[-1].get("source", []))
        self.assertIn("FileLink", final_cell)
        self.assertIn("archive_path.is_file()", final_cell)
        self.assertIn("archive_path.stat().st_size", final_cell)
        self.assertIn("z.testzip()", final_cell)
        self.assertIn("ARCHIVE SHA256", final_cell)


if __name__ == "__main__":
    unittest.main()
