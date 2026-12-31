#!/usr/bin/env python3
"""Render a deterministic EventLink opportunity-poster preview from JSON source."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from text2image.composition.opportunity_poster import render_opportunity_poster


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--source-json",
        required=True,
        type=Path,
        help="JSON file containing one record or an opportunities array",
    )
    parser.add_argument(
        "--opportunity-id",
        help="Required when the JSON contains multiple opportunities",
    )
    parser.add_argument("--output", required=True, type=Path, help="PNG output path")
    parser.add_argument(
        "--artwork",
        type=Path,
        help="Optional text-free generated visual used as the poster artwork panel",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Replace an existing PNG and its sidecar files",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    payload = json.loads(args.source_json.read_text(encoding="utf-8"))
    if isinstance(payload, dict) and isinstance(payload.get("opportunities"), list):
        entries = payload["opportunities"]
    elif isinstance(payload, list):
        entries = payload
    elif isinstance(payload, dict):
        entries = [payload]
    else:
        raise SystemExit("source_json_must_contain_an_object_or_list")
    if args.opportunity_id:
        entries = [
            entry for entry in entries
            if isinstance(entry, dict)
            and entry.get("opportunity_id") == args.opportunity_id
        ]
    if len(entries) != 1 or not isinstance(entries[0], dict):
        raise SystemExit("exactly_one_opportunity_record_must_be_selected")
    metadata = render_opportunity_poster(
        entries[0],
        args.output,
        preview_only=True,
        artwork_path=args.artwork,
        overwrite=args.overwrite,
    )
    print(json.dumps(metadata, ensure_ascii=False, indent=2))
    print(f"POSTER PREVIEW: {args.output.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
