# Galerie de références visuelles historiques — v0.1

Date : 30 décembre 2026

## Objectif

La galerie rassemble cinq images historiques déjà versionnées dans Text2Image pour permettre une comparaison visuelle contrôlée avant la première génération issue du nouveau pipeline.

Elle couvre :

- TI-OPP-001 brut v0.4 ;
- TI-OPP-001 ancien compositing v2.5 ;
- TI-OPP-009 ancienne mosaïque ;
- TI-OPP-005 test Hugging Face v1 photoréaliste ;
- TI-OPP-005 test Hugging Face v2 3D stylisé.

Chaque carte affiche la provenance, l'évaluation antérieure, la limite connue, les dimensions, la taille et l'empreinte SHA-256 du fichier.

## Générer la galerie

Depuis la racine du dépôt :

```bash
python scripts/evaluation/build_visual_review_gallery.py
```

Fichiers produits :

- `artifacts/visual_examples/legacy_visual_review_gallery.html` : galerie locale à ouvrir dans un navigateur ;
- `benchmark/visual_reference_reviews_v0.1.csv` : lignes préremplies pour saisir une revue humaine.

Personnaliser les chemins :

```bash
python scripts/evaluation/build_visual_review_gallery.py \
  --manifest data/reviews/visual_reference_gallery_v0.1.json \
  --output-html artifacts/visual_examples/ma_galerie.html \
  --output-csv benchmark/ma_revue.csv
```

## Statut des images

Les cinq éléments sont obligatoirement marqués `reference_only_not_approved`. La galerie refuse :

- les images absentes, vides ou illisibles ;
- les chemins absolus ou sortant de la racine du dépôt ;
- les identifiants de référence dupliqués ;
- tout élément qui ne porte pas explicitement le statut de référence non approuvée.

Les empreintes SHA-256 sont calculées depuis les fichiers réellement lus. Les PNG/JPEG originaux ne sont ni modifiés ni déplacés.

## Comment interpréter les références

- TI-OPP-001 brut v0.4 : composition photographique cohérente, mais pseudo-texte sur la feuille et l'écran.
- TI-OPP-001 composité v2.5 : des titres/champs lisibles ont été ajoutés ; les détails ne sont pas garantis par la source et l'ancienne évaluation interdit sa publication.
- TI-OPP-009 : mosaïque 3 × 3, incompatible avec la scène unique attendue.
- TI-OPP-005 HF v1 : photoréaliste, mais hors de la direction 3D stylisée.
- TI-OPP-005 HF v2 : référence provisoire positive pour le style 3D. Son prompt a été écrit/ajusté manuellement : elle évalue le générateur, pas le planificateur QLoRA.

Aucune de ces images ne constitue une approbation factuelle ni une sortie du nouveau workflow post-approbation.

## Préserver les évaluations humaines

Le CSV contient les colonnes du protocole de revue : fidélité du sujet, éléments importants, cohérence de scène, absence de contradiction, absence de faits non étayés, qualité visuelle, format 16:9, verdict et commentaires.

**Le script refuse d'écraser un CSV existant.** Après avoir saisi des évaluations, conserver ce fichier. Pour créer une nouvelle feuille vierge, fournir un autre chemin via `--output-csv`.

La galerie HTML peut être régénérée séparément ; elle ne modifie jamais le CSV ni les images sources.

## Limites

Cette galerie organise des preuves historiques ; elle ne génère aucune image et n'exécute aucun GPU. Elle ne remplace pas la revue d'un nouveau rendu lié à un artefact approuvé. Le premier rendu du nouveau pipeline devra toujours suivre l'approbation factuelle, le compositing avec l'actif de marque retenu, puis une revue humaine séparée.
