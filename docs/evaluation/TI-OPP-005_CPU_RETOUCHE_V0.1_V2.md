# TI-OPP-005 — Retouche locale CPU V2 de la référence V0.1

Date : 30 décembre 2026
Statut : **candidat expérimental — revue humaine finale requise, non approuvé pour publication**

## Base et conservation

La V2 repart exclusivement du PNG brut original de TI-OPP-005 V0.1 (1024 × 576). Le PNG source, la première retouche CPU et l'essai de génération complète V0.2 restent inchangés. Les cinq personnes, leurs visages, leurs positions, la table, l'éclairage et le cadrage sont conservés.

## Corrections locales

1. Suppression du petit robot à l'extrême gauche par masque et inpainting OpenCV CPU.
2. Lissage du raccord mural dans la zone précédemment occultée par le robot, avec un échantillon de texture du même mur.
3. Reconstruction de l'écran de gauche qui était partiellement masqué par le robot.
4. Remplacement des éléments pseudo-textuels de l'écran mural supérieur gauche, du moniteur inférieur droit et de l'ordinateur portable par des tableaux de bord graphiques abstraits (barres, courbes, histogrammes et anneaux), sans lettres ni chiffres.
5. Conservation du grand écran mural supérieur droit : ses barres et son graphique circulaire sont déjà des éléments visuels abstraits cohérents.
6. Réapplication déterministe de l'icône carrée officielle EventLink en bas à droite.

## Méthode et coûts

Traitement déterministe OpenCV/Pillow sur CPU. Aucun appel à un modèle génératif, aucun GPU, aucun entraînement et aucune nouvelle génération de la scène. Les fichiers bruts et signés restent séparés et leurs empreintes SHA-256 sont inscrites dans le manifeste JSON.

## Reproduction

```bash
python3 scripts/evaluation/repair_ti_opp_005_v0_1.py \
  --input /path/to/TI-OPP-005.png \
  --output /path/to/TI-OPP-005_V0.1_CPU_RETOUCHE_V2_EXPERIMENTALE.png
```

Le PNG d'entrée doit être la source V0.1 originale en 1024 × 576. Les sorties existantes ne sont jamais écrasées sans `--force`.

## Contrôle et limites

La revue visuelle assistée confirme cinq humains visibles, aucun robot restant dans la zone corrigée et des interfaces sans pseudo-texte sur les écrans retouchés. Les formes d'interface sont redessinées de manière déterministe ; elles sont volontairement illustratives, non des données réelles.

Le candidat reste `research_baseline_not_approved` et `publication_ready=false`. Une revue visuelle humaine finale et une validation factuelle de l'opportunité restent nécessaires avant publication.
