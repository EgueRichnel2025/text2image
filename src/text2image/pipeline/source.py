"""Source ingestion and grounded planner-input preparation for EventLink records."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

REQUIRED_TEXT_FIELDS = (
    "opportunity_id",
    "title",
    "description",
    "category",
    "organizer",
    "location",
    "target_audience",
    "source_reference",
)
OPTIONAL_FIELDS = (
    "source",
    "start_date",
    "deadline",
    "language",
    "collection_date",
    "application_status",
    "notes",
)


def normalize_opportunity(record: Any) -> dict[str, Any]:
    """Validate the minimum source contract and return a safe shallow copy.

    Extra source metadata is preserved so future adapters do not discard
    useful fields. Missing dates are valid and must remain unknown.
    """
    if not isinstance(record, dict):
        raise ValueError("opportunity_record_must_be_object")

    normalized = dict(record)
    for field in REQUIRED_TEXT_FIELDS:
        value = normalized.get(field)
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"opportunity.{field}_must_be_nonempty_string")

    opportunity_id = normalized["opportunity_id"].strip()
    if any(char not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_" for char in opportunity_id):
        raise ValueError("opportunity_id_contains_unsupported_characters")
    normalized["opportunity_id"] = opportunity_id

    for field in OPTIONAL_FIELDS:
        if field not in normalized:
            normalized[field] = None
        elif normalized[field] is not None and not isinstance(normalized[field], str):
            raise ValueError(f"opportunity.{field}_must_be_string_or_null")

    return normalized


def load_opportunity_record(dataset_path: str | Path, opportunity_id: str) -> dict[str, Any]:
    """Load one unique opportunity from a JSON list or an {opportunities: [...]} file."""
    path = Path(dataset_path).expanduser().resolve()
    if not path.is_file():
        raise FileNotFoundError(f"Opportunity dataset not found: {path}")

    payload = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(payload, list):
        entries = payload
    elif isinstance(payload, dict) and isinstance(payload.get("opportunities"), list):
        entries = payload["opportunities"]
    else:
        raise ValueError("dataset_must_be_list_or_object_with_opportunities_list")

    matches = [
        entry for entry in entries
        if isinstance(entry, dict) and entry.get("opportunity_id") == opportunity_id
    ]
    if not matches:
        raise KeyError(f"Opportunity not found: {opportunity_id}")
    if len(matches) > 1:
        raise ValueError(f"Duplicate opportunity_id in dataset: {opportunity_id}")
    return normalize_opportunity(matches[0])


def _display(value: Any) -> str:
    if value is None or value == "":
        return "Non indiqué dans la fiche source."
    return str(value)


def build_planner_input(record: dict[str, Any]) -> str:
    """Build a source-grounded French input for the visual planner."""
    source = normalize_opportunity(record)
    lines = [
        "FICHE SOURCE EVENTLINK — DONNÉES À REPRÉSENTER SANS INVENTION",
        "",
        f"Identifiant : {source['opportunity_id']}",
        f"Titre : {source['title']}",
        f"Catégorie : {source['category']}",
        f"Organisateur : {source['organizer']}",
        f"Description : {source['description']}",
        f"Localisation : {_display(source['location'])}",
        f"Public cible : {_display(source['target_audience'])}",
        f"Date de début : {_display(source.get('start_date'))}",
        f"Date limite : {_display(source.get('deadline'))}",
        f"Statut de candidature : {_display(source.get('application_status'))}",
        f"Source : {_display(source.get('source'))}",
        f"Référence source : {source['source_reference']}",
        f"Date de collecte : {_display(source.get('collection_date'))}",
        "",
        "NOTES DE CONTRÔLE INTERNES",
        _display(source.get("notes")),
        "",
        "INSTRUCTIONS OBLIGATOIRES",
        "- La fiche est l'unique source des faits. N'infère aucun genre, âge, origine, nationalité, lieu, prix, sélection ou calendrier absent.",
        "- Choisis une seule scène et un nombre précis de personnes ; harmonise sujet, scène, acteurs, composition et prompt.",
        "- Aucun logo, marque ou texte lisible dans l'image. Ne mets jamais de logo dans must_include ; compositing séparé uniquement.",
        "- Types exacts : main_subject, scene, action, environment, composition, visual_style, mood_and_lighting, color_palette = chaînes ; actors_and_objects, must_include, must_avoid, factual_basis, uncertainties = listes de chaînes.",
        "- factual_basis est toujours une liste, même si elle ne contient qu'un fait. color_palette est une chaîne de couleurs/matériaux, jamais une consigne de lumière.",
        "- Brief en français ; generation_prompt en anglais uniquement, un seul paragraphe ; même scène, même nombre de personnes et même éclairage.",
        "- rendering_constraints contient aspect_ratio, text_policy, logo_policy et factual_policy sous forme de chaînes ; aspect_ratio = 16:9.",
        "- Réponds avec l'objet JSON seulement. Pas de commentaire, Markdown ou texte hors JSON.",
        "",
        "Avant de répondre, vérifie chaque champ du brief contre les autres et contre la fiche source.",
    ]
    return "\n".join(lines)
