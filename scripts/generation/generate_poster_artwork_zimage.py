#!/usr/bin/env python3
"""Generate a text-free Z-Image-Turbo artwork preview for an EventLink poster."""
from __future__ import annotations

import argparse
import gc
import hashlib
import json
import sys
import time
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "src"))
sys.path.insert(0, str(REPO_ROOT / "scripts" / "generation"))

from generate_zimage_turbo import (  # noqa: E402
    DEFAULT_GUIDANCE,
    DEFAULT_HEIGHT,
    DEFAULT_STEPS,
    DEFAULT_WIDTH,
    MODEL_ID,
    build_pipeline,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--poster-metadata", required=True, type=Path)
    parser.add_argument("--prompt-file", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--width", type=int, default=DEFAULT_WIDTH)
    parser.add_argument("--height", type=int, default=DEFAULT_HEIGHT)
    parser.add_argument("--seed", type=int, default=20261231)
    parser.add_argument("--revision", help="Optional pinned Hugging Face model revision.")
    parser.add_argument("--model-id", default=MODEL_ID, help="Hugging Face Diffusers pipeline repository.")
    parser.add_argument(
        "--model-placement",
        choices=("sequential_cpu_offload", "model_cpu_offload"),
        default="sequential_cpu_offload",
        help="Offload mode; model-level offload is preferred for the compact 4-bit Colab checkpoint.",
    )
    parser.add_argument("--overwrite", action="store_true")
    return parser.parse_args()


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _read_json(path: Path, label: str) -> dict[str, Any]:
    if not path.is_file() or path.stat().st_size == 0:
        raise FileNotFoundError(f"{label}_missing_or_empty")
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{label}_must_be_object")
    return value


def main() -> int:
    args = parse_args()
    if args.width <= 0 or args.height <= 0:
        raise ValueError("width_and_height_must_be_positive")
    if args.width % 16 or args.height % 16:
        raise ValueError("width_and_height_must_be_divisible_by_16")
    if abs((args.width / args.height) - (16 / 9)) > 0.02:
        raise ValueError("poster_artwork_must_use_landscape_16_9")
    if args.seed < 0:
        raise ValueError("seed_must_be_nonnegative")

    poster_metadata_path = args.poster_metadata.expanduser().resolve()
    prompt_path = args.prompt_file.expanduser().resolve()
    poster_metadata = _read_json(poster_metadata_path, "poster_metadata")
    if poster_metadata.get("renderer") != "eventlink_opportunity_poster":
        raise ValueError("poster_metadata_renderer_is_unrecognized")
    if poster_metadata.get("status") != "preview_not_approved":
        raise ValueError("poster_metadata_must_be_preview_not_approved")
    if poster_metadata.get("approval_required_before_publication") is not True:
        raise ValueError("poster_metadata_must_require_publication_approval")
    opportunity_id = poster_metadata.get("opportunity_id")
    source_record_sha256 = poster_metadata.get("source_record_sha256")
    if not isinstance(opportunity_id, str) or not opportunity_id.strip():
        raise ValueError("poster_metadata_opportunity_id_missing")
    if not isinstance(source_record_sha256, str) or len(source_record_sha256) != 64:
        raise ValueError("poster_metadata_source_hash_missing_or_invalid")
    poster_image_path = Path(
        str(poster_metadata.get("output_path", ""))
    ).expanduser().resolve()
    if not poster_image_path.is_file():
        raise FileNotFoundError("poster_image_file_missing")
    if _sha256(poster_image_path.read_bytes()) != poster_metadata.get("output_sha256"):
        raise ValueError("poster_image_hash_mismatch")
    if Path(str(poster_metadata.get("artwork_prompt_path", ""))).resolve() != prompt_path:
        raise ValueError("artwork_prompt_path_does_not_match_poster_metadata")
    if not prompt_path.is_file() or prompt_path.stat().st_size == 0:
        raise FileNotFoundError("artwork_prompt_file_missing_or_empty")
    prompt = prompt_path.read_text(encoding="utf-8").rstrip("\n")
    if not prompt.strip():
        raise ValueError("artwork_prompt_must_not_be_empty")
    prompt_sha256 = _sha256(prompt.encode("utf-8"))
    if prompt_sha256 != poster_metadata.get("artwork_prompt_sha256"):
        raise ValueError("artwork_prompt_hash_mismatch")

    output_path = args.output.expanduser().resolve()
    if output_path.suffix.lower() != ".png":
        raise ValueError("artwork_output_must_use_png_extension")
    if output_path == poster_image_path:
        raise ValueError("artwork_output_must_not_overwrite_source_poster")
    metadata_path = output_path.with_suffix(".json")
    if metadata_path == poster_metadata_path:
        raise ValueError("artwork_metadata_must_not_overwrite_source_poster_metadata")
    if (output_path.exists() or metadata_path.exists()) and not args.overwrite:
        raise FileExistsError("artwork_output_exists_use_overwrite_to_replace")
    output_path.parent.mkdir(parents=True, exist_ok=True)

    import torch
    from PIL import Image, ImageStat

    model_id = args.model_id
    use_sequential_offload = args.model_placement == "sequential_cpu_offload"
    ram_available_before_gib = None
    try:
        with open("/proc/meminfo", "r", encoding="utf-8") as memory_info:
            for line in memory_info:
                if line.startswith("MemAvailable:"):
                    ram_available_before_gib = int(line.split()[1]) / (1024 ** 2)
                    break
    except OSError:
        pass
    if ram_available_before_gib is not None:
        print(f"RAM disponible avant chargement du modèle : {ram_available_before_gib:.2f} Gio", flush=True)
    free_vram_bytes, total_vram_bytes = torch.cuda.mem_get_info(0)
    print(
        "VRAM avant chargement du modèle : "
        f"{free_vram_bytes / 1024**3:.2f} Gio libres / {total_vram_bytes / 1024**3:.2f} Gio",
        flush=True,
    )
    pipe, dtype_name = build_pipeline(
        torch,
        args.revision,
        sequential_cpu_offload=use_sequential_offload,
        low_cpu_mem_usage=True,
        model_id=model_id,
    )
    started = time.perf_counter()
    try:
        generator = torch.Generator(device="cuda").manual_seed(args.seed)
        torch.cuda.reset_peak_memory_stats(0)
        result = pipe(
            prompt=prompt,
            width=args.width,
            height=args.height,
            num_inference_steps=DEFAULT_STEPS,
            guidance_scale=DEFAULT_GUIDANCE,
            generator=generator,
        )
        elapsed = time.perf_counter() - started
        if not getattr(result, "images", None):
            raise RuntimeError("z_image_returned_no_images")
        artwork = result.images[0]
        if not isinstance(artwork, Image.Image):
            raise RuntimeError("z_image_output_is_not_a_pillow_image")
        if artwork.size != (args.width, args.height):
            raise RuntimeError("z_image_output_dimensions_do_not_match_request")
        rgb_artwork = artwork.convert("RGB")
        channel_ranges = [high - low for low, high in rgb_artwork.getextrema()]
        channel_stddev = ImageStat.Stat(rgb_artwork).stddev
        if max(channel_ranges, default=0) < 8 or sum(channel_stddev) / 3 < 2.0:
            raise RuntimeError(
                "z_image_returned_degenerate_or_black_image: "
                f"channel_ranges={channel_ranges}, stddev={channel_stddev}; "
                "the artwork is rejected and will not be composited"
            )
        temporary = output_path.with_suffix(output_path.suffix + ".tmp.png")
        artwork.save(temporary, format="PNG")
        temporary.replace(output_path)
        artwork_sha256 = _sha256(output_path.read_bytes())
        metadata = {
            "artifact_type": "eventlink_poster_text_free_artwork_preview",
            "status": "artwork_preview_not_approved",
            "publication_allowed": False,
            "opportunity_id": opportunity_id,
            "source_record_sha256": source_record_sha256,
            "poster_metadata_sha256": _sha256(poster_metadata_path.read_bytes()),
            "artwork_prompt_sha256": prompt_sha256,
            "artwork_prompt_version": poster_metadata.get("artwork_prompt_version"),
            "model_id": model_id,
            "model_revision": args.revision or "default-at-run-time",
            "seed": args.seed,
            "width": artwork.width,
            "height": artwork.height,
            "num_inference_steps": DEFAULT_STEPS,
            "guidance_scale": DEFAULT_GUIDANCE,
            "dtype": dtype_name,
            "cpu_offload_mode": "sequential" if use_sequential_offload else "model",
            "image_quality_gate": "passed_non_degenerate_rgb",
            "gpu_name": torch.cuda.get_device_name(0),
            "peak_gpu_memory_gib": round(torch.cuda.max_memory_allocated(0) / 1024**3, 3),
            "elapsed_seconds": round(elapsed, 3),
            "output_path": str(output_path),
            "output_sha256": artwork_sha256,
            "text_rendering": "not_requested_overlay_is_composed_separately",
        }
        temp_metadata = metadata_path.with_suffix(metadata_path.suffix + ".tmp")
        temp_metadata.write_text(
            json.dumps(metadata, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        temp_metadata.replace(metadata_path)
        del result, artwork
    finally:
        del pipe
        gc.collect()
        torch.cuda.empty_cache()

    print(json.dumps(metadata, ensure_ascii=False, indent=2))
    print(f"TEXT-FREE ARTWORK PREVIEW: {output_path}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise
