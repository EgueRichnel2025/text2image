"""Audit saved Text2Image planner artifacts without loading a model or GPU."""
from __future__ import annotations

import argparse
import json
import zipfile
from pathlib import Path, PurePosixPath
from typing import Any

from text2image.planner.contracts import validate_visual_plan
from text2image.planner.output_recovery import recover_planner_output
from text2image.planner.semantic_validation import validate_visual_plan_semantics


def _json_from_zip(archive: zipfile.ZipFile, name: str) -> Any:
    try:
        return json.loads(archive.read(name).decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"Invalid JSON in archive member {name}: {exc}") from exc


def _audit_response(name: str, raw: str, source: dict[str, Any]) -> dict[str, Any]:
    recovered = recover_planner_output(raw)
    if recovered is None:
        return {
            "response_file": name,
            "structural_status": "failed",
            "structural_errors": validate_visual_plan(raw),
            "recovery_strategy": None,
            "semantic_status": "not_run",
            "semantic_issues": [],
            "normalized_plan": None,
        }

    plan = json.loads(recovered.json_text)
    structural_errors = validate_visual_plan(plan)
    semantic_issues = validate_visual_plan_semantics(plan, source=source)
    semantic_errors = [issue for issue in semantic_issues if issue.get("severity") == "error"]
    semantic_warnings = [issue for issue in semantic_issues if issue.get("severity") == "warning"]
    return {
        "response_file": name,
        "structural_status": "passed" if not structural_errors else "failed",
        "structural_errors": structural_errors,
        "recovery_strategy": recovered.strategy,
        "candidate_count": recovered.candidate_count,
        "selected_positions": list(recovered.selected_positions),
        "semantic_status": (
            "failed" if semantic_errors else
            "passed_with_warnings" if semantic_warnings else "passed"
        ),
        "semantic_issues": semantic_issues,
        "normalized_plan": plan,
    }


def audit_archive(archive_path: str | Path, output_path: str | Path | None = None) -> dict[str, Any]:
    """Audit raw and repaired outputs independently; never combines attempts."""
    archive_path = Path(archive_path)
    if not archive_path.is_file():
        raise FileNotFoundError(archive_path)

    opportunities: list[dict[str, Any]] = []
    with zipfile.ZipFile(archive_path) as archive:
        bad_member = archive.testzip()
        if bad_member:
            raise ValueError(f"Corrupt ZIP member: {bad_member}")
        members = set(archive.namelist())
        manifest_paths = sorted(
            name for name in members
            if name.endswith("/manifest.json") and "/pipeline/" in name
        )
        for manifest_path in manifest_paths:
            parent = str(PurePosixPath(manifest_path).parent)
            direct_files = {
                str(PurePosixPath(name).relative_to(parent)): name
                for name in members
                if str(PurePosixPath(name).parent) == parent
            }
            source_path = direct_files.get("source.json")
            if not source_path:
                opportunities.append({
                    "manifest": manifest_path,
                    "audit_status": "incomplete_missing_source",
                    "responses": [],
                })
                continue

            manifest = _json_from_zip(archive, manifest_path)
            source = _json_from_zip(archive, source_path)
            response_paths = sorted(
                (relative, full) for relative, full in direct_files.items()
                if relative == "planner_output_raw.txt"
                or (relative.startswith("planner_output_repair_") and relative.endswith(".txt"))
                or (relative.startswith("planner_output_semantic_repair_") and relative.endswith(".txt"))
            )
            response_results = []
            for relative, full in response_paths:
                raw = archive.read(full).decode("utf-8", errors="replace")
                response_results.append(_audit_response(relative, raw, source))

            # Rank for diagnosis only. Never auto-promote an audited candidate
            # into the production pipeline or label it factually approved.
            ranked = sorted(
                response_results,
                key=lambda item: (
                    item["structural_status"] != "passed",
                    item["semantic_status"] == "failed",
                    sum(issue.get("severity") == "error" for issue in item["semantic_issues"]),
                    item["response_file"] != "planner_output_raw.txt",
                    item["response_file"],
                ),
            )
            best = ranked[0] if ranked else None
            opportunities.append({
                "opportunity_id": manifest.get("opportunity_id") or PurePosixPath(parent).parts[-1],
                "original_manifest_status": manifest.get("status"),
                "original_validation_errors": manifest.get("validation_errors", []),
                "responses": response_results,
                "best_candidate_file": best["response_file"] if best else None,
                "best_candidate_structural_status": best["structural_status"] if best else "no_response",
                "best_candidate_semantic_status": best["semantic_status"] if best else "not_run",
                "best_candidate_plan": best["normalized_plan"] if best else None,
            })

    report = {
        "project": "Text2Image",
        "audit_mode": "offline_no_model_no_gpu",
        "archive": archive_path.name,
        "opportunity_count": len(opportunities),
        "opportunities": opportunities,
        "important_note": (
            "Structural and deterministic semantic checks do not establish factual accuracy. "
            "Human review against the original source remains mandatory before image generation."
        ),
    }
    if output_path is not None:
        destination = Path(output_path)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit Text2Image Kaggle artifacts without GPU or model inference.")
    parser.add_argument("archive", help="Path to the Kaggle artifacts ZIP")
    parser.add_argument("--output", default="outputs/offline_audit_v0_6.json")
    args = parser.parse_args()
    report = audit_archive(args.archive, args.output)
    print(f"Mode: {report['audit_mode']}")
    print(f"Opportunities: {report['opportunity_count']}")
    for item in report["opportunities"]:
        print(
            f"{item['opportunity_id']}: structural={item['best_candidate_structural_status']} "
            f"semantic={item['best_candidate_semantic_status']} candidate={item['best_candidate_file']}"
        )
    print(f"Report: {args.output}")


if __name__ == "__main__":
    main()
