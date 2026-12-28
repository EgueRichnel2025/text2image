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
        "INSTRUCTIONS DE FIDÉLITÉ ET DE COHÉRENCE — OBLIGATOIRES",
        "- Cette fiche est l'unique base factuelle ; aucune supposition ne devient un fait.",
        "- Ne déduis jamais le genre, la nationalité, l'origine ou l'âge d'une personne si la source ne les précise pas.",
        "- Si la source permet une candidature individuelle ou en équipe, choisis une seule scène et un seul nombre de personnes visibles.",
        "- Aligne le sujet, la scène, les acteurs, l'action, la composition et le prompt anglais ; distingue le sujet principal du nombre total de personnes.",
        "- N'invente ni sélection, financement, admission, récompense, produit, prototype, partenaire, lieu ni calendrier.",
        "- N'inclus aucun logo dans must_include et ne demande jamais à Z-Image de dessiner un logo ou du texte lisible.",
        "- Les logos officiels éventuellement autorisés seront ajoutés séparément par compositing avec un fichier source validé ; ne les simule jamais.",
        "- color_palette ne décrit que les couleurs et matériaux ; mood_and_lighting décrit l'ambiance et la lumière.",
        "- Le prompt anglais doit reproduire la même scène et la même lumière que le brief, sans répétition ni variante alternative.",
        "- Une date absente reste inconnue ; les notes de contrôle ne deviennent pas des faits promotionnels.",
        "- Produis le brief en français, generation_prompt en anglais et un objet JSON conforme au contrat ; format 16:9.",
        "",
        "Avant de répondre, vérifie chaque champ du brief contre les autres et contre la fiche source.",
    ]
    return "\n".join(lines)
