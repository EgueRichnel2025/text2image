#!/usr/bin/env python3
"""Build a local gallery and CSV review sheet for legacy visual references."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from text2image.evaluation.visual_gallery import (  # noqa: E402
    build_visual_review_gallery,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Build a static gallery for historical Text2Image reference images. "
            "Every item must remain explicitly marked as reference-only and unapproved."
        )
    )
    parser.add_argument(
        "--manifest",
        type=Path,
        default=ROOT / "data/reviews/visual_reference_gallery_v0.1.json",
    )
    parser.add_argument(
        "--output-html",
        type=Path,
        default=ROOT / "artifacts/visual_examples/legacy_visual_review_gallery.html",
    )
    parser.add_argument(
        "--output-csv",
        type=Path,
        default=ROOT / "benchmark/visual_reference_reviews_v0.1.csv",
    )
    parser.add_argument(
        "--repo-root",
        type=Path,
        default=ROOT,
        help="Repository root against which manifest image paths are resolved.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    result = build_visual_review_gallery(
        args.manifest,
        repo_root=args.repo_root,
        output_html=args.output_html,
        output_csv=args.output_csv,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise
