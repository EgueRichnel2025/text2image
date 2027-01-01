"""Canonical visual identity mapping shared with the EventLink Flutter app.

The values below intentionally mirror lib/config/theme.dart and
lib/models/event_model.dart in EgueRichnel2025/Eventlink.
"""
from __future__ import annotations

import re
import unicodedata
from typing import Any


EVENTLINK_CATEGORY_COLORS: dict[str, tuple[str, tuple[int, int, int]]] = {
    "formation": ("#1E88E5", (30, 136, 229)),
    "opportunite": ("#43A047", (67, 160, 71)),
    "hackathon": ("#8E24AA", (142, 36, 170)),
    "bourse": ("#FFB300", (255, 179, 0)),
    "evenement": ("#FF6B1A", (255, 107, 26)),
    "ressource": ("#00897B", (0, 137, 123)),
    "autre": ("#757575", (117, 117, 117)),
}

EVENTLINK_CATEGORY_LABELS = {
    "formation": "Formation",
    "opportunite": "Opportunité",
    "hackathon": "Hackathon",
    "bourse": "Bourse",
    "evenement": "Événement",
    "ressource": "Ressource",
    "autre": "Autre",
}


def _fold(value: str) -> str:
    value = unicodedata.normalize("NFKD", value.casefold())
    value = "".join(char for char in value if not unicodedata.combining(char))
    return re.sub(r"[^a-z0-9]+", " ", value).strip()


def _category_from_label(value: str) -> str | None:
    folded = _fold(value)
    if not folded:
        return None

    # Specific categories are resolved before broad opportunity/event terms.
    rules = (
        ("hackathon", ("hackathon",)),
        ("bourse", ("bourse", "scholarship", "fellowship", "fellow ship")),
        ("formation", ("formation", "training", "course", "mooc", "bootcamp")),
        ("ressource", ("ressource", "resource", "dataset", "jeu de donnees")),
        ("evenement", (
            "evenement", "event", "conference", "conference scientifique",
            "concours", "competition", "challenge", "symposium", "prix de l",
            "workshop", "atelier", "call for papers", "appel a communications",
        )),
        ("opportunite", (
            "opportunite", "opportunity", "stage", "internship", "emploi",
            "job", "grant", "funding", "financement", "appel", "fellowship",
        )),
    )
    padded = f" {folded} "
    for category, needles in rules:
        if any(f" {needle} " in padded for needle in needles):
            return category
    return None


def resolve_eventlink_visual_identity(source_record: dict[str, Any]) -> dict[str, Any]:
    """Resolve the app category and exact category color without inventing a palette."""
    explicit = source_record.get("eventlink_category")
    source_category = source_record.get("category", "")
    if explicit is not None:
        if not isinstance(explicit, str) or not explicit.strip():
            raise ValueError("eventlink_category_must_be_nonempty_string")
        explicit_folded = _fold(explicit)
        explicit_categories = {
            "formation": "formation",
            "opportunite": "opportunite",
            "opportunity": "opportunite",
            "hackathon": "hackathon",
            "bourse": "bourse",
            "scholarship": "bourse",
            "fellowship": "bourse",
            "evenement": "evenement",
            "event": "evenement",
            "ressource": "ressource",
            "resource": "ressource",
            "autre": "autre",
            "other": "autre",
        }
        category = explicit_categories.get(explicit_folded)
        if category is None:
            raise ValueError(f"unsupported_eventlink_category:{explicit}")
        resolution = "explicit_eventlink_category"
    else:
        if not isinstance(source_category, str):
            raise ValueError("source_category_must_be_string")
        category = _category_from_label(source_category)
        if category is None:
            category = _category_from_label(str(source_record.get("title") or "")) or "autre"
        resolution = "mapped_source_category"

    expected_hex, expected_rgb = EVENTLINK_CATEGORY_COLORS[category]
    supplied_color = source_record.get("eventlink_category_color")
    if supplied_color is not None:
        if not isinstance(supplied_color, str) or not re.fullmatch(r"#[0-9A-Fa-f]{6}", supplied_color.strip()):
            raise ValueError("eventlink_category_color_must_be_hex_rgb")
        color_hex = supplied_color.strip().upper()
        color_rgb = tuple(int(color_hex[index:index + 2], 16) for index in (1, 3, 5))
        color_source = "eventlink_source"
    else:
        color_hex, color_rgb = expected_hex, expected_rgb
        color_source = "canonical_app_palette"

    return {
        "category": category,
        "category_label": EVENTLINK_CATEGORY_LABELS[category],
        "category_color_hex": color_hex,
        "category_color_rgb": list(color_rgb),
        "color_source": color_source,
        "resolution": resolution,
    }
