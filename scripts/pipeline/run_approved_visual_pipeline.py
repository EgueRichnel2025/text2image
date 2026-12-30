#!/usr/bin/env python3
"""Run Z-Image generation and approved EventLink brand-signature composition."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from text2image.composition.branding import DEFAULT_EVENTLINK_APP_ICON  # noqa: E402
from text2image.pipeline.approved_visual_run import (  # noqa: E402
    preflight_approved_visual_run,
    run_approved_visual_pipeline,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Generate one factually approved EventLink visual, compose its approved brand "
            "signature, and stop for mandatory human image review."
        )
    )
    parser.add_argument("--artifact-dir", type=Path, required=True)
    parser.add_argument(
        "--logo",
        type=Path,
        default=None,
        help=(
            "Optional brand asset override. By default, use the approved EventLink "
            f"application icon: {DEFAULT_EVENTLINK_APP_ICON}"
        ),
    )
    parser.add_argument(
        "--position",
        choices=("bottom-left", "bottom-right"),
        default="bottom-right",
    )
    parser.add_argument("--max-width-ratio", type=float, default=0.085)
    parser.add_argument("--max-height-ratio", type=float, default=0.10)
    parser.add_argument("--margin-ratio", type=float, default=0.03)
    parser.add_argument("--opacity", type=float, default=1.0)
    parser.add_argument("--width", type=int, default=1024)
    parser.add_argument("--height", type=int, default=576)
    parser.add_argument("--seed", type=int)
    parser.add_argument("--revision", help="Optional pinned Hugging Face model revision.")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument(
        "--preflight-only",
        action="store_true",
        help="Validate approval, logo and runtime prerequisites without loading the GPU model.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.preflight_only:
        result = preflight_approved_visual_run(
            args.artifact_dir,
            args.logo,
            width=args.width,
            height=args.height,
            position=args.position,
            max_width_ratio=args.max_width_ratio,
            max_height_ratio=args.max_height_ratio,
            margin_ratio=args.margin_ratio,
            opacity=args.opacity,
        )
        print(json.dumps({"status": "preflight_passed", **result}, ensure_ascii=False, indent=2))
        return 0

    result = run_approved_visual_pipeline(
        args.artifact_dir,
        args.logo,
        position=args.position,
        max_width_ratio=args.max_width_ratio,
        max_height_ratio=args.max_height_ratio,
        margin_ratio=args.margin_ratio,
        opacity=args.opacity,
        width=args.width,
        height=args.height,
        seed=args.seed,
        revision=args.revision,
        output_dir=args.output_dir,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))
    print(f"Visual pipeline status: {result['status']}")
    return 0 if result["status"] == "pending_human_image_review" else 2


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise
