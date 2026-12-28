import json
import unittest
from pathlib import Path

from text2image.planner.contracts import validate_visual_plan

ROOT = Path(__file__).resolve().parents[1]


class RepositoryDataTests(unittest.TestCase):
    def test_candidate_dataset_is_complete(self):
        path = ROOT / "data/training/visual_planning_pairs_pilot_v0.2.1_candidate.json"
        dataset = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(dataset["version"], "0.2.1-candidate")
        self.assertEqual(len(dataset["examples"]), 40)
        self.assertEqual(len({x["opportunity_id"] for x in dataset["examples"]}), 20)

    def test_candidate_contains_two_variants_per_source(self):
        path = ROOT / "data/training/visual_planning_pairs_pilot_v0.2.1_candidate.json"
        dataset = json.loads(path.read_text(encoding="utf-8"))
        counts = {}
        for example in dataset["examples"]:
            counts[example["opportunity_id"]] = counts.get(example["opportunity_id"], 0) + 1
        self.assertEqual(set(counts.values()), {2})

    def test_candidate_target_matches_visual_plan_contract(self):
        path = ROOT / "data/training/visual_planning_pairs_pilot_v0.2.1_candidate.json"
        dataset = json.loads(path.read_text(encoding="utf-8"))
        for example in dataset["examples"]:
            with self.subTest(example=example["example_id"]):
                self.assertEqual(validate_visual_plan(example["target"]), [])

    def test_holdout_inputs_and_reference_are_separate_files(self):
        inputs = ROOT / "data/benchmark/holdout/v0.1/inputs/independent_holdout_inputs_v0.1.json"
        reference = ROOT / "data/benchmark/holdout/v0.1/reviewer_reference/independent_holdout_reference_v0.1.json"
        input_data = json.loads(inputs.read_text(encoding="utf-8"))
        reference_data = json.loads(reference.read_text(encoding="utf-8"))
        self.assertTrue(inputs.is_file())
        self.assertTrue(reference.is_file())
        self.assertNotEqual(inputs.parent, reference.parent)
        self.assertEqual(len(input_data["cases"]), 5)
        self.assertEqual(len(reference_data["cases"]), 5)

    def test_training_report_matches_local_adapter_version(self):
        report = json.loads(
            (ROOT / "models/visual_planner/v0.2.1/training_report.json").read_text()
        )
        self.assertEqual(report["dataset"]["dataset_version"], "0.2.1-candidate")
        self.assertEqual(report["training"]["epochs_completed"], 8)
        self.assertAlmostEqual(report["training"]["best_validation_loss"], 1.345904678106308)


if __name__ == "__main__":
    unittest.main()
