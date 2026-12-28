#!/usr/bin/env python3
"""Generate EventLink pilot visuals with the selected Z-Image-Turbo baseline.

This script intentionally uses a single model and never adds the EventLink logo.
The logo must be composited deterministically in a separate post-processing step.
"""

from __future__ import annotations

import argparse
import gc
import json
import platform
import sys
import time
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
MODEL_ID = "Tongyi-MAI/Z-Image-Turbo"
DEFAULT_PROMPTS = REPO_ROOT / "data/benchmark/prompts_pilot_v0.3.json"
DEFAULT_OUTPUT = REPO_ROOT / "outputs/generated/z_image_turbo_v0.3"
DEFAULT_WIDTH = 1024
DEFAULT_HEIGHT = 576
DEFAULT_STEPS = 9  # Official card: 9 pipeline steps = 8 effective DiT forwards.
DEFAULT_GUIDANCE = 0.0


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate one or all Text2Image pilot visuals with Z-Image-Turbo."
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--opportunity-id", help="Generate one opportunity, e.g. TI-OPP-001.")
    group.add_argument("--all", action="store_true", help="Generate all 20 pilot opportunities.")
    parser.add_argument("--prompts", type=Path, default=DEFAULT_PROMPTS)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--width", type=int, default=DEFAULT_WIDTH)
    parser.add_argument("--height", type=int, default=DEFAULT_HEIGHT)
    parser.add_argument("--seed", type=int, help="Override the deterministic opportunity seed (single item only).")
    parser.add_argument("--revision", help="Optional Hugging Face model revision/commit to pin.")
    parser.add_argument("--overwrite", action="store_true", help="Regenerate images that already exist.")
    return parser.parse_args()


def load_entries(path: Path) -> list[dict[str, Any]]:
    if not path.is_file():
        raise FileNotFoundError(f"Prompts file not found: {path}")
    payload = json.loads(path.read_text(encoding="utf-8"))
    entries = payload.get("prompts") if isinstance(payload, dict) else None
    if not isinstance(entries, list) or not entries:
        raise ValueError("Prompts JSON must contain a non-empty 'prompts' list.")
    for entry in entries:
        if not entry.get("opportunity_id") or not entry.get("z_image_turbo_prompt"):
            raise ValueError("Each prompt entry needs opportunity_id and z_image_turbo_prompt.")
    return entries


def opportunity_seed(opportunity_id: str) -> int:
    try:
        suffix = int(opportunity_id.rsplit("-", 1)[1])
    except (IndexError, ValueError) as exc:
        raise ValueError(f"Unexpected opportunity ID: {opportunity_id}") from exc
    return 20261227 + suffix


def build_pipeline(torch: Any, revision: str | None = None) -> tuple[Any, str]:
    if not torch.cuda.is_available():
        raise RuntimeError(
            "A CUDA GPU is required for this baseline. The local MX550 2GB is not suitable; "
            "run this script in a GPU notebook environment."
        )

    from diffusers import ZImagePipeline

    dtype = torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
    kwargs: dict[str, Any] = {
        "torch_dtype": dtype,
        "low_cpu_mem_usage": False,
    }
    if revision:
        kwargs["revision"] = revision

    print(f"Loading {MODEL_ID} with dtype={dtype} on {torch.cuda.get_device_name(0)}")
    pipe = ZImagePipeline.from_pretrained(MODEL_ID, **kwargs)
    # Recommended by the official model card for memory-constrained devices.
    pipe.enable_model_cpu_offload()
    pipe.set_progress_bar_config(disable=False)
    return pipe, str(dtype)


def generate_one(
    *,
    torch: Any,
    pipe: Any,
    dtype_name: str,
    entry: dict[str, Any],
    args: argparse.Namespace,
) -> dict[str, Any]:
    opportunity_id = entry["opportunity_id"]
    output_path = args.output_dir / f"{opportunity_id}.png"
    metadata_path = output_path.with_suffix(".json")
    prompt = entry["z_image_turbo_prompt"]
    seed = args.seed if args.seed is not None else opportunity_seed(opportunity_id)

    if output_path.exists() and not args.overwrite:
        if metadata_path.exists():
            print(f"{opportunity_id}: already generated; reusing {output_path}")
            return json.loads(metadata_path.read_text(encoding="utf-8"))
        raise FileExistsError(
            f"{output_path} exists without metadata. Use --overwrite to regenerate safely."
        )

    generator = torch.Generator(device="cuda").manual_seed(seed)
    torch.cuda.reset_peak_memory_stats(0)
    started = time.perf_counter()
    result = pipe(
        prompt=prompt,
        width=args.width,
        height=args.height,
        num_inference_steps=DEFAULT_STEPS,
        guidance_scale=DEFAULT_GUIDANCE,
        generator=generator,
    )
    elapsed = time.perf_counter() - started
    image = result.images[0]
    args.output_dir.mkdir(parents=True, exist_ok=True)
    image.save(output_path, format="PNG")

    metadata = {
        "opportunity_id": opportunity_id,
        "model_id": MODEL_ID,
        "model_revision": args.revision or "default-at-run-time",
        "model_key": "z_image_turbo",
        "prompt_version": "v0.3",
        "seed": seed,
        "width_requested": args.width,
        "height_requested": args.height,
        "width_actual": image.width,
        "height_actual": image.height,
        "num_inference_steps": DEFAULT_STEPS,
        "effective_dit_forward_passes": 8,
        "guidance_scale": DEFAULT_GUIDANCE,
        "negative_prompt": None,
        "dtype": dtype_name,
        "gpu_name": torch.cuda.get_device_name(0),
        "peak_gpu_memory_gb": round(torch.cuda.max_memory_allocated(0) / 1024**3, 3),
        "elapsed_seconds": round(elapsed, 3),
        "python_version": platform.python_version(),
        "torch_version": torch.__version__,
        "prompt": prompt,
        "output_path": str(output_path),
        "logo_composited": False,
    }
    metadata_path.write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(
        f"{opportunity_id}: saved {output_path} ({image.width}x{image.height}) "
        f"in {elapsed:.1f}s; peak VRAM={metadata['peak_gpu_memory_gb']}GB"
    )
    del result, image
    torch.cuda.empty_cache()
    return metadata


def main() -> int:
    args = parse_args()
    if args.width <= 0 or args.height <= 0:
        raise ValueError("Width and height must be positive integers.")
    if args.width % 16 or args.height % 16:
        raise ValueError("Use dimensions divisible by 16; the default 1024x576 is 16:9.")

    entries = load_entries(args.prompts)
    if args.all:
        selected = entries
        if args.seed is not None:
            raise ValueError("--seed override is only supported with --opportunity-id.")
    else:
        selected = [e for e in entries if e["opportunity_id"] == args.opportunity_id]
        if not selected:
            raise KeyError(f"Opportunity not found in prompt file: {args.opportunity_id}")

    import torch

    pipe, dtype_name = build_pipeline(torch, args.revision)
    try:
        records = [
            generate_one(torch=torch, pipe=pipe, dtype_name=dtype_name, entry=e, args=args)
            for e in selected
        ]
    finally:
        del pipe
        gc.collect()
        torch.cuda.empty_cache()

    summary_path = args.output_dir / "run_summary.json"
    existing: list[dict[str, Any]] = []
    if summary_path.exists():
        try:
            existing = json.loads(summary_path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            print(f"Warning: could not read previous summary at {summary_path}", file=sys.stderr)
    by_id = {
        r["opportunity_id"]: r
        for r in existing
        if isinstance(r, dict) and r.get("opportunity_id")
    }
    by_id.update({r["opportunity_id"]: r for r in records})
    args.output_dir.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(
        json.dumps(list(by_id.values()), ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Completed {len(records)} generation(s). Summary: {summary_path}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise
