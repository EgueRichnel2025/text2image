"""First executable Text2Image pipeline slice: source -> planner -> validated prompt."""
from __future__ import annotations

import hashlib
import json
import os
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Protocol

from text2image.planner.contracts import validate_visual_plan
from text2image.planner.semantic_validation import validate_visual_plan_semantics
from text2image.planner.output_recovery import (
    normalize_visual_plan_schema_shapes,
    recover_planner_candidate,
)

from .source import build_planner_input, normalize_opportunity


class PlannerRuntime(Protocol):
    """Minimal interface required from the GPU-backed planner runtime."""

    def generate_raw(self, user_input: str, **generation_kwargs: Any) -> str: ...


class PipelineExecutionError(RuntimeError):
    """A failed stage with a durable artifact directory for debugging."""

    def __init__(self, message: str, artifact_dir: Path):
        super().__init__(f"{message}. Artifacts: {artifact_dir}")
        self.artifact_dir = artifact_dir


@dataclass(frozen=True)
class PlanningResult:
    opportunity_id: str
    artifact_dir: Path
    visual_plan: dict[str, Any]
    manifest: dict[str, Any]


def _sha256_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def _write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(content, encoding="utf-8")
    os.replace(temporary, path)


def _write_json(path: Path, payload: Any) -> None:
    _write_text(path, json.dumps(payload, ensure_ascii=False, indent=2) + "\n")


def _new_run_id() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")


def plan_opportunity(
    opportunity_record: dict[str, Any],
    planner: PlannerRuntime,
    *,
    output_dir: str | Path = "outputs/pipeline",
    max_new_tokens: int = 1600,
    max_repair_attempts: int = 2,
    max_semantic_repair_attempts: int = 2,
    run_id: str | None = None,
) -> PlanningResult:
    """Generate and persist a structured visual plan for one source opportunity.

    Structural and deterministic semantic validation are automated. Structural
    and semantic failures block prompt export. A semantic failure may receive up
    to two targeted corrections; every candidate is recovered conservatively,
    normalized only through explicitly lossless schema rules, and revalidated by
    both gates. Remaining warnings are persisted; factual review remains pending.
    """
    if max_new_tokens <= 0:
        raise ValueError('max_new_tokens must be positive')
    if max_repair_attempts < 0 or max_repair_attempts > 2:
        raise ValueError("max_repair_attempts must be between 0 and 2")
    if max_semantic_repair_attempts < 0 or max_semantic_repair_attempts > 2:
        raise ValueError("max_semantic_repair_attempts must be between 0 and 2")
    source = normalize_opportunity(opportunity_record)
    planner_input = build_planner_input(source)
    safe_id = re.sub(r"[^A-Za-z0-9_-]", "_", source["opportunity_id"])
    run_id = run_id or _new_run_id()
    if not re.fullmatch(r"[A-Za-z0-9_-]+", run_id):
        raise ValueError("run_id_must_contain_only_letters_digits_dash_or_underscore")

    artifact_dir = Path(output_dir).expanduser().resolve() / safe_id / run_id
    artifact_dir.mkdir(parents=True, exist_ok=False)

    source_json = json.dumps(source, ensure_ascii=False, indent=2) + "\n"
    _write_text(artifact_dir / "source.json", source_json)
    _write_text(artifact_dir / "planner_input.txt", planner_input + "\n")

    manifest: dict[str, Any] = {
        "pipeline_version": "0.3.0",
        "opportunity_id": source["opportunity_id"],
        "run_id": run_id,
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "status": "running",
        "source_sha256": _sha256_text(source_json),
        "planner_input_sha256": _sha256_text(planner_input),
        "planner": {
            "model_id": getattr(planner, "model_id", None),
            "adapter_dir": str(getattr(planner, "adapter_dir", "")) or None,
        },
        "stages": {
            "source_ingestion": "completed",
            "visual_planning": "running",
            "structural_validation": "not_started",
            "semantic_validation": "not_started",
            "factual_review": "not_started",
            "image_generation": "not_started",
        },
        "factual_review_required": True,
    }
    _write_json(artifact_dir / "manifest.json", manifest)

    try:
        raw_output = planner.generate_raw(
            planner_input,
            max_new_tokens=max_new_tokens,
        )
    except Exception as exc:
        manifest["status"] = "failed_visual_planning"
        manifest["stages"]["visual_planning"] = "failed"
        manifest["error"] = {"type": type(exc).__name__, "message": str(exc)}
        _write_json(artifact_dir / "manifest.json", manifest)
        raise PipelineExecutionError("visual_planning_failed", artifact_dir) from exc

    if not isinstance(raw_output, str):
        raw_output = str(raw_output)
    _write_text(artifact_dir / "planner_output_raw.txt", raw_output + "\n")
    manifest["stages"]["visual_planning"] = "completed"
    manifest["stages"]["structural_validation"] = "running"

    # Never mutate the original planner output. If the contract fails, ask the
    # same runtime for a bounded repair response and validate that response
    # independently. Raw and repaired attempts are retained for auditability.
    accepted_output = raw_output
    deterministic_recovery = recover_planner_candidate(raw_output)
    initial_normalizations: list[str] = []
    if deterministic_recovery is not None:
        normalized = normalize_visual_plan_schema_shapes(deterministic_recovery.json_text)
        accepted_output = normalized.json_text
        initial_normalizations = list(normalized.normalizations)
        manifest["output_recovery"] = {
            "status": "recovered",
            "strategy": deterministic_recovery.strategy,
            "candidate_count": deterministic_recovery.candidate_count,
            "selected_positions": list(deterministic_recovery.selected_positions),
            "model_called": False,
        }
        if initial_normalizations:
            manifest["output_recovery"]["schema_normalizations"] = initial_normalizations
        _write_text(artifact_dir / "planner_output_normalized.json", accepted_output + "\n")
    else:
        manifest["output_recovery"] = {
            "status": "not_recoverable_without_changing_content",
            "strategy": None,
            "candidate_count": 0,
            "selected_positions": [],
            "model_called": False,
        }
    errors = validate_visual_plan(accepted_output)
    recovery_attempts: list[dict[str, Any]] = []
    repair_method = getattr(planner, "repair_raw", None)
    if errors and callable(repair_method):
        for attempt_number in range(1, max_repair_attempts + 1):
            attempt_record: dict[str, Any] = {
                "attempt": attempt_number,
                "input_validation_errors": errors,
            }
            try:
                repaired_output = repair_method(
                    planner_input,
                    accepted_output,
                    errors,
                    max_new_tokens=max(max_new_tokens, 2200),
                )
                if not isinstance(repaired_output, str):
                    repaired_output = str(repaired_output)
                _write_text(
                    artifact_dir / f"planner_output_repair_{attempt_number}.txt",
                    repaired_output + "\n",
                )
                repaired_recovery = recover_planner_candidate(repaired_output)
                if repaired_recovery is not None:
                    normalized_repair = normalize_visual_plan_schema_shapes(repaired_recovery.json_text)
                    repaired_candidate_output = normalized_repair.json_text
                    attempt_record["output_recovery"] = {
                        "status": "recovered",
                        "strategy": repaired_recovery.strategy,
                        "candidate_count": repaired_recovery.candidate_count,
                        "selected_positions": list(repaired_recovery.selected_positions),
                    }
                    if normalized_repair.normalizations:
                        attempt_record["schema_normalizations"] = list(normalized_repair.normalizations)
                    _write_text(
                        artifact_dir / f"planner_output_repair_{attempt_number}_normalized.json",
                        repaired_candidate_output + "\n",
                    )
                else:
                    repaired_candidate_output = repaired_output
                    attempt_record["output_recovery"] = {
                        "status": "not_recoverable_without_changing_content",
                        "strategy": None,
                        "candidate_count": 0,
                        "selected_positions": [],
                    }
                repaired_errors = validate_visual_plan(repaired_candidate_output)
                attempt_record["output_validation_errors"] = repaired_errors
                attempt_record["output_sha256"] = _sha256_text(repaired_output)
                if not repaired_errors:
                    accepted_output = repaired_candidate_output
                    errors = []
                    attempt_record["accepted"] = True
                    recovery_attempts.append(attempt_record)
                    break
                accepted_output = repaired_candidate_output
                errors = repaired_errors
            except Exception as exc:
                attempt_record["repair_exception"] = {
                    "type": type(exc).__name__,
                    "message": str(exc),
                }
            recovery_attempts.append(attempt_record)

    manifest["structural_recovery"] = {
        "max_repair_attempts": max_repair_attempts,
        "attempts": recovery_attempts,
        "recovered": not errors and bool(recovery_attempts),
    }
    if errors:
        manifest["status"] = "blocked_invalid_planner_output"
        manifest["stages"]["structural_validation"] = "failed"
        manifest["validation_errors"] = errors
        _write_json(artifact_dir / "manifest.json", manifest)
        raise PipelineExecutionError(
            "planner_output_did_not_satisfy_visual_plan_contract",
            artifact_dir,
        )

    if accepted_output != raw_output:
        _write_text(artifact_dir / "planner_output_accepted.txt", accepted_output + "\n")

    # Structural validation has succeeded independently of the semantic gate.
    # Persist this state before semantic validation so a semantic block does not
    # leave the structural stage incorrectly marked as still running.
    manifest["stages"]["structural_validation"] = "passed"
    _write_json(artifact_dir / "manifest.json", manifest)

    visual_plan = json.loads(accepted_output)
    _write_json(artifact_dir / "visual_plan_candidate.json", visual_plan)
    manifest["stages"]["semantic_validation"] = "running"
    _write_json(artifact_dir / "manifest.json", manifest)

    semantic_issues = validate_visual_plan_semantics(visual_plan, source=source)
    semantic_errors = [issue for issue in semantic_issues if issue["severity"] == "error"]
    semantic_repair_attempts: list[dict[str, Any]] = []
    semantic_repair_method = getattr(planner, "repair_raw", None)
    semantic_candidate_output = accepted_output

    # Semantic correction is separate from structural recovery. It may run up
    # to two focused passes. Each response is conservatively recovered, then
    # receives only the explicitly safe palette-shape normalization, before
    # the full structural and semantic gates are rerun.
    if semantic_errors and callable(semantic_repair_method):
        pending_structural_errors: list[str] = []
        for attempt_number in range(1, max_semantic_repair_attempts + 1):
            error_lines = [
                f"{issue['code']}: {issue['message']} (fields: {', '.join(issue['fields'])})"
                for issue in semantic_errors
            ]
            error_lines.extend(
                f"STRUCTURAL CONTRACT: {error}" for error in pending_structural_errors
            )
            attempt_record: dict[str, Any] = {
                "attempt": attempt_number,
                "input_semantic_errors": error_lines,
            }
            try:
                repaired_output = semantic_repair_method(
                    planner_input,
                    semantic_candidate_output,
                    error_lines,
                    max_new_tokens=max(max_new_tokens, 2200),
                )
                if not isinstance(repaired_output, str):
                    repaired_output = str(repaired_output)
                repair_path = artifact_dir / f"planner_output_semantic_repair_{attempt_number}.txt"
                _write_text(repair_path, repaired_output + "\n")
                attempt_record["output_sha256"] = _sha256_text(repaired_output)

                repaired_recovery = recover_planner_candidate(repaired_output)
                if repaired_recovery is not None:
                    normalized = normalize_visual_plan_schema_shapes(repaired_recovery.json_text)
                    repaired_candidate_output = normalized.json_text
                    attempt_record["output_recovery"] = {
                        "status": "recovered",
                        "strategy": repaired_recovery.strategy,
                        "candidate_count": repaired_recovery.candidate_count,
                        "selected_positions": list(repaired_recovery.selected_positions),
                    }
                    if normalized.normalizations:
                        attempt_record["schema_normalizations"] = list(normalized.normalizations)
                    _write_text(
                        artifact_dir / f"planner_output_semantic_repair_{attempt_number}_normalized.json",
                        repaired_candidate_output + "\n",
                    )
                else:
                    repaired_candidate_output = repaired_output
                    attempt_record["output_recovery"] = {
                        "status": "not_recoverable_without_changing_content",
                        "strategy": None,
                        "candidate_count": 0,
                        "selected_positions": [],
                    }

                # Feed the latest candidate into the next pass even when it is
                # still structurally invalid, together with exact type errors.
                semantic_candidate_output = repaired_candidate_output
                structural_errors = validate_visual_plan(repaired_candidate_output)
                attempt_record["structural_validation_errors"] = structural_errors
                if structural_errors:
                    attempt_record["accepted"] = False
                    pending_structural_errors = structural_errors
                    semantic_repair_attempts.append(attempt_record)
                    continue

                pending_structural_errors = []
                repaired_plan = json.loads(repaired_candidate_output)
                repaired_plan_path = artifact_dir / f"visual_plan_candidate_semantic_repair_{attempt_number}.json"
                _write_json(repaired_plan_path, repaired_plan)
                repaired_issues = validate_visual_plan_semantics(repaired_plan, source=source)
                repaired_errors = [
                    issue for issue in repaired_issues if issue["severity"] == "error"
                ]
                attempt_record["output_semantic_issues"] = repaired_issues
                attempt_record["accepted"] = not repaired_errors
                semantic_repair_attempts.append(attempt_record)

                semantic_candidate_output = repaired_candidate_output
                visual_plan = repaired_plan
                semantic_issues = repaired_issues
                semantic_errors = repaired_errors
                if not semantic_errors:
                    # Accept the normalized, validated candidate—not the raw
                    # model text that may contain wrappers or a coerced palette.
                    accepted_output = repaired_candidate_output
                    _write_text(
                        artifact_dir / "planner_output_semantically_accepted.txt",
                        accepted_output + "\n",
                    )
                    break
            except Exception as exc:
                attempt_record["repair_exception"] = {
                    "type": type(exc).__name__,
                    "message": str(exc),
                }
                attempt_record["accepted"] = False
                semantic_repair_attempts.append(attempt_record)

    semantic_warnings = [issue for issue in semantic_issues if issue["severity"] == "warning"]
    semantic_status = "failed" if semantic_errors else (
        "passed_with_warnings" if semantic_warnings else "passed"
    )
    semantic_recovery = {
        "max_attempts": max_semantic_repair_attempts,
        "attempts": semantic_repair_attempts,
        "recovered": bool(semantic_repair_attempts) and not semantic_errors,
        "final_structural_validation_errors": pending_structural_errors if semantic_repair_attempts else [],
    }
    _write_json(
        artifact_dir / "semantic_validation.json",
        {
            "status": semantic_status,
            "issues": semantic_issues,
            "recovery": semantic_recovery,
        },
    )
    manifest["semantic_recovery"] = semantic_recovery
    manifest["stages"]["semantic_validation"] = semantic_status
    manifest["semantic_validation_issues"] = semantic_issues
    if semantic_errors:
        manifest["status"] = "blocked_semantic_validation"
        _write_json(artifact_dir / "manifest.json", manifest)
        raise PipelineExecutionError(
            "planner_output_failed_semantic_validation",
            artifact_dir,
        )

    _write_json(artifact_dir / "visual_plan.json", visual_plan)
    _write_text(artifact_dir / "generation_prompt.txt", visual_plan["generation_prompt"] + "\n")
    _write_json(
        artifact_dir / "z_image_prompts.json",
        {
            "prompts": [
                {
                    "opportunity_id": source["opportunity_id"],
                    "z_image_turbo_prompt": visual_plan["generation_prompt"],
                }
            ]
        },
    )

    manifest["status"] = "ready_for_factual_review"
    manifest["stages"]["structural_validation"] = "passed"
    manifest["stages"]["factual_review"] = "pending"
    manifest["stages"]["image_generation"] = "ready_after_factual_review"
    manifest["visual_plan_sha256"] = _sha256_text(
        json.dumps(visual_plan, ensure_ascii=False, sort_keys=True)
    )
    _write_json(artifact_dir / "manifest.json", manifest)

    return PlanningResult(
        opportunity_id=source["opportunity_id"],
        artifact_dir=artifact_dir,
        visual_plan=visual_plan,
        manifest=manifest,
    )
