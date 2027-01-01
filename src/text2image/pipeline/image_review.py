"""Human post-generation review bound to the exact rendered image and inputs.

This records separate factual-fidelity and visual-quality judgements. It does not
attempt to infer either judgement automatically.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Literal

from .review import FactualReviewError, validate_factual_approval

ImageRating = Literal["pass", "partial", "fail"]
_VALID_RATINGS = {"pass", "partial", "fail"}
VISUAL_CHECKLIST_VERSION = "eventlink-art-direction-v1.0"
VISUAL_CHECK_KEYS = (
    "event_specific_hero",
    "single_coherent_scene",
    "clear_visual_hierarchy",
    "typography_safe_area",
    "eventlink_category_identity",
    "no_text_or_pseudo_text",
    "no_ui_collage_or_text_bearing_props",
    "poster_typography_legibility",
    "brand_signature_placement",
    "professional_render_finish",
)
VISUAL_CHECK_DESCRIPTIONS = {
    "event_specific_hero": "The dominant subject clearly expresses this opportunity's real activity.",
    "single_coherent_scene": "The image shows one coherent scene, not a collage, grid, or multiple mini-scenes.",
    "clear_visual_hierarchy": "One hero subject dominates and supporting elements remain limited and subordinate.",
    "typography_safe_area": "A naturally integrated calm area remains for the later title and short copy.",
    "eventlink_category_identity": "The official EventLink category color is recognisable without overwhelming the scene.",
    "no_text_or_pseudo_text": "There is no generated text, pseudo-writing, letters, numbers, logo, watermark, or accidental glyph.",
    "no_ui_collage_or_text_bearing_props": "There are no distracting screens, dashboards, cards, signs, documents, or other text-bearing props.",
    "poster_typography_legibility": "On a composed poster, the title and short copy are readable, correctly rendered, unclipped, and well-spaced; on raw artwork, no unintended copy is present.",
    "brand_signature_placement": "The official EventLink app icon, when composited, is discreet, correctly placed, and does not compete with the event's hero subject; raw artwork has no invented brand mark.",
    "professional_render_finish": "The composition is balanced and polished, without major distortions, duplication, clutter, or visible artifacts.",
}


class ImageReviewError(ValueError):
    """Raised when a post-generation review cannot be recorded or verified."""


def _sha256_bytes(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def _sha256_file(path: Path) -> str:
    return _sha256_bytes(path.read_bytes())


def _read_object(path: Path, *, label: str) -> dict[str, Any]:
    if not path.is_file() or path.stat().st_size == 0:
        raise ImageReviewError(f"required_image_review_artifact_missing:{label}")
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ImageReviewError(f"invalid_image_review_artifact:{label}") from exc
    if not isinstance(value, dict):
        raise ImageReviewError(f"image_review_artifact_must_be_object:{label}")
    return value


def _resolve_recorded_path(value: Any, *, label: str, artifact_dir: Path) -> Path:
    if not isinstance(value, str) or not value.strip():
        raise ImageReviewError(f"image_review_path_missing:{label}")
    path = Path(value).expanduser()
    if not path.is_absolute():
        path = artifact_dir / path
    return path.resolve()


def _snapshot_generated_image(artifact_dir: Path) -> dict[str, Any]:
    """Verify the approved pipeline artifacts and the exact final image."""
    try:
        factual_review = validate_factual_approval(artifact_dir)
    except FactualReviewError as exc:
        raise ImageReviewError(f"factual_approval_invalid:{exc}") from exc

    manifest = _read_object(artifact_dir / "manifest.json", label="manifest.json")
    if manifest.get("status") != "image_generated":
        raise ImageReviewError(
            f"artifact_not_ready_for_image_review:{manifest.get('status')}"
        )
    if manifest.get("stages", {}).get("image_generation") != "completed":
        raise ImageReviewError("image_generation_stage_not_completed")

    image_generation = manifest.get("image_generation")
    raw_records = image_generation.get("images") if isinstance(image_generation, dict) else None
    if (
        not isinstance(raw_records, list)
        or len(raw_records) != 1
        or not isinstance(raw_records[0], dict)
    ):
        raise ImageReviewError("exactly_one_generated_image_is_required")

    raw_record = raw_records[0]
    raw_path = _resolve_recorded_path(
        raw_record.get("path"), label="raw_image", artifact_dir=artifact_dir
    )
    raw_metadata_path = _resolve_recorded_path(
        raw_record.get("metadata_path"),
        label="raw_image_metadata",
        artifact_dir=artifact_dir,
    )
    if not raw_path.is_file() or raw_path.stat().st_size == 0:
        raise ImageReviewError("generated_image_missing_or_empty")
    if not raw_metadata_path.is_file() or raw_metadata_path.stat().st_size == 0:
        raise ImageReviewError("generated_image_metadata_missing_or_empty")
    raw_sha = _sha256_file(raw_path)
    raw_metadata_sha = _sha256_file(raw_metadata_path)
    if raw_sha != raw_record.get("sha256"):
        raise ImageReviewError("generated_image_hash_mismatch")
    if raw_metadata_sha != raw_record.get("metadata_sha256"):
        raise ImageReviewError("generated_image_metadata_hash_mismatch")

    composition = manifest.get("image_composition")
    logo_asset_sha: str | None = None
    if composition is not None:
        if not isinstance(composition, dict) or composition.get("status") != "completed":
            raise ImageReviewError("image_composition_record_invalid")
        if _resolve_recorded_path(
            composition.get("source_image_path"),
            label="composition_source_image",
            artifact_dir=artifact_dir,
        ) != raw_path:
            raise ImageReviewError("composition_source_image_path_mismatch")
        if _resolve_recorded_path(
            composition.get("source_image_metadata_path"),
            label="composition_source_metadata",
            artifact_dir=artifact_dir,
        ) != raw_metadata_path:
            raise ImageReviewError("composition_source_metadata_path_mismatch")
        if composition.get("source_image_sha256") != raw_sha:
            raise ImageReviewError("composition_source_image_hash_mismatch")
        if composition.get("source_image_metadata_sha256") != raw_metadata_sha:
            raise ImageReviewError("composition_source_metadata_hash_mismatch")
        logo_path = _resolve_recorded_path(
            composition.get("logo_asset_path"),
            label="logo_asset",
            artifact_dir=artifact_dir,
        )
        if not logo_path.is_file() or logo_path.stat().st_size == 0:
            raise ImageReviewError("composited_logo_asset_missing")
        logo_asset_sha = _sha256_file(logo_path)
        if logo_asset_sha != composition.get("logo_asset_sha256"):
            raise ImageReviewError("composited_logo_asset_hash_mismatch")
        final_records = composition.get("images")
        if (
            not isinstance(final_records, list)
            or len(final_records) != 1
            or not isinstance(final_records[0], dict)
        ):
            raise ImageReviewError("exactly_one_composited_image_is_required")
        image_record = final_records[0]
    else:
        image_record = raw_record

    image_path = _resolve_recorded_path(
        image_record.get("path"), label="image", artifact_dir=artifact_dir
    )
    metadata_path = _resolve_recorded_path(
        image_record.get("metadata_path"),
        label="image_metadata",
        artifact_dir=artifact_dir,
    )
    if not image_path.is_file() or image_path.stat().st_size == 0:
        raise ImageReviewError("generated_image_missing_or_empty")
    if not metadata_path.is_file() or metadata_path.stat().st_size == 0:
        raise ImageReviewError("generated_image_metadata_missing_or_empty")

    actual_image_sha = _sha256_file(image_path)
    actual_metadata_sha = _sha256_file(metadata_path)
    if actual_image_sha != image_record.get("sha256"):
        raise ImageReviewError("generated_image_hash_mismatch")
    if actual_metadata_sha != image_record.get("metadata_sha256"):
        raise ImageReviewError("generated_image_metadata_hash_mismatch")

    with image_path.open("rb") as image_stream:
        png_header = image_stream.read(24)
    valid_png_header = (
        len(png_header) >= 24
        and png_header[:8] == b"\x89PNG\r\n\x1a\n"
        and png_header[12:16] == b"IHDR"
    )
    if not valid_png_header:
        raise ImageReviewError("generated_image_is_not_a_valid_png_header")
    png_width = int.from_bytes(png_header[16:20], "big")
    png_height = int.from_bytes(png_header[20:24], "big")

    metadata = _read_object(metadata_path, label="generated_image_metadata")
    opportunity_id = manifest.get("opportunity_id")
    if metadata.get("opportunity_id") != opportunity_id:
        raise ImageReviewError("generated_image_opportunity_mismatch")
    factual_review_sha = manifest.get("factual_review_record", {}).get("sha256")
    if metadata.get("factual_review_sha256") != factual_review_sha:
        raise ImageReviewError("generated_image_uses_different_factual_approval")

    if composition is not None:
        if metadata.get("logo_composited") is not True:
            raise ImageReviewError("composited_image_metadata_missing_logo_flag")
        if metadata.get("logo_asset_sha256") != logo_asset_sha:
            raise ImageReviewError("composited_image_logo_hash_mismatch")
        if metadata.get("source_image_sha256") != raw_sha:
            raise ImageReviewError("composited_image_source_hash_mismatch")
        if _resolve_recorded_path(
            metadata.get("source_image_path"),
            label="composited_source_image",
            artifact_dir=artifact_dir,
        ) != raw_path:
            raise ImageReviewError("composited_image_source_path_mismatch")

    prompt_path = artifact_dir / "generation_prompt.txt"
    if not prompt_path.is_file() or prompt_path.stat().st_size == 0:
        raise ImageReviewError("generation_prompt_missing")
    expected_prompt = prompt_path.read_text(encoding="utf-8").rstrip("\n")
    if metadata.get("prompt") != expected_prompt:
        raise ImageReviewError("generated_image_prompt_does_not_match_approved_prompt")

    metadata_output_path = metadata.get("output_path")
    if metadata_output_path:
        recorded_output = Path(str(metadata_output_path)).expanduser().resolve()
        if recorded_output != image_path:
            raise ImageReviewError("generated_image_metadata_path_mismatch")

    width = metadata.get("width_actual")
    height = metadata.get("height_actual")
    if (
        not isinstance(width, int)
        or isinstance(width, bool)
        or width <= 0
        or not isinstance(height, int)
        or isinstance(height, bool)
        or height <= 0
    ):
        raise ImageReviewError("generated_image_dimensions_missing_or_invalid")
    if (png_width, png_height) != (width, height):
        raise ImageReviewError("generated_image_dimensions_do_not_match_metadata")

    factual_review_path = artifact_dir / "factual_review.json"
    visual_plan_path = artifact_dir / "visual_plan.json"
    z_image_prompts_path = artifact_dir / "z_image_prompts.json"
    fingerprints = {
        "source_sha256": _sha256_file(artifact_dir / "source.json"),
        "visual_plan_sha256": hashlib.sha256(
            json.dumps(
                _read_object(visual_plan_path, label="visual_plan.json"),
                ensure_ascii=False,
                sort_keys=True,
            ).encode("utf-8")
        ).hexdigest(),
        "generation_prompt_sha256": _sha256_file(prompt_path),
        "z_image_prompts_sha256": _sha256_file(z_image_prompts_path),
        "factual_review_sha256": _sha256_file(factual_review_path),
        "raw_generated_image_sha256": raw_sha,
        "raw_generated_metadata_sha256": raw_metadata_sha,
    }
    if logo_asset_sha is not None:
        fingerprints["logo_asset_sha256"] = logo_asset_sha

    return {
        "opportunity_id": opportunity_id,
        "image_path": str(image_path),
        "metadata_path": str(metadata_path),
        "image_sha256": actual_image_sha,
        "metadata_sha256": actual_metadata_sha,
        "width": width,
        "height": height,
        "aspect_ratio": round(width / height, 6),
        "model_id": metadata.get("model_id"),
        "model_revision": metadata.get("model_revision"),
        "seed": metadata.get("seed"),
        "logo_composited": composition is not None,
        "logo_asset_sha256": logo_asset_sha,
        "fingerprints": fingerprints,
        "reviewer_factual_approval": factual_review.get("reviewer"),
    }


def _validate_visual_checks(value: Any) -> dict[str, bool]:
    """Require an explicit human PASS/FAIL judgement for every art-direction check."""
    if not isinstance(value, dict):
        raise ImageReviewError("visual_checks_must_be_object")
    missing = sorted(set(VISUAL_CHECK_KEYS) - set(value))
    extra = sorted(set(value) - set(VISUAL_CHECK_KEYS))
    if missing:
        raise ImageReviewError("visual_checks_missing:" + ",".join(missing))
    if extra:
        raise ImageReviewError("visual_checks_unknown:" + ",".join(extra))
    invalid = [key for key in VISUAL_CHECK_KEYS if type(value[key]) is not bool]
    if invalid:
        raise ImageReviewError("visual_checks_must_be_boolean:" + ",".join(invalid))
    return {key: value[key] for key in VISUAL_CHECK_KEYS}


def _decision_from_ratings(
    factual_fidelity: ImageRating,
    visual_quality: ImageRating,
    visual_checks: dict[str, bool],
) -> Literal["approved", "needs_revision", "rejected"]:
    if "fail" in {factual_fidelity, visual_quality}:
        return "rejected"
    if "partial" in {factual_fidelity, visual_quality} or not all(visual_checks.values()):
        return "needs_revision"
    return "approved"


def record_image_review(
    artifact_dir: str | Path,
    *,
    reviewer: str,
    factual_fidelity: ImageRating,
    factual_notes: str,
    visual_quality: ImageRating,
    visual_notes: str,
    visual_checks: dict[str, bool],
) -> dict[str, Any]:
    """Record a human image review without overwriting an earlier decision.

    Approval requires both ratings to PASS and every explicit art-direction
    checklist item to be True. A failed checklist item blocks approval and
    produces needs_revision; a FAIL rating rejects the image.
    """
    if not isinstance(reviewer, str) or not reviewer.strip():
        raise ImageReviewError("reviewer_must_be_nonempty")
    if factual_fidelity not in _VALID_RATINGS:
        raise ImageReviewError("invalid_factual_fidelity_rating")
    if visual_quality not in _VALID_RATINGS:
        raise ImageReviewError("invalid_visual_quality_rating")
    if not isinstance(factual_notes, str) or not factual_notes.strip():
        raise ImageReviewError("factual_notes_must_be_nonempty")
    if not isinstance(visual_notes, str) or not visual_notes.strip():
        raise ImageReviewError("visual_notes_must_be_nonempty")
    validated_visual_checks = _validate_visual_checks(visual_checks)

    directory = Path(artifact_dir).expanduser().resolve()
    review_path = directory / "image_review.json"
    if review_path.exists():
        raise ImageReviewError("image_review_already_recorded_refusing_to_overwrite")

    snapshot = _snapshot_generated_image(directory)
    decision = _decision_from_ratings(
        factual_fidelity, visual_quality, validated_visual_checks
    )
    failed_visual_checks = [
        key for key, passed in validated_visual_checks.items() if not passed
    ]
    review = {
        "schema_version": "1.1",
        "review_type": "post_generation_image_review",
        "decision": decision,
        "reviewer": reviewer.strip(),
        "reviewed_at_utc": datetime.now(timezone.utc).isoformat(),
        "opportunity_id": snapshot["opportunity_id"],
        "image": {
            "path": snapshot["image_path"],
            "sha256": snapshot["image_sha256"],
            "metadata_path": snapshot["metadata_path"],
            "metadata_sha256": snapshot["metadata_sha256"],
            "width": snapshot["width"],
            "height": snapshot["height"],
            "aspect_ratio": snapshot["aspect_ratio"],
            "model_id": snapshot["model_id"],
            "model_revision": snapshot["model_revision"],
            "seed": snapshot["seed"],
            "logo_composited": snapshot["logo_composited"],
            "logo_asset_sha256": snapshot["logo_asset_sha256"],
        },
        "ratings": {
            "factual_fidelity": factual_fidelity,
            "factual_notes": factual_notes.strip(),
            "visual_quality": visual_quality,
            "visual_notes": visual_notes.strip(),
        },
        "visual_checklist_version": VISUAL_CHECKLIST_VERSION,
        "visual_checks": validated_visual_checks,
        "visual_check_descriptions": VISUAL_CHECK_DESCRIPTIONS,
        "failed_visual_checks": failed_visual_checks,
        "artifact_fingerprints": snapshot["fingerprints"],
        "decision_rule": {
            "version": "1.1",
            "any_fail_rating": "rejected",
            "any_partial_rating": "needs_revision",
            "any_failed_visual_check": "needs_revision",
            "approved_requires_all_ratings_pass_and_all_visual_checks_true": True,
        },
        "pre_generation_factual_reviewer": snapshot["reviewer_factual_approval"],
    }

    serialized = json.dumps(review, ensure_ascii=False, indent=2) + "\n"
    review_path.write_text(serialized, encoding="utf-8")

    manifest_path = directory / "manifest.json"
    manifest = _read_object(manifest_path, label="manifest.json")
    manifest["stages"]["image_review"] = decision
    manifest["image_review_record"] = {
        "path": "image_review.json",
        "sha256": _sha256_bytes(serialized.encode("utf-8")),
        "decision": decision,
        "reviewer": review["reviewer"],
        "reviewed_at_utc": review["reviewed_at_utc"],
        "failed_visual_checks": failed_visual_checks,
    }
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return review


def validate_image_review(artifact_dir: str | Path) -> dict[str, Any]:
    """Verify that the review still refers to the same image and inputs."""
    directory = Path(artifact_dir).expanduser().resolve()
    manifest = _read_object(directory / "manifest.json", label="manifest.json")
    review_path = directory / "image_review.json"
    review = _read_object(review_path, label="image_review.json")
    record = manifest.get("image_review_record")
    if not isinstance(record, dict):
        raise ImageReviewError("manifest_image_review_record_missing")
    if record.get("path") != "image_review.json":
        raise ImageReviewError("manifest_image_review_path_mismatch")
    if _sha256_file(review_path) != record.get("sha256"):
        raise ImageReviewError("image_review_record_hash_mismatch")

    snapshot = _snapshot_generated_image(directory)
    if review.get("opportunity_id") != snapshot["opportunity_id"]:
        raise ImageReviewError("image_review_opportunity_mismatch")
    if review.get("image", {}).get("sha256") != snapshot["image_sha256"]:
        raise ImageReviewError("reviewed_image_changed")
    if review.get("image", {}).get("metadata_sha256") != snapshot["metadata_sha256"]:
        raise ImageReviewError("reviewed_image_metadata_changed")
    if review.get("artifact_fingerprints") != snapshot["fingerprints"]:
        raise ImageReviewError("reviewed_source_or_prompt_artifacts_changed")

    ratings = review.get("ratings")
    if not isinstance(ratings, dict):
        raise ImageReviewError("image_review_ratings_missing")
    factual_rating = ratings.get("factual_fidelity")
    visual_rating = ratings.get("visual_quality")
    if factual_rating not in _VALID_RATINGS:
        raise ImageReviewError("invalid_factual_fidelity_rating")
    if visual_rating not in _VALID_RATINGS:
        raise ImageReviewError("invalid_visual_quality_rating")
    for note_key in ("factual_notes", "visual_notes"):
        note = ratings.get(note_key)
        if not isinstance(note, str) or not note.strip():
            raise ImageReviewError(f"{note_key}_missing")

    reviewed_image = review.get("image")
    if not isinstance(reviewed_image, dict):
        raise ImageReviewError("image_review_image_record_missing")
    for key, snapshot_key in (
        ("path", "image_path"),
        ("metadata_path", "metadata_path"),
        ("width", "width"),
        ("height", "height"),
        ("aspect_ratio", "aspect_ratio"),
        ("model_id", "model_id"),
        ("model_revision", "model_revision"),
        ("seed", "seed"),
        ("logo_composited", "logo_composited"),
        ("logo_asset_sha256", "logo_asset_sha256"),
    ):
        if reviewed_image.get(key) != snapshot[snapshot_key]:
            raise ImageReviewError(f"reviewed_image_metadata_changed:{key}")

    if review.get("visual_checklist_version") != VISUAL_CHECKLIST_VERSION:
        raise ImageReviewError("image_review_visual_checklist_version_mismatch")
    visual_checks = _validate_visual_checks(review.get("visual_checks"))
    descriptions = review.get("visual_check_descriptions")
    if (
        not isinstance(descriptions, dict)
        or set(descriptions) != set(VISUAL_CHECK_KEYS)
        or any(not isinstance(item, str) or not item.strip() for item in descriptions.values())
    ):
        raise ImageReviewError("image_review_visual_check_descriptions_invalid")
    failed_visual_checks = [
        key for key, passed in visual_checks.items() if not passed
    ]
    if review.get("failed_visual_checks") != failed_visual_checks:
        raise ImageReviewError("image_review_failed_visual_checks_mismatch")
    if record.get("failed_visual_checks") != failed_visual_checks:
        raise ImageReviewError("manifest_failed_visual_checks_mismatch")
    expected_decision = _decision_from_ratings(
        factual_rating, visual_rating, visual_checks
    )
    if review.get("decision") != expected_decision or record.get("decision") != expected_decision:
        raise ImageReviewError("image_review_decision_mismatch")
    if record.get("reviewer") != review.get("reviewer"):
        raise ImageReviewError("image_review_reviewer_mismatch")
    if manifest.get("stages", {}).get("image_review") != expected_decision:
        raise ImageReviewError("manifest_image_review_stage_mismatch")
    return review
