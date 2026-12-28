#!/usr/bin/env python3
"""Record an explicit factual-review decision for one generated visual plan."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from text2image.pipeline.review import record_factual_review  # noqa: E402


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Record a factual-review approval or rejection bound to pipeline hashes."
    )
    parser.add_argument("--artifact-dir", type=Path, required=True)
    parser.add_argument("--decision", choices=("approved", "rejected"), required=True)
    parser.add_argument("--reviewer", required=True, help="Name or role of the human reviewer.")
    parser.add_argument("--notes", default="", help="Review summary and unresolved points.")
    parser.add_argument(
        "--evidence",
        action="append",
        default=[],
        help="Source URL or evidence reference; repeat for multiple sources.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    review = record_factual_review(
        args.artifact_dir,
        decision=args.decision,
        reviewer=args.reviewer,
        notes=args.notes,
        evidence_references=args.evidence,
    )
    print(json.dumps(review, ensure_ascii=False, indent=2))
    print(f"Decision recorded: {review['decision']}")
    print(f"Artifact directory: {args.artifact_dir.expanduser().resolve()}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise
