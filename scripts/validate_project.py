#!/usr/bin/env python3
"""Lightweight integrity checks for the local Text2Image repository."""
from __future__ import annotations

import hashlib
import json
import struct
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def check_safetensors(path: Path) -> int:
    data = path.read_bytes()
    if len(data) < 8:
        raise ValueError(f"Safetensors file too short: {path}")
    header_size = struct.unpack("<Q", data[:8])[0]
    if header_size <= 0 or 8 + header_size > len(data):
        raise ValueError(f"Invalid safetensors header size: {path}")
    header = json.loads(data[8 : 8 + header_size].decode("utf-8"))
    tensors = {key: value for key, value in header.items() if key != "__metadata__"}
    payload_size = len(data) - 8 - header_size
    for key, meta in tensors.items():
        start, end = meta["data_offsets"]
        if not (0 <= start <= end <= payload_size):
            raise ValueError(f"Invalid tensor byte range: {key}")
    return len(tensors)


def main() -> int:
    candidate = ROOT / "data/training/visual_planning_pairs_pilot_v0.2.1_candidate.json"
    report_path = ROOT / "models/visual_planner/v0.2.1/training_report.json"
    weights = ROOT / "models/visual_planner/v0.2.1/adapter/adapter_model.safetensors"
    holdout_inputs = ROOT / "data/benchmark/holdout/v0.1/inputs/independent_holdout_inputs_v0.1.json"
    holdout_reference = ROOT / "data/benchmark/holdout/v0.1/reviewer_reference/independent_holdout_reference_v0.1.json"

    dataset = read_json(candidate)
    assert dataset.get("version") == "0.2.1-candidate", "Unexpected dataset version"
    examples = dataset.get("examples")
    assert isinstance(examples, list) and len(examples) == 40, "Expected 40 candidate examples"
    source_ids = {x.get("opportunity_id") for x in examples}
    assert len(source_ids) == 20, "Expected 20 unique source opportunities"
    counts = {}
    for item in examples:
        counts[item["opportunity_id"]] = counts.get(item["opportunity_id"], 0) + 1
    assert set(counts.values()) == {2}, "Expected exactly two variants per source"

    report = read_json(report_path)
    assert report["model_id"] == "Qwen/Qwen3-1.7B"
    assert report["training"]["epochs_completed"] == 8
    assert abs(report["training"]["best_validation_loss"] - 1.345904678106308) < 1e-9

    tensor_count = check_safetensors(weights)
    assert tensor_count == 392, f"Expected 392 adapter tensors, got {tensor_count}"

    inputs = read_json(holdout_inputs)
    reference = read_json(holdout_reference)
    assert inputs.get("dataset") == "independent_holdout_v0.1"
    assert inputs.get("status") == "LOCKED_TEST_ONLY"
    assert len(inputs.get("cases", [])) == 5
    assert len(reference.get("cases", [])) == 5
    assert "reviewer_reference" not in inputs

    candidate_zip = ROOT / "data/training/text2image_visual_planner_pilot_v0.2.1_candidate.zip"
    expected_zip_hash = "e85b88423be279d057e8ebb56346566900966cced500423b71cd59128b9b1bf9"
    actual_zip_hash = hashlib.sha256(candidate_zip.read_bytes()).hexdigest()
    assert actual_zip_hash == expected_zip_hash, "Candidate archive SHA256 mismatch"

    print("Dataset v0.2.1: 20 sources / 40 examples / 2 variants each — OK")
    print(f"Adapter SafeTensors: {tensor_count} tensor entries — OK")
    print("Training report: 8 epochs / best validation loss 1.3459046781 — OK")
    print("Independent holdout: 5 inputs + 5 isolated reviewer references — OK")
    print("Candidate ZIP SHA256: OK")

    # A separate semantic-cleanup candidate is preserved alongside the trained v0.2.1 dataset.
    candidate_v022 = ROOT / "data/training/visual_planning_pairs_pilot_v0.2.2_candidate.json"
    candidate_v022_zip = ROOT / "data/training/text2image_visual_planner_pilot_v0.2.2_candidate.zip"
    report_v022 = ROOT / "benchmark/reports/AUDIT_DATASET_V0.2.2_CANDIDATE_2026-12-28.md"
    cleaned = read_json(candidate_v022)
    assert cleaned.get("version") == "0.2.2-candidate"
    cleaned_examples = cleaned.get("examples")
    assert isinstance(cleaned_examples, list) and len(cleaned_examples) == 40
    assert [item["example_id"] for item in cleaned_examples] == [item["example_id"] for item in examples]
    with zipfile.ZipFile(candidate_v022_zip) as archive:
        assert archive.testzip() is None
        assert "visual_planning_pairs_pilot_v0.2.2_candidate.json" in archive.namelist()
        assert "AUDIT_DATASET_V0.2.2_CANDIDATE.md" in archive.namelist()
    assert report_v022.is_file() and report_v022.stat().st_size > 0
    from text2image.planner.semantic_validation import validate_visual_plan_semantics
    source_records = read_json(ROOT / "data/benchmark/opportunities_pilot_v0.1.json")
    source_by_id = {item["opportunity_id"]: item for item in source_records}
    for item in cleaned_examples:
        semantic_issues = validate_visual_plan_semantics(
            item["target"], source=source_by_id[item["opportunity_id"]]
        )
        assert not semantic_issues, f"Semantic issues in {item['example_id']}: {semantic_issues}"
    print("Dataset v0.2.2 candidate: 40 examples / zero current semantic-rule issues — OK")
    print("Dataset v0.2.2 candidate ZIP and audit report — OK")
    print("PROJECT VALIDATION: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
