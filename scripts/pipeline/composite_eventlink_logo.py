#!/usr/bin/env python3
"""Add the official EventLink logo to an approved generated image."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from text2image.composition.branding import (  # noqa: E402
    compose_approved_artifact_logo,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Compose a supplied official EventLink logo onto the approved pipeline image. "
            "The raw generated image remains unchanged."
        )
    )
    parser.add_argument("--artifact-dir", type=Path, required=True)
    parser.add_argument(
        "--logo",
        type=Path,
        required=True,
        help="Path to the official EventLink logo asset supplied by the project.",
    )
    parser.add_argument(
        "--position",
        choices=("bottom-left", "bottom-right"),
        default="bottom-right",
    )
    parser.add_argument("--max-width-ratio", type=float, default=0.16)
    parser.add_argument("--max-height-ratio", type=float, default=0.14)
    parser.add_argument("--margin-ratio", type=float, default=0.035)
    parser.add_argument("--opacity", type=float, default=1.0)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    record = compose_approved_artifact_logo(
        args.artifact_dir,
        args.logo,
        position=args.position,
        max_width_ratio=args.max_width_ratio,
        max_height_ratio=args.max_height_ratio,
        margin_ratio=args.margin_ratio,
        opacity=args.opacity,
    )
    print(json.dumps(record, ensure_ascii=False, indent=2))
    print("EventLink logo composition: completed")
    print(f"Artifact directory: {args.artifact_dir.expanduser().resolve()}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise
