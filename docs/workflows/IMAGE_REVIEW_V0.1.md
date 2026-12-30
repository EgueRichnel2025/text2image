# Revue humaine de l'image générée — v0.1

## Objectif

La génération d'une image ne prouve pas qu'elle est exploitable. Text2Image doit évaluer séparément :

1. la **fidélité factuelle** : l'image ne contredit pas la fiche et ne transforme pas un choix artistique en fait réel ;
2. la **qualité visuelle** : le sujet est lisible, la scène cohérente et le rendu suffisamment propre pour l'usage prévu.

La commande de cette étape enregistre le jugement d'un relecteur humain. Elle ne lance aucun modèle de vision et ne calcule aucun verdict automatique à partir des pixels.

## Conditions préalables

Le dossier pipeline doit avoir :

- un statut `image_generated` ;
- une approbation factuelle valide enregistrée avant la génération ;
- exactement une image dans `manifest.json` ;
- le PNG et son fichier de métadonnées toujours présents et conformes à leurs empreintes SHA-256 ;
- des métadonnées correspondant à la fiche, à l'approbation et au prompt autorisé.

Cette version prend en charge l'image unique du pipeline EventLink. Lorsqu'un compositing du logo est enregistré, elle examine le PNG final marqué et vérifie aussi les empreintes du PNG brut et du logo. Sans compositing, elle examine l'image brute. Elle refuse les manifestes contenant zéro image ou plusieurs images plutôt que de choisir arbitrairement un fichier.

## Enregistrer la revue

Depuis la racine du dépôt :

```bash
python scripts/pipeline/record_image_review.py \
  --artifact-dir outputs/pipeline/TI-OPP-001/<RUN_ID> \
  --reviewer "Nom ou rôle du relecteur" \
  --factual-fidelity pass \
  --factual-notes "Aucun fait non étayé n'est visible ; la scène reste illustrative." \
  --visual-quality partial \
  --visual-notes "Sujet clair, mais quelques artefacts au niveau des mains nécessitent une nouvelle génération."
```

Les deux évaluations sont obligatoires. Chacune accepte :

- `pass` : aucun problème bloquant observé ;
- `partial` : image exploitable sous réserve d'une correction ou d'une nouvelle génération ;
- `fail` : contradiction factuelle ou défaut visuel qui rend l'image inutilisable.

Les notes factuelles et visuelles doivent être séparées et non vides. Une belle image peut être factuellement trompeuse ; une image fidèle peut être visuellement inutilisable.

## Règle de décision

La décision est dérivée des deux notes :

| Fidélité factuelle | Qualité visuelle | Décision |
|---|---|---|
| PASS | PASS | `approved` |
| PASS/PARTIAL | PASS/PARTIAL, avec au moins un PARTIAL | `needs_revision` |
| FAIL | Toute note | `rejected` |
| Toute note | FAIL | `rejected` |

Le registre n'autorise pas le relecteur à déclarer `approved` lorsque l'une des dimensions est `partial` ou `fail`.

## Traçabilité et immutabilité

La commande crée `image_review.json` et ajoute une référence dans `manifest.json`. La revue lie :

- l'image PNG finale (marquée si le compositing EventLink est présent) et ses métadonnées ;
- l'image brute et les métadonnées d'origine ;
- l'actif de logo et son empreinte, le cas échéant ;
- la source EventLink ;
- le plan visuel validé ;
- le prompt exact utilisé ;
- le fichier de prompts ;
- l'approbation factuelle préalable.

Les empreintes des fichiers de l'image et de ses métadonnées sont comparées à celles du manifeste. Les métadonnées doivent correspondre à l'identifiant d'opportunité, au prompt approuvé et à l'empreinte de l'approbation factuelle.

Une seconde revue ne peut pas écraser la première. Modifier l'image, ses métadonnées, la source, le plan ou le prompt invalide la revue enregistrée.

Pour vérifier ultérieurement la revue et ses empreintes :

```bash
PYTHONPATH=src python - <<'PY'
from text2image.pipeline import validate_image_review

review = validate_image_review(
    "outputs/pipeline/TI-OPP-001/<RUN_ID>"
)
print(review["decision"])
PY
```

Le champ global `manifest.status` reste `image_generated` : la revue post-génération est une étape d'évaluation séparée et ne modifie pas rétroactivement le fait que le rendu a été produit. Son résultat se trouve dans `manifest.stages.image_review`.

## Limites

- Le relecteur doit réellement ouvrir et examiner l'image ; le script ne peut pas confirmer visuellement la qualité.
- Le contrôle des empreintes garantit que l'on examine le même fichier, pas que l'avis humain est correct.
- Les niveaux PASS/PARTIAL/FAIL sont des évaluations qualitatives, non des métriques de similarité.
- Cette revue est destinée à la validation expérimentale et à la traçabilité. Elle ne remplace pas la logique de génération automatique prévue dans EventLink.
- Le compositing expérimental TI-OPP-001 reste exclu de ce workflow : ses coordonnées sont spécifiques à une seule image et son résultat a été jugé moins naturel que le PNG brut.
