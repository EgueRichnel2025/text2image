#!/usr/bin/env python3
"""Generate EventLink pilot visuals with the selected Z-Image-Turbo baseline.

This script intentionally uses a single model and never adds the EventLink logo.
The logo must be composited deterministically in a separate post-processing step.
"""

from __future__ import annotations

import argparse
import gc
import hashlib
import json
import platform
import sys
import time
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "src"))

from text2image.pipeline.review import validate_factual_approval  # noqa: E402

MODEL_ID = "Tongyi-MAI/Z-Image-Turbo"
DEFAULT_PROMPTS = REPO_ROOT / "data/benchmark/prompts_pilot_v0.3.json"
DEFAULT_OUTPUT = REPO_ROOT / "outputs/generated/z_image_turbo_v0.3"
DEFAULT_WIDTH = 1024
DEFAULT_HEIGHT = 576
DEFAULT_STEPS = 9  # Official card: 9 pipeline steps = 8 effective DiT forwards.
DEFAULT_GUIDANCE = 0.0


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate Text2Image visuals with Z-Image-Turbo."
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--opportunity-id", help="Generate one research/baseline prompt.")
    group.add_argument("--all", action="store_true", help="Generate all prompts in a benchmark file.")
    group.add_argument(
        "--approved-artifact-dir",
        type=Path,
        help="Generate only from a pipeline artifact with a valid factual approval record.",
    )
    parser.add_argument(
        "--research-mode",
        action="store_true",
        help="Explicitly opt into unapproved research/baseline prompt generation.",
    )
    parser.add_argument(
        "--prompts",
        type=Path,
        help="Prompt JSON for research/baseline mode. Approved-artifact mode uses its bound prompt.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        help="Output folder. Approved-artifact mode defaults to <artifact-dir>/images.",
    )
    parser.add_argument("--width", type=int, default=DEFAULT_WIDTH)
    parser.add_argument("--height", type=int, default=DEFAULT_HEIGHT)
    parser.add_argument("--seed", type=int, help="Override the deterministic opportunity seed (single item only).")
    parser.add_argument("--revision", help="Optional Hugging Face model revision/commit to pin.")
    parser.add_argument("--overwrite", action="store_true", help="Regenerate images that already exist.")
    args = parser.parse_args()
    if args.approved_artifact_dir is not None and args.research_mode:
        parser.error("--research-mode cannot be combined with --approved-artifact-dir.")
    if args.approved_artifact_dir is None and not args.research_mode:
        parser.error("Use --approved-artifact-dir for approved production renders, or explicitly pass --research-mode for experiments.")
    return args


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


def _probe_bf16_inference_kernels(torch: Any) -> bool:
    """Exercise the small CUDA ops Z-Image relies on before trusting BF16 emulation."""
    import torch.nn.functional as functional

    device = "cuda"
    dtype = torch.bfloat16
    # Tiny deterministic tensors keep this preflight cheap and make sure that
    # allocation alone is not mistaken for usable BF16 matmul/normalization/attention.
    q = torch.ones((1, 2, 4, 16), device=device, dtype=dtype)
    k = torch.ones((1, 2, 4, 16), device=device, dtype=dtype)
    v = torch.ones((1, 2, 4, 16), device=device, dtype=dtype)
    matrix = torch.ones((16, 16), device=device, dtype=dtype)
    outputs = (
        matrix @ matrix,
        functional.layer_norm(matrix, (16,)),
        functional.scaled_dot_product_attention(q, k, v),
    )
    torch.cuda.synchronize()
    return all(bool(torch.isfinite(output).all().item()) for output in outputs)


def _select_inference_dtype(torch: Any):
    """Use native/emulated BF16 only after an op-level probe; never use unsafe FP16."""
    major, _minor = torch.cuda.get_device_capability(0)
    native_bf16 = major >= 8 and torch.cuda.is_bf16_supported()
    if native_bf16:
        print("Precision preflight: native BF16 supported by GPU architecture")
        return torch.bfloat16

    # torch.cuda.is_bf16_supported() defaults to including emulation on Turing.
    # A storage-only check is insufficient: test matmul, LayerNorm and SDPA before
    # loading the model. Z-Image FP16 overflows on Turing/Volta and can yield NaNs.
    try:
        if torch.cuda.is_bf16_supported() and _probe_bf16_inference_kernels(torch):
            print("Precision preflight: BF16 runtime kernels passed (emulation permitted)")
            return torch.bfloat16
    except Exception as exc:
        print(f"Precision preflight: BF16 operation probe failed: {type(exc).__name__}: {exc}")
    print("Precision preflight: using FP32 fallback; FP16 is disabled for Z-Image")
    return torch.float32


def build_pipeline(
    torch: Any,
    revision: str | None = None,
    *,
    sequential_cpu_offload: bool = False,
    low_cpu_mem_usage: bool = True,
    model_id: str = MODEL_ID,
) -> tuple[Any, str]:
    if not torch.cuda.is_available():
        raise RuntimeError(
            "A CUDA GPU is required for this baseline. The local MX550 2GB is not suitable; "
            "run this script in a GPU notebook environment."
        )

    from diffusers import ZImagePipeline

    # Keep Z-Image's activation range: BF16 when PyTorch supports it (including
    # emulation on Turing), otherwise FP32. Do not silently fall back to FP16.
    dtype = _select_inference_dtype(torch)
    # Meta-device initialization + streamed safetensors loading avoids the
    # extra full-size random model copy that can exhaust Colab host RAM.
    kwargs: dict[str, Any] = {
        "dtype": dtype,
        "low_cpu_mem_usage": low_cpu_mem_usage,
        "use_safetensors": True,
    }
    if revision:
        kwargs["revision"] = revision

    print(
        f"Loading {model_id} with dtype={dtype} on {torch.cuda.get_device_name(0)} "
        f"(low_cpu_mem_usage={low_cpu_mem_usage}, safetensors=True)"
    )
    pipe = ZImagePipeline.from_pretrained(model_id, **kwargs)
    # Model-level offload keeps the active transformer entirely on the GPU.
    # The large Z-Image transformer can exceed a 16 GiB T4 once activations
    # are allocated, so the poster path can opt into leaf-level sequential
    # offload. It is slower, but keeps only the currently executing layers on GPU.
    if sequential_cpu_offload:
        print("CPU offload mode: sequential (layer-level)")
        pipe.enable_sequential_cpu_offload()
    else:
        print("CPU offload mode: model-level")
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
            existing_metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
            expected_review = getattr(args, "factual_review_sha256", None)
            recorded_review = existing_metadata.get("factual_review_sha256")
            if expected_review != recorded_review:
                raise FileExistsError(
                    f"{output_path} was generated under a different review context; "
                    "use --overwrite to regenerate under the current approval."
                )
            print(f"{opportunity_id}: already generated under the same review; reusing {output_path}")
            return existing_metadata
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
        "factual_review_sha256": getattr(args, "factual_review_sha256", None),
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

    approved_artifact_dir: Path | None = None
    approval_record: dict[str, Any] | None = None
    if args.approved_artifact_dir is not None:
        approved_artifact_dir = args.approved_artifact_dir.expanduser().resolve()
        if args.prompts is not None:
            raise ValueError("Approved-artifact mode uses its bound z_image_prompts.json; do not pass --prompts.")
        approval_record = validate_factual_approval(approved_artifact_dir)
        manifest = json.loads((approved_artifact_dir / "manifest.json").read_text(encoding="utf-8"))
        opportunity_id = manifest.get("opportunity_id")
        if not isinstance(opportunity_id, str) or not opportunity_id:
            raise ValueError("Approved artifact manifest has no opportunity_id.")
        prompt_path = approved_artifact_dir / "z_image_prompts.json"
        entries = load_entries(prompt_path)
        selected = [entry for entry in entries if entry["opportunity_id"] == opportunity_id]
        if len(entries) != 1 or len(selected) != 1:
            raise ValueError("Approved artifact must contain exactly one prompt matching its opportunity_id.")
        args.opportunity_id = opportunity_id
        args.prompts = prompt_path
        args.output_dir = args.output_dir or (approved_artifact_dir / "images")
        approval_sha = manifest.get("factual_review_record", {}).get("sha256")
        if not approval_sha:
            raise ValueError("Approved artifact manifest does not bind its factual review record.")
        args.factual_review_sha256 = approval_sha
        selected_entries = selected
        print(f"Factual approval verified for {opportunity_id} by {approval_record['reviewer']}.")
    else:
        args.prompts = args.prompts or DEFAULT_PROMPTS
        args.output_dir = args.output_dir or DEFAULT_OUTPUT
        entries = load_entries(args.prompts)
        if args.all:
            selected_entries = entries
            if args.seed is not None:
                raise ValueError("--seed override is only supported with --opportunity-id.")
        else:
            selected_entries = [e for e in entries if e["opportunity_id"] == args.opportunity_id]
            if not selected_entries:
                raise KeyError(f"Opportunity not found in prompt file: {args.opportunity_id}")
        print(
            "WARNING: research/baseline mode; this run is not bound to a factual-review approval. "
            "Do not use it to publish EventLink opportunity imagery."
        )

    import torch

    pipe, dtype_name = build_pipeline(torch, args.revision)
    try:
        records = [
            generate_one(torch=torch, pipe=pipe, dtype_name=dtype_name, entry=e, args=args)
            for e in selected_entries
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

    if approved_artifact_dir is not None:
        manifest_path = approved_artifact_dir / "manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        image_records = []
        for record in records:
            image_path = Path(record["output_path"]).resolve()
            metadata_path = image_path.with_suffix(".json")
            image_records.append({
                "path": str(image_path),
                "sha256": hashlib.sha256(image_path.read_bytes()).hexdigest(),
                "metadata_path": str(metadata_path),
                "metadata_sha256": hashlib.sha256(metadata_path.read_bytes()).hexdigest(),
            })
        manifest["status"] = "image_generated"
        manifest["stages"]["image_generation"] = "completed"
        manifest["image_generation"] = {
            "model_id": MODEL_ID,
            "approval_sha256": args.factual_review_sha256,
            "output_dir": str(args.output_dir.resolve()),
            "images": image_records,
        }
        manifest_path.write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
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
