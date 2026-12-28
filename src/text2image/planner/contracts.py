"""Structural contract for Text2Image visual-planner outputs.

This module checks format and types only. It deliberately does not claim to
verify factual accuracy; factual review must compare the plan with its source.
"""
from __future__ import annotations

import json
from typing import Any

TOP_LEVEL_KEYS = {
    "visual_brief",
    "generation_prompt",
    "rendering_constraints",
}
BRIEF_STRING_FIELDS = {
    "main_subject",
    "scene",
    "action",
    "environment",
    "composition",
    "visual_style",
    "mood_and_lighting",
    "color_palette",
}
BRIEF_LIST_FIELDS = {
    "actors_and_objects",
    "must_include",
    "must_avoid",
    "factual_basis",
    "uncertainties",
}
BRIEF_KEYS = BRIEF_STRING_FIELDS | BRIEF_LIST_FIELDS
RENDERING_KEYS = {"aspect_ratio", "text_policy", "logo_policy", "factual_policy"}


def validate_visual_plan(value: Any) -> list[str]:
    """Return validation errors; an empty list means structural compliance.

    value may be an already-parsed object or a JSON string.
    """
    errors: list[str] = []
    if isinstance(value, str):
        try:
            value = json.loads(value)
        except json.JSONDecodeError as exc:
            return [f"invalid_json: {exc.msg} at line {exc.lineno}, column {exc.colno}"]

    if not isinstance(value, dict):
        return ["top_level_must_be_object"]

    if set(value) != TOP_LEVEL_KEYS:
        missing = sorted(TOP_LEVEL_KEYS - set(value))
        extra = sorted(set(value) - TOP_LEVEL_KEYS)
        if missing:
            errors.append(f"top_level_missing_keys: {missing}")
        if extra:
            errors.append(f"top_level_extra_keys: {extra}")

    brief = value.get("visual_brief")
    if not isinstance(brief, dict):
        errors.append("visual_brief_must_be_object")
    else:
        if set(brief) != BRIEF_KEYS:
            missing = sorted(BRIEF_KEYS - set(brief))
            extra = sorted(set(brief) - BRIEF_KEYS)
            if missing:
                errors.append(f"visual_brief_missing_keys: {missing}")
            if extra:
                errors.append(f"visual_brief_extra_keys: {extra}")
        for key in sorted(BRIEF_STRING_FIELDS):
            if key in brief and (not isinstance(brief[key], str) or not brief[key].strip()):
                errors.append(f"visual_brief.{key}_must_be_nonempty_string")
        for key in sorted(BRIEF_LIST_FIELDS):
            if key in brief:
                items = brief[key]
                if not isinstance(items, list):
                    errors.append(f"visual_brief.{key}_must_be_list")
                elif any(not isinstance(item, str) for item in items):
                    errors.append(f"visual_brief.{key}_items_must_be_strings")

    prompt = value.get("generation_prompt")
    if not isinstance(prompt, str) or len(prompt.strip()) < 150:
        errors.append("generation_prompt_must_be_string_of_at_least_150_characters")

    rendering = value.get("rendering_constraints")
    if not isinstance(rendering, dict):
        errors.append("rendering_constraints_must_be_object")
    else:
        if set(rendering) != RENDERING_KEYS:
            missing = sorted(RENDERING_KEYS - set(rendering))
            extra = sorted(set(rendering) - RENDERING_KEYS)
            if missing:
                errors.append(f"rendering_constraints_missing_keys: {missing}")
            if extra:
                errors.append(f"rendering_constraints_extra_keys: {extra}")
        for key in sorted(RENDERING_KEYS):
            if key in rendering and not isinstance(rendering[key], str):
                errors.append(f"rendering_constraints.{key}_must_be_string")
        if rendering.get("aspect_ratio") != "16:9":
            errors.append("rendering_constraints.aspect_ratio_must_be_16:9")

    return errors


def require_valid_visual_plan(value: Any) -> dict[str, Any]:
    """Return a parsed plan or raise ValueError with all structural errors."""
    parsed = json.loads(value) if isinstance(value, str) else value
    errors = validate_visual_plan(parsed)
    if errors:
        raise ValueError("Invalid visual plan: " + "; ".join(errors))
    return parsed
