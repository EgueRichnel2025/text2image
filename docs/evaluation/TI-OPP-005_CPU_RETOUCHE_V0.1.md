# TI-OPP-005 — Retouche locale CPU de la référence V0.1

Date : 30 décembre 2026
Statut : **candidat expérimental — revue humaine requise, non approuvé pour publication**

## Objectif

Conserver le rendu V0.1 (composition, cinq personnes, éclairage, palette et cadrage) et corriger localement deux défauts visibles : le petit robot au bord gauche et le pseudo-code sur l'écran de l'ordinateur portable.

## Méthode

Le script `scripts/evaluation/repair_ti_opp_005_v0_1.py` applique uniquement des opérations locales CPU :

1. masque polygonal et inpainting OpenCV sur la silhouette du robot ;
2. reconstruction déterministe du petit écran gauche qui était masqué par le robot ;
3. remplacement du contenu de l'écran du portable par des graphiques abstraits sans caractères ;
4. réapplication déterministe de l'icône carrée officielle EventLink en bas à droite.

Aucune inférence de modèle, aucun GPU, aucun entraînement ni modification du PNG source. Le script écrit un PNG brut réparé, un PNG signé distinct et un manifeste JSON avec empreintes SHA-256.

## Reproduction

Depuis la racine du dépôt, avec les dépendances de l'extra `composition` installées :

```bash
python scripts/evaluation/repair_ti_opp_005_v0_1.py \
  --input /path/to/TI-OPP-005.png \
  --output /path/to/TI-OPP-005_V0.1_CPU_RETOUCHE_EXPERIMENTALE.png
```

Le fichier source doit être le PNG brut de l'archive V0.1 (`1024 × 576`). Le script refuse d'écraser des sorties existantes sauf avec `--force`.

## Limites et décision

Cette méthode est une retouche déterministe, non une restauration générative : les deux écrans modifiés sont redessinés avec des formes graphiques simples. Le candidat doit encore être contrôlé visuellement à pleine résolution, en particulier les raccords du mur au bord gauche, les bords de l'écran du portable et la fidélité de la signature de marque.

Le statut reste `research_baseline_not_approved`, `publication_ready=false`. Une revue visuelle humaine et une revue factuelle de l'opportunité restent obligatoires avant toute publication. La V0.1 brute et la V0.2 rejetée restent inchangées.
