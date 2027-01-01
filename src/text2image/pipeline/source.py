"""Source ingestion and grounded planner-input preparation for EventLink records."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from text2image.eventlink_identity import resolve_eventlink_visual_identity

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
    identity = resolve_eventlink_visual_identity(source)
    lines = [
        "FICHE SOURCE EVENTLINK — DONNÉES À REPRÉSENTER SANS INVENTION",
        "",
        "IDENTITÉ VISUELLE CANONIQUE EVENTLINK",
        f"Catégorie EventLink : {identity['category_label']} ({identity['category']})",
        f"Couleur officielle de la catégorie : {identity['category_color_hex']}",
        "Cette couleur doit rester clairement identifiable dans l'affiche, sans imposer une palette monochrome.",
        "Les couleurs secondaires doivent être choisies pour servir le thème réel de l'événement.",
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
        "INSTRUCTIONS DE FIDÉLITÉ",
        "- La fiche ci-dessus est l'unique base factuelle de cette génération.",
        "- Ne déduis pas qu'un candidat est sélectionné, financé ou déjà admis.",
        "- N'invente aucun lieu, prix, montant, logo, partenaire, personne ou calendrier.",
        "- Une date absente doit rester inconnue et ne doit pas être dessinée comme une date précise.",
        "- Les notes de contrôle servent à éviter les erreurs; ne les transforme pas en faits promotionnels.",
        "- Représente visuellement le type réel d'opportunité et son action principale.",
        "- Le code couleur EventLink fourni plus haut est la référence obligatoire ; ne le remplace pas par une palette générique.",
        "- Crée une affiche publicitaire aérée : un concept visuel fort, peu d'informations visibles, une hiérarchie nette et de l'espace négatif.",
        "- Le style, les matériaux, la palette secondaire, l'ambiance et la composition doivent être choisis pour cet événement précis, jamais copiés d'un modèle universel.",
        "- Ne place pas la description complète, les critères d'éligibilité ou les longues listes d'informations dans le visuel.",
        "- Réserve une zone calme pour la typographie ajoutée séparément ; son emplacement doit être indiqué dans composition.",
        "- Produis le brief en français et generation_prompt en anglais, selon le contrat du modèle.",
        "- Format horizontal 16:9; pas de texte lisible ni de logo inventé dans l'image.",
        "",
        "Ne complète pas les informations manquantes par des suppositions.",
    ]
    return "\n".join(lines)
