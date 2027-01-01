#!/usr/bin/env python3
"""Record a human post-generation review for an approved EventLink image."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from text2image.pipeline.image_review import record_image_review  # noqa: E402


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Record separate factual-fidelity and visual-quality ratings for a generated image. "
            "The review is bound to the image, metadata, source, plan and approved prompt."
        )
    )
    parser.add_argument("--artifact-dir", type=Path, required=True)
    parser.add_argument("--reviewer", required=True, help="Name or role of the human reviewer.")
    parser.add_argument(
        "--factual-fidelity",
        choices=("pass", "partial", "fail"),
        required=True,
        help="Does the rendered image preserve the opportunity facts without inventing any?",
    )
    parser.add_argument(
        "--factual-notes",
        required=True,
        help="Explain the factual-fidelity rating and mention unsupported or missing details.",
    )
    parser.add_argument(
        "--visual-quality",
        choices=("pass", "partial", "fail"),
        required=True,
        help="Rate clarity, composition, anatomy, artifacts and practical usability.",
    )
    parser.add_argument(
        "--visual-notes",
        required=True,
        help="Explain the visual-quality rating and note defects or required corrections.",
    )
    parser.add_argument(
        "--visual-checks-json",
        type=Path,
        required=True,
        help="JSON file containing all mandatory art-direction checks as booleans.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        visual_checks = json.loads(args.visual_checks_json.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError("visual_checks_json_missing_or_invalid") from exc
    review = record_image_review(
        args.artifact_dir,
        reviewer=args.reviewer,
        factual_fidelity=args.factual_fidelity,
        factual_notes=args.factual_notes,
        visual_quality=args.visual_quality,
        visual_notes=args.visual_notes,
        visual_checks=visual_checks,
    )
    print(json.dumps(review, ensure_ascii=False, indent=2))
    print(f"Image review decision: {review['decision']}")
    print(f"Artifact directory: {args.artifact_dir.expanduser().resolve()}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise
