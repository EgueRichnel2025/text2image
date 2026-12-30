#!/usr/bin/env python3
"""Add the approved EventLink app-icon signature to an approved generated image."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from text2image.composition.branding import (  # noqa: E402
    DEFAULT_EVENTLINK_APP_ICON,
    compose_approved_artifact_logo,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Compose the approved EventLink brand signature onto the approved pipeline image. "
            "The raw generated image remains unchanged."
        )
    )
    parser.add_argument("--artifact-dir", type=Path, required=True)
    parser.add_argument(
        "--logo",
        type=Path,
        default=None,
        help=f"Optional override; defaults to the approved EventLink app icon at {DEFAULT_EVENTLINK_APP_ICON}.",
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
    print("EventLink brand signature composition: completed")
    print(f"Artifact directory: {args.artifact_dir.expanduser().resolve()}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise
