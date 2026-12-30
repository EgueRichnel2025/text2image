# TI-OPP-005 — Retouche locale CPU V3 de la référence V0.1

Date : 30 décembre 2026
Statut : **candidat expérimental — revue humaine finale requise, non approuvé pour publication**

## Base et conservation

La V3 repart du PNG brut original de TI-OPP-005 V0.1 (1024 × 576). La source, les retouches précédentes et l'essai de génération complète V0.2 restent inchangés. Les cinq personnages, leurs visages, leurs positions, la table, l'éclairage et le cadrage sont conservés.

## Corrections

1. Suppression du petit robot à l'extrême gauche par inpainting OpenCV sur CPU.
2. Reconstruction de l'écran partiellement masqué par le robot et lissage de la texture murale au raccord.
3. Remplacement des pseudo-textes sur les écrans visibles par des interfaces abstraites sans lettres ni chiffres : écran mural supérieur gauche, grand écran mural supérieur droit, moniteur inférieur droit et portable.
4. Conservation des cadres physiques des écrans ; le grand écran supérieur droit utilise une projection corrigée pour couvrir toute sa surface d'affichage sans laisser apparaître l'ancien contenu.
5. Réapplication de l'icône carrée officielle EventLink en signature, en bas à droite.

Les interfaces utilisent une palette commune bleu nuit, cyan, rose et touches jaunes, avec des formes graphiques (barres, histogrammes, courbes et anneaux). Elles sont purement décoratives et ne représentent pas de données réelles.

## Méthode et coûts

Traitement déterministe OpenCV/Pillow sur CPU. Aucun modèle génératif, aucune inférence, aucun GPU, aucun entraînement et aucune régénération de la scène. Les images brutes et signées sont enregistrées séparément avec les empreintes SHA-256 dans un manifeste JSON.

## Reproduction

```bash
python3 scripts/evaluation/repair_ti_opp_005_v0_1.py \
  --input /path/to/TI-OPP-005.png \
  --output /path/to/TI-OPP-005_V0.1_CPU_RETOUCHE_V3_EXPERIMENTALE.png
```

Le script exige le PNG source V0.1 en 1024 × 576. Il refuse d'écraser des sorties existantes, sauf avec `--force`.

## Contrôle et limites

La comparaison pixel à pixel entre le PNG source et le PNG brut V3 confirme que les cinq zones de visage contrôlées n'ont subi aucune modification. La revue visuelle assistée confirme que les quatre interfaces retouchées sont redessinées sans pseudo-texte et que le robot a été retiré.

Le candidat reste `research_baseline_not_approved` et `publication_ready=false`. Une revue visuelle humaine finale et une validation factuelle de l'opportunité restent nécessaires avant publication.

## Sorties locales de référence

- `TI-OPP-005_V0.1_CPU_RETOUCHE_V3_EXPERIMENTALE.png` : image signée.
- `TI-OPP-005_V0.1_CPU_RETOUCHE_V3_EXPERIMENTALE_raw.png` : image brute réparée.
- `TI-OPP-005_V0.1_CPU_RETOUCHE_V3_EXPERIMENTALE.json` : provenance et empreintes SHA-256.
