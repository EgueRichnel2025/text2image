import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTER = ROOT / "data/manifests/visual_dataset_candidates_batch_001_v0.1.json"


def test_batch_001_is_candidate_discovery_only():
    data = json.loads(REGISTER.read_text(encoding="utf-8"))

    assert data["status"] == "candidate_discovery_only"
    assert data["summary"]["dataset_a_approved"] == 0
    assert data["summary"]["dataset_b_candidates_pending_review"] == 7
    assert data["summary"]["binary_images_downloaded"] == 0
    assert data["summary"]["binary_images_committed_to_git"] == 0

    assert len(data["dataset_b_candidates"]) == 7
    for candidate in data["dataset_b_candidates"]:
        assert candidate["rights_review_status"] != "approved"
        assert candidate["ai_training_permission"] == "unknown"
        assert candidate["cloud_processing_permission"] == "unknown"

    for candidate in data["dataset_a_screened"]:
        assert candidate["review_status"] != "approved"

    assert data["collection_status"]["candidate_image_files_downloaded"] == 0
    assert data["collection_status"]["dataset_b_approved"] == 0
