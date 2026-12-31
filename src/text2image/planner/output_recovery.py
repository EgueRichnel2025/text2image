"""Conservative, deterministic recovery for malformed planner JSON output.

This module does not call a model, infer missing facts, or rewrite plan values.
It only extracts a JSON object emitted inside wrappers/trailing text, or merges
separate top-level fragments when their keys are disjoint and the result passes
the full visual-plan contract.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from itertools import product
from typing import Any

from .contracts import TOP_LEVEL_KEYS, validate_visual_plan


@dataclass(frozen=True)
class OutputRecoveryResult:
    """A structurally valid JSON plan recovered from a raw model response."""

    json_text: str
    strategy: str
    candidate_count: int
    selected_positions: tuple[int, ...]
    normalizations: tuple[str, ...] = ()


@dataclass(frozen=True)
class _Candidate:
    position: int
    end: int
    value: dict[str, Any]


def _extract_candidates(raw_output: str) -> list[_Candidate]:
    decoder = json.JSONDecoder()
    candidates: list[_Candidate] = []
    seen: set[tuple[int, int]] = set()

    # Scanning each opening brace tolerates prose, Markdown fences, and several
    # adjacent JSON objects while still asking json.JSONDecoder to parse them.
    for position, character in enumerate(raw_output):
        if character != "{":
            continue
        try:
            value, end = decoder.raw_decode(raw_output, position)
        except json.JSONDecodeError:
            continue
        if not isinstance(value, dict) or not value:
            continue
        keys = set(value)
        if not keys.issubset(TOP_LEVEL_KEYS):
            continue
        marker = (position, end)
        if marker in seen:
            continue
        seen.add(marker)
        candidates.append(_Candidate(position, end, value))
        if len(candidates) >= 64:
            break
    return candidates


def recover_planner_output(raw_output: str) -> OutputRecoveryResult | None:
    """Recover a contract-valid plan without model inference or semantic edits.

    A complete valid JSON object is preferred. Otherwise, the function tries
    combinations of disjoint top-level fragments (visual_brief,
    generation_prompt, rendering_constraints). Conflicting or incomplete
    fragments are never guessed or silently reconciled.
    """
    if not isinstance(raw_output, str) or not raw_output.strip():
        return None

    candidates = _extract_candidates(raw_output)
    if not candidates:
        return None

    for candidate in candidates:
        if not validate_visual_plan(candidate.value):
            prefix = raw_output[:candidate.position]
            suffix = raw_output[candidate.end :]
            wrapped = bool(prefix.strip()) or "```" in prefix
            trailing = bool(suffix.strip())
            if wrapped and trailing:
                strategy = "extracted_wrapped_object_with_trailing_content"
            elif wrapped:
                strategy = "extracted_wrapped_object"
            elif trailing:
                strategy = "extracted_object_with_trailing_content"
            else:
                strategy = "extracted_complete_object"
            return OutputRecoveryResult(
                json_text=json.dumps(candidate.value, ensure_ascii=False, indent=2),
                strategy=strategy,
                candidate_count=len(candidates),
                selected_positions=(candidate.position,),
            )

    # Keep the earliest few alternatives for each contract key. The search is
    # bounded (at most 8^3 combinations) and does not merge duplicate keys.
    choices: dict[str, list[_Candidate]] = {
        key: [candidate for candidate in candidates if key in candidate.value][:8]
        for key in sorted(TOP_LEVEL_KEYS)
    }
    if any(not choices[key] for key in TOP_LEVEL_KEYS):
        return None

    # Never select one version when the same root key has conflicting values.
    for key in sorted(TOP_LEVEL_KEYS):
        distinct_values: list[Any] = []
        for candidate in choices[key]:
            value = candidate.value[key]
            if not any(value == existing for existing in distinct_values):
                distinct_values.append(value)
        if len(distinct_values) > 1:
            return None

    for selected in product(*(choices[key] for key in sorted(TOP_LEVEL_KEYS))):
        selected_by_key = dict(zip(sorted(TOP_LEVEL_KEYS), selected, strict=True))
        if len({candidate.position for candidate in selected}) < len(TOP_LEVEL_KEYS):
            # One object may carry multiple root keys; it is still valid to use
            # it once, provided no selected fragment overlaps another key.
            pass
        merged: dict[str, Any] = {}
        conflict = False
        for candidate in selected:
            for key, value in candidate.value.items():
                if key in merged and merged[key] != value:
                    conflict = True
                    break
                merged[key] = value
            if conflict:
                break
        if conflict or set(merged) != TOP_LEVEL_KEYS:
            continue
        if validate_visual_plan(merged):
            continue
        positions = tuple(sorted({candidate.position for candidate in selected}))
        return OutputRecoveryResult(
            json_text=json.dumps(merged, ensure_ascii=False, indent=2),
            strategy="merged_disjoint_root_fragments",
            candidate_count=len(candidates),
            selected_positions=positions,
        )
    return None



def _close_only_missing_trailing_containers(raw_output: str) -> str | None:
    """Close a JSON object only when its content is otherwise a valid prefix.

    This conservative recovery appends only matching `}` / `]` delimiters.
    It never closes an unterminated string, adds a comma/value, or edits any
    existing character. The result must parse and have the exact root contract.
    """
    text = raw_output.strip()
    if not text.startswith("{"):
        return None

    stack: list[str] = []
    in_string = False
    escaped = False
    pairs = {"}": "{", "]": "["}
    for character in text:
        if in_string:
            if escaped:
                escaped = False
            elif character == "\\":
                escaped = True
            elif character == '"':
                in_string = False
            continue
        if character == '"':
            in_string = True
        elif character in "{[":
            stack.append(character)
        elif character in "}]":
            if not stack or stack[-1] != pairs[character]:
                return None
            stack.pop()

    if in_string or escaped or not stack or len(stack) > 4:
        return None
    completed = text + "".join("}" if opening == "{" else "]" for opening in reversed(stack))
    try:
        value = json.loads(completed)
    except json.JSONDecodeError:
        return None
    if not isinstance(value, dict) or set(value) != TOP_LEVEL_KEYS:
        return None
    return completed


def recover_planner_candidate(raw_output: str) -> OutputRecoveryResult | None:
    """Recover one complete planner object, even when a known field type is wrong.

    Unlike :func:`recover_planner_output`, this function does not require the
    nested plan to pass the full contract yet. It only accepts a unique object
    with the exact three root keys. The caller must normalize explicitly safe
    schema shapes and then run the full structural and semantic validators.
    """
    if not isinstance(raw_output, str) or not raw_output.strip():
        return None

    # Keep the established, stricter extraction/fragment-merging behavior
    # whenever it already yields a fully contract-valid object.
    recovered = recover_planner_output(raw_output)
    if recovered is not None:
        return recovered

    candidates = _extract_candidates(raw_output)
    complete = [candidate for candidate in candidates if set(candidate.value) == TOP_LEVEL_KEYS]
    if complete:
        distinct: list[dict[str, Any]] = []
        for candidate in complete:
            if not any(candidate.value == existing for existing in distinct):
                distinct.append(candidate.value)
        if len(distinct) != 1:
            return None
        selected = complete[0]
        prefix = raw_output[:selected.position]
        suffix = raw_output[selected.end:]
        wrapped = bool(prefix.strip()) or "```" in prefix
        trailing = bool(suffix.strip())
        strategy = "extracted_complete_contract_object"
        if wrapped and trailing:
            strategy = "extracted_wrapped_contract_object_with_trailing_content"
        elif wrapped:
            strategy = "extracted_wrapped_contract_object"
        elif trailing:
            strategy = "extracted_contract_object_with_trailing_content"
        return OutputRecoveryResult(
            json_text=json.dumps(selected.value, ensure_ascii=False, indent=2),
            strategy=strategy,
            candidate_count=len(candidates),
            selected_positions=(selected.position,),
        )

    completed = _close_only_missing_trailing_containers(raw_output)
    if completed is not None:
        return OutputRecoveryResult(
            json_text=json.dumps(json.loads(completed), ensure_ascii=False, indent=2),
            strategy="closed_missing_trailing_containers",
            candidate_count=1,
            selected_positions=(0,),
        )
    return None


def normalize_visual_plan_schema_shapes(json_text: str) -> OutputRecoveryResult:
    """Apply only lossless, schema-preserving normalizations to a parsed plan.

    The one supported coercion joins a non-empty list of strings in
    ``visual_brief.color_palette`` into the contract-required scalar string.
    This preserves every supplied palette item and does not invent content.
    All other type mismatches remain visible to the structural validator.
    """
    value = json.loads(json_text)
    normalizations: list[str] = []
    if isinstance(value, dict):
        brief = value.get("visual_brief")
        if isinstance(brief, dict):
            palette = brief.get("color_palette")
            if (
                isinstance(palette, list)
                and palette
                and all(isinstance(item, str) and item.strip() for item in palette)
            ):
                brief["color_palette"] = ", ".join(item.strip() for item in palette)
                normalizations.append("visual_brief.color_palette:list[str]->string_joined_with_comma")
    return OutputRecoveryResult(
        json_text=json.dumps(value, ensure_ascii=False, indent=2),
        strategy="schema_shape_normalization" if normalizations else "unchanged",
        candidate_count=1,
        selected_positions=(),
        normalizations=tuple(normalizations),
    )
