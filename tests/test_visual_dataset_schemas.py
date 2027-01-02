import copy
import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
FORMAT_CHECKER = FormatChecker()


class VisualDatasetSchemaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema_a = json.loads(
            (ROOT / "data/manifests/image_generator_dataset_v0.1.schema.json").read_text()
        )
        cls.template_a = json.loads(
            (ROOT / "data/manifests/image_generator_dataset_v0.1.template.json").read_text()
        )
        cls.schema_b = json.loads(
            (ROOT / "data/manifests/poster_layout_reference_v0.1.schema.json").read_text()
        )
        cls.template_b = json.loads(
            (ROOT / "data/manifests/poster_layout_reference_v0.1.template.json").read_text()
        )
        Draft202012Validator.check_schema(cls.schema_a)
        Draft202012Validator.check_schema(cls.schema_b)
        cls.validator_a = Draft202012Validator(cls.schema_a, format_checker=FORMAT_CHECKER)
        cls.validator_b = Draft202012Validator(cls.schema_b, format_checker=FORMAT_CHECKER)

    def test_pending_starter_records_match_both_schemas(self):
        self.validator_a.validate(self.template_a)
        self.validator_b.validate(self.template_b)

    def test_dataset_a_approved_visual_requires_rights_and_human_caption(self):
        record = copy.deepcopy(self.template_a)
        record.update({"sha256": "a" * 64, "split": "train", "status": "approved"})
        record["rights"].update({
            "ai_training_permission": "explicit_written_permission",
            "commercial_use_allowed": True,
            "cloud_processing_allowed": True,
            "commercial_use_of_adapted_model_allowed": True,
        })
        record["visual"].update({
            "contains_readable_text": False,
            "contains_logo_or_watermark": False,
            "identifiable_person": False,
        })
        record["caption"]["human_verified"] = True
        for key in ("hero_clarity", "event_relevance", "scene_coherence", "campaign_finish", "negative_space"):
            record["quality"][key] = 2
        self.validator_a.validate(record)

        record["rights"]["ai_training_permission"] = "unknown"
        self.assertTrue(list(self.validator_a.iter_errors(record)))

    def test_dataset_a_recognizable_person_needs_documented_release(self):
        record = self._approved_a_record()
        record["visual"]["identifiable_person"] = True
        record["visual"]["person_release_status"] = "unknown"
        self.assertTrue(list(self.validator_a.iter_errors(record)))
        record["visual"]["person_release_status"] = "documented"
        self.validator_a.validate(record)

    def _approved_a_record(self):
        record = copy.deepcopy(self.template_a)
        record.update({"sha256": "b" * 64, "split": "train", "status": "approved"})
        record["rights"].update({"ai_training_permission":"cc0_verified", "commercial_use_allowed":True,
                                 "cloud_processing_allowed":True, "commercial_use_of_adapted_model_allowed":True})
        record["visual"].update({"contains_readable_text":False, "contains_logo_or_watermark":False,
                                 "identifiable_person":False})
        record["caption"]["human_verified"] = True
        for key in ("hero_clarity", "event_relevance", "scene_coherence", "campaign_finish", "negative_space"):
            record["quality"][key] = 2
        return record

    def test_dataset_b_reference_approval_does_not_imply_ai_training(self):
        record = copy.deepcopy(self.template_b)
        record.update({"sha256":"c" * 64, "intended_use":"reference_only", "status":"approved_reference"})
        record["rights"]["internal_reference_use_allowed"] = True
        record["rights"]["layout_analysis_allowed"] = False
        record["annotation"]["human_verified"] = True
        self.validator_b.validate(record)

    def test_dataset_b_layout_training_requires_explicit_ai_and_commercial_rights(self):
        record = copy.deepcopy(self.template_b)
        record.update({"sha256":"d" * 64, "intended_use":"layout_model_training", "split":"train",
                       "status":"approved_layout_training"})
        record["rights"].update({"internal_reference_use_allowed":True, "layout_analysis_allowed":True,
                                 "ai_training_permission":"unknown", "commercial_use_allowed":True,
                                 "cloud_processing_allowed":True,
                                 "commercial_use_of_derived_layout_model_allowed":True})
        record["annotation"]["human_verified"] = True
        self.assertTrue(list(self.validator_b.iter_errors(record)))
        record["rights"]["ai_training_permission"] = "explicit_written_permission"
        self.validator_b.validate(record)

    def test_dataset_b_evaluation_requires_explicit_evaluation_permission(self):
        record = copy.deepcopy(self.template_b)
        record.update({"sha256":"e" * 64, "intended_use":"evaluation_only", "split":"test",
                       "status":"evaluation_only"})
        record["rights"]["evaluation_use_allowed"] = False
        record["annotation"]["human_verified"] = True
        self.assertTrue(list(self.validator_b.iter_errors(record)))
        record["rights"]["evaluation_use_allowed"] = True
        self.validator_b.validate(record)


if __name__ == "__main__":
    unittest.main()
