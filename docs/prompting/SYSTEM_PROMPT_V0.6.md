# Prompt système du visual planner — v0.6

## Objectif

La version `grounded_coherence_v0.6` conserve le contrat JSON et les règles de fidélité de la v0.5, puis renforce quatre points révélés par l'évaluation exploratoire du holdout indépendant v0.1 :

- distinguer une candidature ouverte d'une bourse déjà attribuée ou d'une admission déjà obtenue ;
- distinguer la citoyenneté, la résidence du candidat et le pays où se trouve l'établissement d'études ;
- interdire le texte lisible non seulement dans les légendes, mais aussi dans les documents, graphiques, données, formulaires et écrans ;
- choisir une scène représentant l'activité centrale de l'opportunité plutôt que retomber systématiquement sur une personne devant un ordinateur.

## Principes visuels

La scène reste unique, avec des rôles et des objets justifiés par la fiche. Le choix du cadrage doit servir l'activité (étude scientifique, recherche en cours, analyse de données secondaires, préparation d'études, etc.). Les supports écrits peuvent être visibles, mais leurs contenus restent abstraits et illisibles. La diversité ne justifie jamais l'ajout d'une technologie, d'un partenaire, d'un rôle ou d'un résultat non confirmé.

## Contrat et compatibilité

- Les trois clés racines restent `visual_brief`, `generation_prompt` et `rendering_constraints`.
- Les 13 champs du brief, leurs types, les quatre contraintes de rendu et le ratio `16:9` restent inchangés.
- Brief en français ; `generation_prompt` en anglais.
- Le prompt v0.5 reste enregistré pour la traçabilité ; `grounded_coherence_v0.6` devient le prompt actif du runtime.
- La réparation structurelle utilise également les règles complémentaires v0.6.

## Modèle et statut

Cette évolution est une modification de prompt et de validation, pas un nouvel entraînement. Le modèle de base Qwen3-1.7B et l'adaptateur QLoRA v0.2.1 restent inchangés. Aucun poids n'est modifié.

Les sorties doivent toujours passer la validation structurelle, les contrôles sémantiques déterministes, puis une revue factuelle humaine contre la fiche source. Les contrôles lexicaux et les motifs détectés ne prouvent pas l'exactitude sémantique et ne remplacent pas cette revue.

## Évaluation

Les cinq cas du holdout v0.1 ont déjà été consultés et servent désormais uniquement de données de développement/régression. Toute nouvelle mesure finale devra utiliser un nouveau jeu indépendant, construit et verrouillé avant l'inférence.
