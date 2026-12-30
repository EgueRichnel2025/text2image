import json
import tempfile
import unittest
import zipfile
from pathlib import Path

from text2image.pipeline.offline_audit import audit_archive


class OfflineAuditTests(unittest.TestCase):
    def test_audits_saved_response_without_model_or_gpu(self):
        source = {
            "opportunity_id": "TI-OPP-TEST",
            "title": "Programme de démonstration",
            "description": "La candidature se fait en ligne.",
            "target_audience": "Candidats",
        }
        plan = {
            "visual_brief": {
                "main_subject": "Un candidat",
                "scene": "Un candidat travaille devant un ordinateur",
                "actors_and_objects": ["candidat", "ordinateur"],
                "action": "préparer une candidature",
                "environment": "espace neutre",
                "composition": "plan moyen",
                "visual_style": "illustration 3D",
                "mood_and_lighting": "ambiance calme, lumière douce",
                "color_palette": "bleu et blanc",
                "must_include": ["candidat", "ordinateur"],
                "must_avoid": ["logo", "texte lisible"],
                "factual_basis": ["La candidature se fait en ligne."],
                "uncertainties": [],
            },
            "generation_prompt": (
                "Create a wide 16:9 editorial illustration of one candidate working "
                "at a laptop in a neutral room, with blue and white tones, soft "
                "daylight, balanced composition, no readable text or logos."
            ),
            "rendering_constraints": {
                "aspect_ratio": "16:9",
                "text_policy": "No readable text.",
                "logo_policy": "No generated logos.",
                "factual_policy": "Use only source facts.",
            },
        }
        prefix = "text2image_semantic_guardrails_v0_5/pipeline/TI-OPP-TEST/run-1"
        with tempfile.TemporaryDirectory() as tmp:
            archive_path = Path(tmp) / "artifacts.zip"
            with zipfile.ZipFile(archive_path, "w") as archive:
                archive.writestr(prefix + "/manifest.json", json.dumps({"status": "blocked"}))
                archive.writestr(prefix + "/source.json", json.dumps(source))
                archive.writestr(
                    prefix + "/planner_output_raw.txt",
                    "```json\n" + json.dumps(plan, ensure_ascii=False) + "\n```\nextra",
                )
            report_path = Path(tmp) / "report.json"
            report = audit_archive(archive_path, report_path)
            self.assertEqual(report["audit_mode"], "offline_no_model_no_gpu")
            self.assertEqual(report["opportunity_count"], 1)
            result = report["opportunities"][0]
            self.assertEqual(result["best_candidate_structural_status"], "passed")
            self.assertEqual(result["best_candidate_semantic_status"], "passed")
            self.assertTrue(report_path.is_file())


if __name__ == "__main__":
    unittest.main()
