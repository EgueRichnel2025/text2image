"""Deterministic EventLink logo composition for approved generated images."""

from __future__ import annotations

import hashlib
import json
import os
import tempfile
from pathlib import Path
from typing import Any, Literal

from PIL import Image

from text2image.pipeline.review import FactualReviewError, validate_factual_approval

LogoPosition = Literal["bottom-left", "bottom-right"]
REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_EVENTLINK_APP_ICON = REPO_ROOT / "assets/branding/EventLink_app_icon.png"
EVENTLINK_APP_ICON_SOURCE = "EventLink/assets/images/EventLink_app_icon.png"


def resolve_eventlink_brand_asset(
    asset_path: str | Path | None = None,
) -> tuple[Path, str, str]:
    """Resolve the approved packaged EventLink app icon or an explicit asset."""
    if asset_path is None:
        return (
            DEFAULT_EVENTLINK_APP_ICON.resolve(),
            "application_icon_signature",
            EVENTLINK_APP_ICON_SOURCE,
        )
    return Path(asset_path).expanduser().resolve(), "explicit_brand_asset", "explicitly_supplied"


class LogoCompositionError(ValueError):
    """Raised when a generated image cannot be safely branded."""


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _read_object(path: Path, *, label: str) -> dict[str, Any]:
    if not path.is_file() or path.stat().st_size == 0:
        raise LogoCompositionError(f"required_logo_composition_artifact_missing:{label}")
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise LogoCompositionError(f"invalid_logo_composition_artifact:{label}") from exc
    if not isinstance(value, dict):
        raise LogoCompositionError(f"logo_composition_artifact_must_be_object:{label}")
    return value


def _validate_ratio(name: str, value: float, *, maximum: float) -> None:
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        raise LogoCompositionError(f"{name}_must_be_numeric")
    if not 0 < float(value) <= maximum:
        raise LogoCompositionError(f"{name}_out_of_range")


def compose_eventlink_logo(
    source: Image.Image,
    logo: Image.Image,
    *,
    position: LogoPosition = "bottom-right",
    max_width_ratio: float = 0.16,
    max_height_ratio: float = 0.14,
    margin_ratio: float = 0.035,
    opacity: float = 1.0,
) -> Image.Image:
    """Overlay a supplied logo without redrawing, stretching or cropping it."""
    if position not in {"bottom-left", "bottom-right"}:
        raise LogoCompositionError("position_must_be_bottom_left_or_bottom_right")
    _validate_ratio("max_width_ratio", max_width_ratio, maximum=0.5)
    _validate_ratio("max_height_ratio", max_height_ratio, maximum=0.5)
    _validate_ratio("margin_ratio", margin_ratio, maximum=0.25)
    if not isinstance(opacity, (int, float)) or isinstance(opacity, bool) or not 0 < opacity <= 1:
        raise LogoCompositionError("opacity_must_be_in_range_0_to_1")

    base = source.convert("RGBA")
    mark = logo.convert("RGBA")
    alpha_bounds = mark.getchannel("A").getbbox()
    if alpha_bounds is None:
        raise LogoCompositionError("logo_has_no_visible_pixels")
    mark = mark.crop(alpha_bounds)

    width, height = base.size
    max_width = max(1, int(round(width * float(max_width_ratio))))
    max_height = max(1, int(round(height * float(max_height_ratio))))
    scale = min(max_width / mark.width, max_height / mark.height)
    target_size = (
        max(1, int(round(mark.width * scale))),
        max(1, int(round(mark.height * scale))),
    )
    mark = mark.resize(target_size, Image.Resampling.LANCZOS)

    if opacity < 1:
        alpha = mark.getchannel("A").point(lambda value: int(round(value * opacity)))
        mark.putalpha(alpha)

    margin = int(round(min(width, height) * float(margin_ratio)))
    if target_size[0] + 2 * margin > width or target_size[1] + 2 * margin > height:
        raise LogoCompositionError("logo_does_not_fit_inside_image_safe_area")

    x = margin if position == "bottom-left" else width - margin - target_size[0]
    y = height - margin - target_size[1]
    base.alpha_composite(mark, dest=(x, y))

    if source.mode == "RGBA":
        return base
    return base.convert("RGB")


def compose_approved_artifact_logo(
    artifact_dir: str | Path,
    logo_path: str | Path | None = None,
    *,
    position: LogoPosition = "bottom-right",
    max_width_ratio: float = 0.085,
    max_height_ratio: float = 0.10,
    margin_ratio: float = 0.03,
    opacity: float = 1.0,
    brand_asset_type: str | None = None,
    brand_asset_source: str | None = None,
) -> dict[str, Any]:
    """Create a separate branded PNG for one factually approved pipeline render.

    The raw generated PNG is never overwritten. The composition and logo asset
    are recorded in the artifact manifest and bound by SHA-256 fingerprints.
    """
    directory = Path(artifact_dir).expanduser().resolve()
    logo_file, resolved_asset_type, resolved_asset_source = resolve_eventlink_brand_asset(logo_path)
    brand_asset_type = brand_asset_type or resolved_asset_type
    brand_asset_source = brand_asset_source or resolved_asset_source
    if not logo_file.is_file() or logo_file.stat().st_size == 0:
        raise LogoCompositionError("logo_asset_missing_or_empty")

    try:
        validate_factual_approval(directory)
    except FactualReviewError as exc:
        raise LogoCompositionError(f"factual_approval_invalid:{exc}") from exc

    manifest_path = directory / "manifest.json"
    manifest = _read_object(manifest_path, label="manifest.json")
    if manifest.get("status") != "image_generated":
        raise LogoCompositionError(
            f"artifact_not_ready_for_logo_composition:{manifest.get('status')}"
        )
    if manifest.get("stages", {}).get("image_generation") != "completed":
        raise LogoCompositionError("image_generation_stage_not_completed")
    if manifest.get("image_composition") is not None:
        raise LogoCompositionError("logo_composition_already_recorded_refusing_to_overwrite")

    generation = manifest.get("image_generation")
    records = generation.get("images") if isinstance(generation, dict) else None
    if not isinstance(records, list) or len(records) != 1 or not isinstance(records[0], dict):
        raise LogoCompositionError("exactly_one_generated_image_is_required")

    raw_record = records[0]
    raw_path = Path(str(raw_record.get("path", ""))).expanduser()
    if not raw_path.is_absolute():
        raw_path = directory / raw_path
    raw_path = raw_path.resolve()
    raw_metadata_path = Path(str(raw_record.get("metadata_path", ""))).expanduser()
    if not raw_metadata_path.is_absolute():
        raw_metadata_path = directory / raw_metadata_path
    raw_metadata_path = raw_metadata_path.resolve()
    if not raw_path.is_file() or not raw_metadata_path.is_file():
        raise LogoCompositionError("generated_image_or_metadata_missing")
    raw_sha = _sha256_file(raw_path)
    raw_metadata_sha = _sha256_file(raw_metadata_path)
    if raw_sha != raw_record.get("sha256"):
        raise LogoCompositionError("generated_image_hash_mismatch")
    if raw_metadata_sha != raw_record.get("metadata_sha256"):
        raise LogoCompositionError("generated_image_metadata_hash_mismatch")

    metadata = _read_object(raw_metadata_path, label="generated_image_metadata")
    opportunity_id = manifest.get("opportunity_id")
    factual_review_sha = manifest.get("factual_review_record", {}).get("sha256")
    if metadata.get("opportunity_id") != opportunity_id:
        raise LogoCompositionError("generated_image_opportunity_mismatch")
    if metadata.get("factual_review_sha256") != factual_review_sha:
        raise LogoCompositionError("generated_image_uses_different_factual_approval")
    metadata_output_path = metadata.get("output_path")
    if metadata_output_path and Path(str(metadata_output_path)).expanduser().resolve() != raw_path:
        raise LogoCompositionError("generated_image_metadata_path_mismatch")
    prompt_path = directory / "generation_prompt.txt"
    if not prompt_path.is_file() or prompt_path.stat().st_size == 0:
        raise LogoCompositionError("generation_prompt_missing")
    expected_prompt = prompt_path.read_text(encoding="utf-8").rstrip("\n")
    if metadata.get("prompt") != expected_prompt:
        raise LogoCompositionError("generated_image_prompt_does_not_match_approved_prompt")

    try:
        with Image.open(raw_path) as raw_image:
            raw_image.load()
            source_image = raw_image.copy()
    except OSError as exc:
        raise LogoCompositionError("generated_image_cannot_be_opened") from exc
    width, height = source_image.size
    if height <= 0 or abs((width / height) - (16 / 9)) > 0.02:
        raise LogoCompositionError("generated_image_must_be_landscape_16_9")
    if metadata.get("width_actual") != width or metadata.get("height_actual") != height:
        raise LogoCompositionError("generated_image_dimensions_do_not_match_metadata")

    try:
        with Image.open(logo_file) as logo_image:
            logo_image.load()
            logo_asset = logo_image.copy()
    except OSError as exc:
        raise LogoCompositionError("logo_asset_cannot_be_opened") from exc

    branded = compose_eventlink_logo(
        source_image,
        logo_asset,
        position=position,
        max_width_ratio=max_width_ratio,
        max_height_ratio=max_height_ratio,
        margin_ratio=margin_ratio,
        opacity=opacity,
    )

    image_dir = raw_path.parent
    output_path = image_dir / f"{opportunity_id}_eventlink.png"
    output_metadata_path = output_path.with_suffix(".json")
    if output_path.exists() or output_metadata_path.exists():
        raise LogoCompositionError("branded_output_already_exists_refusing_to_overwrite")

    logo_sha = _sha256_file(logo_file)
    metadata_record = {
        **metadata,
        "output_path": str(output_path),
        "logo_composited": True,
        "logo_asset_sha256": logo_sha,
        "brand_asset_type": brand_asset_type,
        "brand_asset_source": brand_asset_source,
        "brand_usage": "illustration_signature",
        "logo_position": position,
        "composition_parameters": {
            "max_width_ratio": float(max_width_ratio),
            "max_height_ratio": float(max_height_ratio),
            "margin_ratio": float(margin_ratio),
            "opacity": float(opacity),
        },
        "source_image_path": str(raw_path),
        "source_image_sha256": raw_sha,
    }

    output_path.parent.mkdir(parents=True, exist_ok=True)
    image_temp: Path | None = None
    metadata_temp: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            prefix=".eventlink-image-", suffix=".png", dir=image_dir, delete=False
        ) as stream:
            image_temp = Path(stream.name)
        with tempfile.NamedTemporaryFile(
            prefix=".eventlink-metadata-", suffix=".json", dir=image_dir,
            mode="w", encoding="utf-8", delete=False
        ) as stream:
            metadata_temp = Path(stream.name)
            json.dump(metadata_record, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
        branded.save(image_temp, format="PNG")
        os.replace(image_temp, output_path)
        image_temp = None
        os.replace(metadata_temp, output_metadata_path)
        metadata_temp = None
    except Exception:
        for temporary in (image_temp, metadata_temp, output_path, output_metadata_path):
            if temporary is not None:
                temporary.unlink(missing_ok=True)
        raise

    output_sha = _sha256_file(output_path)
    output_metadata_sha = _sha256_file(output_metadata_path)
    composition_record = {
        "status": "completed",
        "source_image_path": str(raw_path),
        "source_image_metadata_path": str(raw_metadata_path),
        "source_image_sha256": raw_sha,
        "source_image_metadata_sha256": raw_metadata_sha,
        "logo_asset_path": str(logo_file),
        "logo_asset_sha256": logo_sha,
        "brand_asset_type": brand_asset_type,
        "brand_asset_source": brand_asset_source,
        "brand_usage": "illustration_signature",
        "logo_position": position,
        "parameters": metadata_record["composition_parameters"],
        "images": [{
            "path": str(output_path),
            "sha256": output_sha,
            "metadata_path": str(output_metadata_path),
            "metadata_sha256": output_metadata_sha,
        }],
    }
    manifest["stages"]["image_composition"] = "completed"
    manifest["image_composition"] = composition_record
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return composition_record
