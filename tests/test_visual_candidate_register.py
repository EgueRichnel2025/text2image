import json
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
REGISTER = ROOT / "data/manifests/visual_dataset_candidates_batch_001_v0.1.json"
POSTER_SCHEMA = ROOT / "data/manifests/poster_layout_reference_v0.1.schema.json"
POSTER_MANIFEST = ROOT / "data/poster_layout/manifests/candidates_batch_001.jsonl"


def test_batch_001_is_candidate_discovery_only():
    data = json.loads(REGISTER.read_text(encoding="utf-8"))

    assert data["status"] == "candidate_discovery_only"
    assert data["summary"]["dataset_a_approved"] == 0
    assert data["summary"]["dataset_b_candidates_pending_review"] == 7
    assert data["summary"]["binary_images_downloaded"] == 5
    assert data["summary"]["binary_images_committed_to_git"] == 0

    assert len(data["dataset_b_candidates"]) == 7
    for candidate in data["dataset_b_candidates"]:
        assert candidate["rights_review_status"] != "approved"
        assert candidate["ai_training_permission"] == "unknown"
        assert candidate["cloud_processing_permission"] == "unknown"

    for candidate in data["dataset_a_screened"]:
        assert candidate["review_status"] != "approved"

    assert data["collection_status"]["candidate_image_files_downloaded"] == 5
    assert data["collection_status"]["dataset_b_approved"] == 0


def test_downloaded_poster_records_validate_but_remain_pending():
    schema = json.loads(POSTER_SCHEMA.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    records = [
        json.loads(line)
        for line in POSTER_MANIFEST.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]

    assert len(records) == 5
    for record in records:
        validator.validate(record)
        assert record["status"] == "pending_rights_review"
        assert record["intended_use"] == "reference_only"
        assert record["rights"]["ai_training_permission"] == "unknown"
        assert record["rights"]["cloud_processing_allowed"] is None
        assert record["split"] == "unassigned"
