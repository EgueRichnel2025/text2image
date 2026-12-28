"""Explicit factual-review records bound to immutable pipeline artifacts."""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Literal


class FactualReviewError(ValueError):
    """Raised when a factual review cannot be recorded or verified."""


def _sha256_bytes(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def _sha256_json(value: Any) -> str:
    serialized = json.dumps(value, ensure_ascii=False, sort_keys=True)
    return _sha256_bytes(serialized.encode("utf-8"))


def _read_json(path: Path) -> dict[str, Any]:
    if not path.is_file() or path.stat().st_size == 0:
        raise FactualReviewError(f"required_review_artifact_missing:{path.name}")
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise FactualReviewError(f"invalid_review_artifact:{path.name}") from exc
    if not isinstance(value, dict):
        raise FactualReviewError(f"review_artifact_must_be_object:{path.name}")
    return value


def _artifact_fingerprints(artifact_dir: Path) -> dict[str, str]:
    source_path = artifact_dir / "source.json"
    plan_path = artifact_dir / "visual_plan.json"
    generation_prompt_path = artifact_dir / "generation_prompt.txt"
    z_image_prompts_path = artifact_dir / "z_image_prompts.json"

    source = _read_json(source_path)
    plan = _read_json(plan_path)
    _read_json(z_image_prompts_path)
    if not generation_prompt_path.is_file() or generation_prompt_path.stat().st_size == 0:
        raise FactualReviewError("required_review_artifact_missing:generation_prompt.txt")

    return {
        "source_sha256": _sha256_bytes(source_path.read_bytes()),
        "visual_plan_sha256": _sha256_json(plan),
        "generation_prompt_sha256": _sha256_bytes(generation_prompt_path.read_bytes()),
        "z_image_prompts_sha256": _sha256_bytes(z_image_prompts_path.read_bytes()),
        "opportunity_id": str(source.get("opportunity_id", "")),
    }


def record_factual_review(
    artifact_dir: str | Path,
    *,
    decision: Literal["approved", "rejected"],
    reviewer: str,
    notes: str = "",
    evidence_references: list[str] | None = None,
) -> dict[str, Any]:
    """Persist a human decision and bind it to the exact source, plan and prompt."""
    if decision not in {"approved", "rejected"}:
        raise FactualReviewError("decision_must_be_approved_or_rejected")
    if not isinstance(reviewer, str) or not reviewer.strip():
        raise FactualReviewError("reviewer_must_be_nonempty")
    if not isinstance(notes, str) or not notes.strip():
        raise FactualReviewError("notes_must_be_nonempty_string")

    directory = Path(artifact_dir).expanduser().resolve()
    manifest_path = directory / "manifest.json"
    manifest = _read_json(manifest_path)
    review_path = directory / "factual_review.json"
    if review_path.exists():
        raise FactualReviewError("factual_review_already_recorded_refusing_to_overwrite")
    if manifest.get("status") != "ready_for_factual_review":
        raise FactualReviewError(
            f"artifact_not_ready_for_factual_review:{manifest.get('status')}"
        )

    fingerprints = _artifact_fingerprints(directory)
    if fingerprints["source_sha256"] != manifest.get("source_sha256"):
        raise FactualReviewError("source_hash_does_not_match_pipeline_manifest")
    if fingerprints["visual_plan_sha256"] != manifest.get("visual_plan_sha256"):
        raise FactualReviewError("visual_plan_hash_does_not_match_pipeline_manifest")
    if fingerprints["opportunity_id"] != manifest.get("opportunity_id"):
        raise FactualReviewError("opportunity_id_does_not_match_pipeline_manifest")

    evidence = evidence_references or []
    if not isinstance(evidence, list) or not evidence or not all(
        isinstance(item, str) and item.strip() for item in evidence
    ):
        raise FactualReviewError("at_least_one_evidence_reference_is_required")

    review = {
        "schema_version": "1.0",
        "decision": decision,
        "reviewer": reviewer.strip(),
        "reviewed_at_utc": datetime.now(timezone.utc).isoformat(),
        "notes": notes.strip(),
        "evidence_references": [item.strip() for item in evidence],
        "opportunity_id": fingerprints["opportunity_id"],
        "artifact_fingerprints": {
            key: value for key, value in fingerprints.items() if key != "opportunity_id"
        },
    }
    serialized = json.dumps(review, ensure_ascii=False, indent=2) + "\n"
    review_path.write_text(serialized, encoding="utf-8")

    manifest["stages"]["factual_review"] = decision
    manifest["factual_review_record"] = {
        "path": "factual_review.json",
        "sha256": _sha256_bytes(serialized.encode("utf-8")),
        "reviewer": review["reviewer"],
        "reviewed_at_utc": review["reviewed_at_utc"],
    }
    if decision == "approved":
        manifest["status"] = "ready_for_image_generation"
        manifest["stages"]["image_generation"] = "ready"
    else:
        manifest["status"] = "rejected_factual_review"
        manifest["stages"]["image_generation"] = "blocked"
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return review


def validate_factual_approval(artifact_dir: str | Path) -> dict[str, Any]:
    """Verify an approval record and reject changed or substituted artifacts."""
    directory = Path(artifact_dir).expanduser().resolve()
    manifest_path = directory / "manifest.json"
    manifest = _read_json(manifest_path)
    review_path = directory / "factual_review.json"
    review = _read_json(review_path)

    if review.get("decision") != "approved":
        raise FactualReviewError("factual_review_not_approved")
    if not isinstance(review.get("reviewer"), str) or not review["reviewer"].strip():
        raise FactualReviewError("factual_review_reviewer_missing")
    if manifest.get("stages", {}).get("factual_review") != "approved":
        raise FactualReviewError("pipeline_manifest_does_not_record_approval")
    if manifest.get("status") not in {"ready_for_image_generation", "image_generated"}:
        raise FactualReviewError(f"pipeline_not_approved_for_image_generation:{manifest.get('status')}")

    expected_review_hash = manifest.get("factual_review_record", {}).get("sha256")
    actual_review_hash = _sha256_bytes(review_path.read_bytes())
    if not expected_review_hash or actual_review_hash != expected_review_hash:
        raise FactualReviewError("factual_review_record_hash_mismatch")

    current = _artifact_fingerprints(directory)
    recorded = review.get("artifact_fingerprints")
    if not isinstance(recorded, dict):
        raise FactualReviewError("factual_review_fingerprints_missing")
    if review.get("opportunity_id") != manifest.get("opportunity_id"):
        raise FactualReviewError("factual_review_opportunity_mismatch")
    for key in (
        "source_sha256",
        "visual_plan_sha256",
        "generation_prompt_sha256",
        "z_image_prompts_sha256",
    ):
        if recorded.get(key) != current[key]:
            raise FactualReviewError(f"approved_artifact_changed:{key}")
    if current["source_sha256"] != manifest.get("source_sha256"):
        raise FactualReviewError("source_hash_does_not_match_pipeline_manifest")
    if current["visual_plan_sha256"] != manifest.get("visual_plan_sha256"):
        raise FactualReviewError("visual_plan_hash_does_not_match_pipeline_manifest")
    return review
