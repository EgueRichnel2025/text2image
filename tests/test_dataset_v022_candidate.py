import json
import unittest
import zipfile
from pathlib import Path

from text2image.planner.semantic_validation import validate_visual_plan_semantics

ROOT = Path(__file__).resolve().parents[1]
DATASET = ROOT / "data/training/visual_planning_pairs_pilot_v0.2.2_candidate.json"
SOURCES = ROOT / "data/benchmark/opportunities_pilot_v0.1.json"
ARCHIVE = ROOT / "data/training/text2image_visual_planner_pilot_v0.2.2_candidate.zip"
ORIGINAL = ROOT / "data/training/visual_planning_pairs_pilot_v0.2.1_candidate.json"


class DatasetV022CandidateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dataset = json.loads(DATASET.read_text(encoding="utf-8"))
        cls.sources = {
            item["opportunity_id"]: item
            for item in json.loads(SOURCES.read_text(encoding="utf-8"))
        }

    def test_candidate_preserves_all_40_ids_and_variants(self):
        original = json.loads(ORIGINAL.read_text(encoding="utf-8"))
        self.assertEqual(len(self.dataset["examples"]), 40)
        self.assertEqual(
            [item["example_id"] for item in self.dataset["examples"]],
            [item["example_id"] for item in original["examples"]],
        )
        self.assertEqual(self.dataset["version"], "0.2.2-candidate")

    def test_all_training_targets_pass_current_semantic_rules(self):
        for item in self.dataset["examples"]:
            with self.subTest(example_id=item["example_id"]):
                source = self.sources[item["opportunity_id"]]
                self.assertEqual(
                    validate_visual_plan_semantics(item["target"], source=source),
                    [],
                )

    def test_ti_opp_002_gender_is_neutral(self):
        item = next(x for x in self.dataset["examples"] if x["example_id"] == "TI-OPP-002-V1")
        self.assertIn("Personne étudiante", item["target"]["visual_brief"]["main_subject"])
        self.assertNotIn("woman undergraduate", item["target"]["generation_prompt"])

    def test_archive_is_valid_and_contains_candidate_and_audit(self):
        with zipfile.ZipFile(ARCHIVE) as archive:
            self.assertIsNone(archive.testzip())
            names = set(archive.namelist())
        self.assertIn("visual_planning_pairs_pilot_v0.2.2_candidate.json", names)
        self.assertIn("AUDIT_DATASET_V0.2.2_CANDIDATE.md", names)


if __name__ == "__main__":
    unittest.main()
