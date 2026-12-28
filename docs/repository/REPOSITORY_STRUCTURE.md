# Structure du dépôt

Le dépôt distingue les actifs par rôle et non par environnement de calcul. Colab et Kaggle sont des environnements d'exécution ; ils ne sont pas les stacks logiques du système.

| Répertoire | Contenu |
|---|---|
| src/text2image/planner | Contrat des sorties du planner |
| src/text2image/generation | Package de génération |
| src/text2image/composition | Compositors Pillow/OpenCV historiques |
| scripts/data | Construction des datasets |
| scripts/notebooks | Générateurs de notebooks |
| scripts/generation | CLI Z-Image-Turbo |
| configs | Paramètres machine et pipeline |
| data | Sources, supervision et benchmarks |
| models | Adaptateurs entraînés |
| notebooks | Expériences Colab/Kaggle et archives |
| benchmark | Protocoles et rapports |
| artifacts | Échantillons visuels contrôlés |
| docs | Architecture, décisions, recherche et runbooks |

Les dossiers src/text2image/evaluation et src/text2image/pipeline sont des espaces de composants à compléter ; l'orchestration de production n'est pas présentée comme achevée.
