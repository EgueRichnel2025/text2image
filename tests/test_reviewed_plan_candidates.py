import hashlib
import json
import unittest
from pathlib import Path

from text2image.pipeline.source import normalize_opportunity
from text2image.planner.contracts import validate_visual_plan
from text2image.planner.semantic_validation import validate_visual_plan_semantics

ROOT = Path(__file__).resolve().parents[1]
SOURCE_PATH = ROOT / "data/benchmark/opportunities_pilot_v0.1.json"
CANDIDATE_PATH = ROOT / "data/reviews/visual_plan_semantic_repairs_kaggle_v0.5_v0.6.1.json"


class ReviewedPlanCandidateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sources = {
            item["opportunity_id"]: item
            for item in json.loads(SOURCE_PATH.read_text(encoding="utf-8"))
        }
        cls.review_set = json.loads(CANDIDATE_PATH.read_text(encoding="utf-8"))

    def test_candidates_remain_pending_human_factual_review(self):
        self.assertEqual(self.review_set["status"], "pending_human_factual_review")
        self.assertFalse(self.review_set["gpu_used"])
        self.assertFalse(self.review_set["model_inference_used"])
        for item in self.review_set["candidates"]:
            self.assertEqual(item["status"], "candidate_for_human_factual_review")

    def test_candidates_are_bound_to_exact_source_record_hashes(self):
        for item in self.review_set["candidates"]:
            source = normalize_opportunity(self.sources[item["opportunity_id"]])
            canonical = json.dumps(source, ensure_ascii=False, indent=2) + "\n"
            digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
            self.assertEqual(item["source_sha256"], digest, item["opportunity_id"])

    def test_all_curated_candidates_pass_structure_and_semantic_gates(self):
        for item in self.review_set["candidates"]:
            with self.subTest(opportunity_id=item["opportunity_id"]):
                plan = item["visual_plan"]
                source = self.sources[item["opportunity_id"]]
                self.assertEqual(validate_visual_plan(plan), [])
                self.assertEqual(validate_visual_plan_semantics(plan, source=source), [])

    def test_candidates_are_not_mislabeled_as_image_generation_ready(self):
        for item in self.review_set["candidates"]:
            self.assertNotIn("image_generation_ready", item)
            self.assertNotIn("factual_review_approved", item)
            self.assertIn("corrections", item)


if __name__ == "__main__":
    unittest.main()
