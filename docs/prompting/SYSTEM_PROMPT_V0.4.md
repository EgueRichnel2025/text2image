# Prompt système du visual planner — v0.4

## Objectif

`grounded_coherence_v0.4` était un candidat de prompt d'inférence pour Qwen3-1.7B avec l'adaptateur QLoRA v0.2.1 inchangé. Son évaluation GPU du 30 décembre 2026 a montré trois échecs structurels sur trois : un JSON invalide et deux objets `rendering_constraints` émis comme listes. Ce prompt est conservé pour traçabilité, mais n'est pas le prompt actif.

Le correctif `grounded_coherence_v0.4.1` est documenté dans `SYSTEM_PROMPT_V0.4.1.md`.

## Règles ajoutées ou clarifiées

- Choisir une seule composition et un nombre explicite de personnes visibles ; ne pas conserver une alternative individuel/équipe.
- Ne pas inférer le genre, l'âge, l'origine, la nationalité ou l'apparence.
- Exclure logos, marques, emblèmes, drapeaux et texte lisible de l'image générée ; compositing séparé uniquement avec un fichier officiel validé.
- Garder couleurs/matériaux dans `color_palette` et ambiance/lumière dans `mood_and_lighting`.
- Garder la structure et les types du contrat JSON inchangés.

## Validation

Le validateur bloque désormais une alternative explicite personne/équipe même lorsque le brief et le prompt répètent la même ambiguïté. Les tests couvrent les formulations françaises et anglaises ainsi qu'une composition d'équipe choisie sans alternative.

La validation sémantique ne prouve pas la fidélité factuelle. Les trois sorties doivent encore passer une revue humaine ; aucune génération d'image n'est autorisée avant approbation liée aux artefacts.
