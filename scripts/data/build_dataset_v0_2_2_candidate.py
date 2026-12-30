#!/usr/bin/env python3
"""Build a semantic-cleanup candidate from the immutable v0.2.1 training pairs."""
from __future__ import annotations

import copy
import hashlib
import json
import zipfile
from collections import Counter
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
SOURCE_JSON = ROOT / "data/training/visual_planning_pairs_pilot_v0.2.1_candidate.json"
OPPORTUNITIES_JSON = ROOT / "data/benchmark/opportunities_pilot_v0.1.json"
OUTPUT_JSON = ROOT / "data/training/visual_planning_pairs_pilot_v0.2.2_candidate.json"
OUTPUT_ZIP = ROOT / "data/training/text2image_visual_planner_pilot_v0.2.2_candidate.zip"
AUDIT_PATH = ROOT / "benchmark/reports/AUDIT_DATASET_V0.2.2_CANDIDATE_2026-12-28.md"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def update_example(example: dict) -> dict:
    eid = example["example_id"]
    target = example["target"]
    brief = target["visual_brief"]
    prompt = target["generation_prompt"]

    updates = {
        "TI-OPP-001-V2": {
            "color_palette": "bleu nuit, ivoire et bois naturel",
            "mood_and_lighting": "méthode, préparation et lumière du jour douce",
        },
        "TI-OPP-002-V1": {
            "main_subject": "Personne étudiante africaine adulte poursuivant des études universitaires au Royaume-Uni",
            "scene": "Une personne étudiante adulte travaille avec un ordinateur et des ouvrages dans un espace universitaire moderne ; une architecture de campus britannique reste discrète en arrière-plan.",
            "actors_and_objects": ["personne étudiante adulte", "ordinateur portable", "livres", "bâtiment universitaire générique"],
            "action": "étudier et préparer son parcours universitaire",
            "composition": "plan large paysage, personne au centre-gauche, campus en arrière-plan",
            "mood_and_lighting": "réussite académique, confiance, ouverture et lumière naturelle douce",
            "color_palette": "bleu et pierre claire",
            "must_include": ["personne étudiante africaine adulte", "ambiance universitaire", "matériel d'étude"],
        },
        "TI-OPP-011-V1": {
            "color_palette": "bleu et vert",
            "mood_and_lighting": "apprentissage pratique, entraide, enthousiasme et lumière du jour douce",
        },
        "TI-OPP-015-V2": {
            "color_palette": "bleu profond et bois naturel",
            "mood_and_lighting": "échange constructif, développement entrepreneurial et lumière directionnelle douce",
        },
        "TI-OPP-016-V1": {
            "color_palette": "bleu profond et violet discret",
            "mood_and_lighting": "communauté, apprentissage, inspiration et éclairage d'auditorium équilibré avec une scène discrètement éclairée",
        },
        "TI-OPP-016-V2": {
            "color_palette": "tons neutres et bleu",
            "mood_and_lighting": "communauté, ouverture, partage et lumière naturelle douce",
        },
        "TI-OPP-017-V1": {
            "color_palette": "noir doux, bleu profond et tons chauds",
            "mood_and_lighting": "ambition, confiance, croissance et éclairage professionnel chaleureux",
        },
        "TI-OPP-017-V2": {
            "color_palette": "bleu nuit et gris doux",
            "mood_and_lighting": "préparation, énergie, ambition et éclairage pratique chaleureux",
        },
        "TI-OPP-019-V1": {
            "color_palette": "bleu nuit, argent et blanc",
            "mood_and_lighting": "ambition et exploration, éclairage technique doux et froid",
        },
        "TI-OPP-020-V2": {
            "color_palette": "bleu profond et bois clair",
            "mood_and_lighting": "sérieux, crédibilité, ambition et lumière naturelle douce",
        },
        "TI-OPP-018-V1": {
            "main_subject": "Équipe africaine présentant un concept générique de technologie d'assistance",
            "scene": "Trois membres d'une équipe africaine de projet échangent autour d'un concept générique de technologie d'assistance avec un utilisateur adulte.",
            "actors_and_objects": ["trois membres adultes de l'équipe de projet", "un utilisateur adulte", "ordinateur avec interface abstraite"],
            "composition": "plan moyen montrant clairement les trois membres de l'équipe et l'utilisateur adulte dans la même scène",
            "must_include": ["trois membres d'une équipe de projet", "interaction respectueuse avec un utilisateur adulte", "concept générique de technologie d'assistance"],
        },
    }
    for key, value in updates.get(eid, {}).items():
        brief[key] = value

    if eid == "TI-OPP-002-V1":
        prompt = prompt.replace("An African woman undergraduate student", "An African undergraduate student")
        prompt = prompt.replace("She works", "The student works")
    elif eid == "TI-OPP-019-V1":
        prompt = prompt.replace(
            "with broad space-sector visual cues",
            "with broad, abstract industry cues",
        )
    elif eid == "TI-OPP-020-V2":
        prompt = prompt.replace(
            "Keep the sector unspecified and the setting editorial rather than portraying a documented real event.",
            "Keep the sector unspecified and the setting editorial rather than portraying a documented real event. Use soft natural daylight and a calm, professional atmosphere.",
        )
    elif eid == "TI-OPP-018-V1":
        prompt = (
            "Create a polished semi-realistic 3D editorial illustration in a wide 16:9 landscape composition. "
            "Show three adult members of an African project team discussing a generic assistive-technology concept "
            "with one adult user in an inclusive, neutral demonstration space. Represent the technology only through "
            "abstract interface shapes on a laptop; do not invent a particular medical or mobility device. Keep all "
            "four people visible as equal collaborators, with respectful interaction, accessible composition, warm "
            "natural lighting and a restrained blue-green palette. No clinical setting, logo, readable text or "
            "stereotyped depiction of disability."
        )
    target["generation_prompt"] = prompt
    return example


def main() -> None:
    for path in (SOURCE_JSON, OPPORTUNITIES_JSON):
        if not path.is_file():
            raise FileNotFoundError(path)
    if any(path.exists() for path in (OUTPUT_JSON, OUTPUT_ZIP, AUDIT_PATH)):
        raise FileExistsError("A v0.2.2 candidate output already exists; refusing to overwrite.")

    source_hash = sha256(SOURCE_JSON)
    original = json.loads(SOURCE_JSON.read_text(encoding="utf-8"))
    opportunities_payload = json.loads(OPPORTUNITIES_JSON.read_text(encoding="utf-8"))
    opportunities = {item["opportunity_id"]: item for item in opportunities_payload}

    candidate = copy.deepcopy(original)
    candidate["version"] = "0.2.2-candidate"
    candidate["created_at"] = "2026-12-28"
    candidate["change_log"] = list(candidate.get("change_log", [])) + [
        "Correction de la seule erreur bloquante détectée sur les 40 cibles v0.2.1 : suppression du genre féminin non sourcé pour TI-OPP-002-V1.",
        "Séparation des couleurs et des consignes d'éclairage dans neuf briefs.",
        "Suppression d'une répétition lexicale à faible valeur dans TI-OPP-019-V1.",
        "Candidat à revue humaine ; aucune réutilisation ni modification de l'adaptateur v0.2.1.",
        "TI-OPP-018-V1 : remplacement de l'alternative « un étudiant ou une équipe de recherche » par une composition unique de trois membres d'équipe et un utilisateur adulte.",
    ]
    candidate["examples"] = [update_example(copy.deepcopy(item)) for item in candidate["examples"]]

    if len(candidate["examples"]) != 40:
        raise ValueError("Candidate must preserve all 40 examples.")
    ids = [item["example_id"] for item in candidate["examples"]]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate example IDs in candidate.")

    from text2image.planner.semantic_validation import validate_visual_plan_semantics

    issue_counts: Counter[str] = Counter()
    issues_by_example: dict[str, list[dict]] = {}
    for item in candidate["examples"]:
        opportunity_id = item["opportunity_id"]
        if opportunity_id not in opportunities:
            raise ValueError(f"Source opportunity missing: {opportunity_id}")
        issues = validate_visual_plan_semantics(item["target"], source=opportunities[opportunity_id])
        if issues:
            issues_by_example[item["example_id"]] = issues
            issue_counts.update(issue["code"] for issue in issues)

    serialized = json.dumps(candidate, ensure_ascii=False, indent=2) + "\n"
    OUTPUT_JSON.write_text(serialized, encoding="utf-8")
    audit_lines = [
        "# Audit sémantique du dataset candidat v0.2.2",
        "",
        "Date : 28 décembre 2026",
        "Mise à jour de la composition : 30 décembre 2026.",
        "Statut : CANDIDAT — revue humaine obligatoire avant entraînement.",
        "",
        "## Provenance",
        "",
        f"- Source : `visual_planning_pairs_pilot_v0.2.1_candidate.json` (SHA-256 `{source_hash}`).",
        "- 20 fiches sources et 40 exemples conservés ; mêmes identifiants et variantes.",
        "- L'adaptateur v0.2.1 est inchangé ; aucun entraînement n'a été lancé.",
        "",
        "## Corrections ciblées",
        "",
        "- TI-OPP-002-V1 : suppression de la caractérisation d'une femme non justifiée par la source ; scène décrite de manière neutre.",
        "- TI-OPP-001-V2, TI-OPP-002-V1, TI-OPP-011-V1, TI-OPP-015-V2, TI-OPP-016-V1/V2, TI-OPP-017-V1/V2 et TI-OPP-020-V2 : retrait des mentions de lumière de `color_palette`, transfert et harmonisation dans `mood_and_lighting`.",
        "- TI-OPP-019-V1 : suppression de la répétition de l'expression « space sector » dans le prompt anglais.",
        "- TI-OPP-018-V1 : choix explicite d'une équipe de trois collaborateurs et d'un utilisateur adulte ; suppression de l'alternative individuel/équipe.",
        "",
        "## Résultats du validateur",
        "",
        f"- Exemples analysés : {len(candidate['examples'])}.",
        f"- Exemples avec des avertissements/erreurs restants : {len(issues_by_example)}.",
        f"- Nombre d'issues par code : `{json.dumps(dict(issue_counts), ensure_ascii=False, sort_keys=True)}`.",
        "",
    ]
    if issues_by_example:
        audit_lines.extend(["### Détails restants", ""])
        for example_id, issues in sorted(issues_by_example.items()):
            for issue in issues:
                audit_lines.append(
                    f"- `{example_id}` — **{issue['severity']} / {issue['code']}** : {issue['message']}"
                )
        audit_lines.append("")
    else:
        audit_lines.extend(["Aucune erreur ou avertissement détecté par les règles sémantiques actuelles.", ""])
    audit_lines.extend([
        "## Limites",
        "",
        "Un résultat sans issue signifie uniquement que les règles déterministes actuelles n'ont pas identifié de problème. Il ne prouve pas la fidélité factuelle, la qualité artistique ni la robustesse générale. Toutes les 40 cibles doivent être relues par rapport aux fiches sources avant entraînement.",
        "",
        "La comparaison avec le run GPU v0.3 reste nécessaire pour mesurer le comportement réel du modèle. Toute nouvelle adaptation nécessite une décision séparée et un run T4/Colab ; l'adaptateur v0.2.1 ne sera pas écrasé.",
        "",
    ])
    audit_text = "\n".join(audit_lines)
    AUDIT_PATH.parent.mkdir(parents=True, exist_ok=True)
    AUDIT_PATH.write_text(audit_text, encoding="utf-8")

    with zipfile.ZipFile(OUTPUT_ZIP, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("visual_planning_pairs_pilot_v0.2.2_candidate.json", serialized)
        archive.writestr("AUDIT_DATASET_V0.2.2_CANDIDATE.md", audit_text)
        archive.writestr(
            "PROVENANCE_V0.2.1_SHA256.txt",
            f"{source_hash}  visual_planning_pairs_pilot_v0.2.1_candidate.json\n",
        )
    with zipfile.ZipFile(OUTPUT_ZIP) as archive:
        corrupted = archive.testzip()
        files = archive.namelist()
    if corrupted:
        raise RuntimeError(f"ZIP integrity error: {corrupted}")
    if sha256(SOURCE_JSON) != source_hash:
        raise RuntimeError("Source dataset unexpectedly changed.")

    print("CANDIDATE:", OUTPUT_JSON)
    print("ARCHIVE:", OUTPUT_ZIP)
    print("AUDIT:", AUDIT_PATH)
    print("EXAMPLES:", len(candidate["examples"]))
    print("ISSUES:", len(issues_by_example), dict(issue_counts))
    print("ZIP_FILES:", len(files), "INTEGRITY: OK")
    print("SOURCE_UNCHANGED: OK")


if __name__ == "__main__":
    main()
