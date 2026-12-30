"""One-command runner for an approved EventLink visual render.

Generation stays behind the factual-approval gate. The runner composes the
explicitly supplied official logo and stops at a human image-review boundary.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

from PIL import Image

from text2image.composition.branding import (
    LogoCompositionError,
    compose_approved_artifact_logo,
    resolve_eventlink_brand_asset,
)
from text2image.pipeline.review import (
    FactualReviewError,
    validate_factual_approval,
)

REPO_ROOT = Path(__file__).resolve().parents[3]
GENERATION_SCRIPT = REPO_ROOT / "scripts/generation/generate_zimage_turbo.py"


class ApprovedVisualRunError(ValueError):
    """Raised when an approved visual run cannot safely start."""


def _read_object(path: Path, *, label: str) -> dict[str, Any]:
    if not path.is_file() or path.stat().st_size == 0:
        raise ApprovedVisualRunError(f"required_artifact_missing:{label}")
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ApprovedVisualRunError(f"invalid_artifact:{label}") from exc
    if not isinstance(payload, dict):
        raise ApprovedVisualRunError(f"artifact_must_be_object:{label}")
    return payload


def _atomic_write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            prefix=f".{path.stem}-",
            suffix=".tmp",
            dir=path.parent,
            mode="w",
            encoding="utf-8",
            delete=False,
        ) as stream:
            temp_path = Path(stream.name)
            json.dump(payload, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
        os.replace(temp_path, path)
    finally:
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)


def _validate_preflight_ratio(name: str, value: float, *, maximum: float) -> None:
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        raise ApprovedVisualRunError(f"{name}_must_be_numeric")
    if not 0 < float(value) <= maximum:
        raise ApprovedVisualRunError(f"{name}_out_of_range")


def preflight_approved_visual_run(
    artifact_dir: str | Path,
    logo_path: str | Path | None = None,
    *,
    width: int = 1024,
    height: int = 576,
    position: str = "bottom-right",
    max_width_ratio: float = 0.085,
    max_height_ratio: float = 0.10,
    margin_ratio: float = 0.03,
    opacity: float = 1.0,
) -> dict[str, Any]:
    """Validate all non-GPU prerequisites without generating or changing files."""
    directory = Path(artifact_dir).expanduser().resolve()
    logo_file, brand_asset_type, brand_asset_source = resolve_eventlink_brand_asset(logo_path)
    if not directory.is_dir():
        raise ApprovedVisualRunError("artifact_directory_missing")
    if not logo_file.is_file() or logo_file.stat().st_size == 0:
        raise ApprovedVisualRunError("official_logo_asset_missing_or_empty")
    if width <= 0 or height <= 0:
        raise ApprovedVisualRunError("image_dimensions_must_be_positive")
    if width % 16 or height % 16:
        raise ApprovedVisualRunError("image_dimensions_must_be_divisible_by_16")
    if abs((width / height) - (16 / 9)) > 0.001:
        raise ApprovedVisualRunError("image_dimensions_must_be_16_9")
    if position not in {"bottom-left", "bottom-right"}:
        raise ApprovedVisualRunError("logo_position_must_be_bottom_left_or_bottom_right")
    _validate_preflight_ratio("max_width_ratio", max_width_ratio, maximum=0.5)
    _validate_preflight_ratio("max_height_ratio", max_height_ratio, maximum=0.5)
    _validate_preflight_ratio("margin_ratio", margin_ratio, maximum=0.25)
    if not isinstance(opacity, (int, float)) or isinstance(opacity, bool) or not 0 < opacity <= 1:
        raise ApprovedVisualRunError("logo_opacity_must_be_in_range_0_to_1")

    try:
        with Image.open(logo_file) as logo:
            logo.verify()
    except Exception as exc:
        raise ApprovedVisualRunError("official_logo_asset_is_not_a_readable_image") from exc

    manifest = _read_object(directory / "manifest.json", label="manifest.json")
    if manifest.get("status") not in {
        "ready_for_image_generation",
        "image_generated",
    }:
        raise ApprovedVisualRunError(
            f"artifact_not_ready_for_generation:{manifest.get('status')}"
        )
    if (directory / "image_review.json").exists():
        raise ApprovedVisualRunError("image_review_already_recorded")
    if manifest.get("image_composition") is not None:
        raise ApprovedVisualRunError("logo_composition_already_exists")
    if manifest.get("stages", {}).get("image_review") not in {
        None,
        "pending_human_review",
        "blocked_generation_failed",
        "blocked_composition_failed",
    }:
        raise ApprovedVisualRunError("image_review_already_started")
    if manifest.get("stages", {}).get("factual_review") != "approved":
        raise ApprovedVisualRunError("factual_review_is_not_approved")
    history_path = directory / "visual_pipeline_runs.json"
    if history_path.exists():
        history = _read_object(history_path, label="visual_pipeline_runs.json")
        if history.get("opportunity_id") != manifest.get("opportunity_id"):
            raise ApprovedVisualRunError("visual_pipeline_history_opportunity_mismatch")
        runs = history.get("runs")
        if not isinstance(runs, list) or not all(isinstance(item, dict) for item in runs):
            raise ApprovedVisualRunError("visual_pipeline_run_history_invalid")
    if not GENERATION_SCRIPT.is_file():
        raise ApprovedVisualRunError("z_image_generation_script_missing")

    try:
        approval = validate_factual_approval(directory)
    except FactualReviewError as exc:
        raise ApprovedVisualRunError(f"factual_approval_invalid:{exc}") from exc

    opportunity_id = manifest.get("opportunity_id")
    if not isinstance(opportunity_id, str) or not opportunity_id.strip():
        raise ApprovedVisualRunError("opportunity_id_missing_from_manifest")

    return {
        "artifact_dir": str(directory),
        "opportunity_id": opportunity_id,
        "reviewer": approval.get("reviewer"),
        "factual_review_sha256": manifest.get("factual_review_record", {}).get("sha256"),
        "logo_path": str(logo_file),
        "brand_asset_type": brand_asset_type,
        "brand_asset_source": brand_asset_source,
        "width": width,
        "height": height,
        "position": position,
        "max_width_ratio": float(max_width_ratio),
        "max_height_ratio": float(max_height_ratio),
        "margin_ratio": float(margin_ratio),
        "opacity": float(opacity),
        "generation_script": str(GENERATION_SCRIPT),
    }


def _append_run_record(
    artifact_dir: Path,
    manifest: dict[str, Any],
    run_record: dict[str, Any],
) -> None:
    history_path = artifact_dir / "visual_pipeline_runs.json"
    history = (
        _read_object(history_path, label="visual_pipeline_runs.json")
        if history_path.exists()
        else {
            "schema_version": "1.0",
            "opportunity_id": manifest.get("opportunity_id"),
            "runs": [],
        }
    )
    if history.get("opportunity_id") != manifest.get("opportunity_id"):
        raise ApprovedVisualRunError("visual_pipeline_history_opportunity_mismatch")
    runs = history.get("runs")
    if not isinstance(runs, list) or not all(isinstance(item, dict) for item in runs):
        raise ApprovedVisualRunError("visual_pipeline_run_history_invalid")
    if any(item.get("run_id") == run_record["run_id"] for item in runs):
        raise ApprovedVisualRunError("visual_pipeline_run_id_already_recorded")
    runs.append(run_record)
    _atomic_write_json(history_path, history)

    stages = manifest.setdefault("stages", {})
    stages["visual_pipeline"] = run_record["status"]
    if run_record["status"] == "pending_human_image_review":
        stages["image_generation"] = "completed"
        stages["image_composition"] = "completed"
        stages["image_review"] = "pending_human_review"
    elif run_record["status"] == "generation_failed":
        stages["image_generation"] = "failed"
        stages["image_review"] = "blocked_generation_failed"
    elif run_record["status"] == "composition_failed":
        stages["image_generation"] = "completed"
        stages["image_composition"] = "failed"
        stages["image_review"] = "blocked_composition_failed"
    manifest["visual_pipeline"] = {
        "latest_run_id": run_record["run_id"],
        "status": run_record["status"],
    }
    _atomic_write_json(artifact_dir / "manifest.json", manifest)


def _verify_composition_output(
    composition: dict[str, Any],
    *,
    logo_path: Path,
    brand_asset_type: str,
    brand_asset_source: str,
) -> dict[str, Any]:
    """Read back and verify the final image, metadata and official logo binding."""
    if composition.get("status") != "completed":
        raise ApprovedVisualRunError("logo_composition_status_not_completed")
    images = composition.get("images")
    if not isinstance(images, list) or len(images) != 1 or not isinstance(images[0], dict):
        raise ApprovedVisualRunError("logo_composition_did_not_produce_one_final_image")

    record = images[0]
    image_path = Path(str(record.get("path", ""))).expanduser().resolve()
    metadata_path = Path(str(record.get("metadata_path", ""))).expanduser().resolve()
    if not image_path.is_file() or image_path.stat().st_size == 0:
        raise ApprovedVisualRunError("final_composited_image_missing_or_empty")
    if not metadata_path.is_file() or metadata_path.stat().st_size == 0:
        raise ApprovedVisualRunError("final_composited_metadata_missing_or_empty")
    if _sha256_file(image_path) != record.get("sha256"):
        raise ApprovedVisualRunError("final_composited_image_hash_mismatch")
    if _sha256_file(metadata_path) != record.get("metadata_sha256"):
        raise ApprovedVisualRunError("final_composited_metadata_hash_mismatch")

    metadata = _read_object(metadata_path, label="final_image_metadata")
    logo_sha = _sha256_file(logo_path)
    if metadata.get("logo_composited") is not True:
        raise ApprovedVisualRunError("final_image_metadata_logo_flag_missing")
    if metadata.get("logo_asset_sha256") != logo_sha:
        raise ApprovedVisualRunError("final_image_metadata_logo_hash_mismatch")
    if metadata.get("brand_asset_type") != brand_asset_type:
        raise ApprovedVisualRunError("final_image_metadata_brand_asset_type_mismatch")
    if metadata.get("brand_asset_source") != brand_asset_source:
        raise ApprovedVisualRunError("final_image_metadata_brand_asset_source_mismatch")
    if metadata.get("brand_usage") != "illustration_signature":
        raise ApprovedVisualRunError("final_image_metadata_brand_usage_mismatch")
    if metadata.get("output_path") != str(image_path):
        raise ApprovedVisualRunError("final_image_metadata_output_path_mismatch")

    return {
        "path": str(image_path),
        "sha256": record["sha256"],
        "metadata_path": str(metadata_path),
        "metadata_sha256": record["metadata_sha256"],
        "logo_asset_sha256": logo_sha,
        "brand_asset_type": metadata.get("brand_asset_type"),
        "brand_asset_source": metadata.get("brand_asset_source"),
        "brand_usage": metadata.get("brand_usage"),
        "width": metadata.get("width_actual"),
        "height": metadata.get("height_actual"),
    }


def run_approved_visual_pipeline(
    artifact_dir: str | Path,
    logo_path: str | Path | None = None,
    *,
    position: str = "bottom-right",
    max_width_ratio: float = 0.085,
    max_height_ratio: float = 0.10,
    margin_ratio: float = 0.03,
    opacity: float = 1.0,
    width: int = 1024,
    height: int = 576,
    seed: int | None = None,
    revision: str | None = None,
    output_dir: str | Path | None = None,
    command_runner: Callable[..., Any] | None = None,
) -> dict[str, Any]:
    """Generate, composite, and stop at mandatory human image review."""
    preflight = preflight_approved_visual_run(
        artifact_dir,
        logo_path,
        width=width,
        height=height,
        position=position,
        max_width_ratio=max_width_ratio,
        max_height_ratio=max_height_ratio,
        margin_ratio=margin_ratio,
        opacity=opacity,
    )
    directory = Path(preflight["artifact_dir"])
    logo_file = Path(preflight["logo_path"])
    manifest = _read_object(directory / "manifest.json", label="manifest.json")
    run_record: dict[str, Any] = {
        "schema_version": "1.0",
        "run_id": uuid.uuid4().hex,
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "opportunity_id": preflight["opportunity_id"],
        "status": "running",
        "factual_review_sha256": preflight["factual_review_sha256"],
        "logo_asset_sha256": _sha256_file(logo_file),
        "brand_asset_type": preflight["brand_asset_type"],
        "brand_asset_source": preflight["brand_asset_source"],
        "brand_usage": "illustration_signature",
        "settings": {
            "width": width,
            "height": height,
            "position": position,
            "max_width_ratio": max_width_ratio,
            "max_height_ratio": max_height_ratio,
            "margin_ratio": margin_ratio,
            "opacity": opacity,
            "brand_asset_type": preflight["brand_asset_type"],
            "brand_asset_source": preflight["brand_asset_source"],
            "seed_override": seed,
            "model_revision": revision,
        },
        "stages": {
            "preflight": "passed",
            "image_generation": "running",
            "logo_composition": "not_started",
            "human_image_review": "pending",
        },
    }

    command = [
        sys.executable,
        str(GENERATION_SCRIPT),
        "--approved-artifact-dir",
        str(directory),
        "--width",
        str(width),
        "--height",
        str(height),
    ]
    if seed is not None:
        command.extend(["--seed", str(seed)])
    if revision:
        command.extend(["--revision", revision])
    if output_dir is not None:
        command.extend(["--output-dir", str(Path(output_dir).expanduser().resolve())])
    run_record["generation_command"] = command

    runner = command_runner or subprocess.run
    try:
        result = runner(command, cwd=str(REPO_ROOT), check=False)
        return_code = getattr(result, "returncode", None)
    except OSError as exc:
        return_code = None
        run_record["generation_exception"] = {
            "type": type(exc).__name__,
            "message": str(exc),
        }
    run_record["generation_returncode"] = return_code
    if return_code != 0:
        run_record["status"] = "generation_failed"
        run_record["stages"]["image_generation"] = "failed"
        run_record["error"] = {
            "code": "z_image_generation_failed",
            "returncode": return_code,
        }
        _append_run_record(directory, manifest, run_record)
        return run_record

    run_record["stages"]["image_generation"] = "completed"
    manifest = _read_object(directory / "manifest.json", label="manifest.json")
    if manifest.get("status") != "image_generated":
        run_record["status"] = "generation_failed"
        run_record["stages"]["image_generation"] = "failed"
        run_record["error"] = {
            "code": "generation_command_did_not_update_artifact_manifest",
            "manifest_status": manifest.get("status"),
        }
        _append_run_record(directory, manifest, run_record)
        return run_record

    run_record["stages"]["logo_composition"] = "running"
    try:
        composition = compose_approved_artifact_logo(
            directory,
            logo_file,
            position=position,  # type: ignore[arg-type]
            max_width_ratio=max_width_ratio,
            max_height_ratio=max_height_ratio,
            margin_ratio=margin_ratio,
            opacity=opacity,
            brand_asset_type=preflight["brand_asset_type"],
            brand_asset_source=preflight["brand_asset_source"],
        )
        final_record = _verify_composition_output(
            composition,
            logo_path=logo_file,
            brand_asset_type=preflight["brand_asset_type"],
            brand_asset_source=preflight["brand_asset_source"],
        )
    except (LogoCompositionError, ApprovedVisualRunError, OSError, ValueError) as exc:
        run_record["status"] = "composition_failed"
        run_record["stages"]["logo_composition"] = "failed"
        run_record["error"] = {
            "code": "eventlink_logo_composition_failed",
            "type": type(exc).__name__,
            "message": str(exc),
        }
        manifest = _read_object(directory / "manifest.json", label="manifest.json")
        _append_run_record(directory, manifest, run_record)
        return run_record

    manifest = _read_object(directory / "manifest.json", label="manifest.json")
    run_record["final_image"] = final_record
    run_record["stages"]["logo_composition"] = "completed"
    run_record["status"] = "pending_human_image_review"
    run_record["next_required_action"] = (
        "Inspect the final branded PNG, then run scripts/pipeline/record_image_review.py."
    )
    _append_run_record(directory, manifest, run_record)
    return run_record


def _sha256_file(path: Path) -> str:
    import hashlib

    return hashlib.sha256(path.read_bytes()).hexdigest()
