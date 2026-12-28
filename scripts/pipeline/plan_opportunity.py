#!/usr/bin/env python3
"""Run Qwen visual planning for one EventLink opportunity on a CUDA GPU."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "src"))

from text2image.pipeline import (  # noqa: E402
    PipelineExecutionError,
    load_opportunity_record,
    plan_opportunity,
)
from text2image.planner.inference import load_visual_planner  # noqa: E402


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create a source-grounded visual plan and Z-Image-Turbo prompt."
    )
    parser.add_argument("--opportunity-id", required=True, help="Example: TI-OPP-001")
    parser.add_argument(
        "--dataset",
        type=Path,
        default=REPO_ROOT / "data/benchmark/opportunities_pilot_v0.1.json",
    )
    parser.add_argument(
        "--adapter-dir",
        type=Path,
        default=REPO_ROOT / "models/visual_planner/v0.2.1/adapter",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=REPO_ROOT / "outputs/pipeline",
    )
    parser.add_argument("--model-id", default="Qwen/Qwen3-1.7B")
    parser.add_argument("--max-new-tokens", type=int, default=1200)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.max_new_tokens <= 0:
        raise ValueError("--max-new-tokens must be positive.")

    source = load_opportunity_record(args.dataset, args.opportunity_id)
    planner = load_visual_planner(
        args.adapter_dir,
        model_id=args.model_id,
        require_cuda=True,
    )
    result = plan_opportunity(
        source,
        planner,
        output_dir=args.output_dir,
        max_new_tokens=args.max_new_tokens,
    )

    print(f"Opportunity : {result.opportunity_id}")
    print(f"Status      : {result.manifest['status']}")
    print(f"Artifacts   : {result.artifact_dir}")
    print(f"Prompt file : {result.artifact_dir / 'z_image_prompts.json'}")
    print("Next step   : factual review, then Z-Image-Turbo generation.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except PipelineExecutionError as exc:
        print(f"PIPELINE BLOCKED: {exc}", file=sys.stderr)
        raise SystemExit(2)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise
