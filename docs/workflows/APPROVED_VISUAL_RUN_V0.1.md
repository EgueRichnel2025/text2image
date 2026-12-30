# Exécution du rendu visuel approuvé — v0.1

## Objectif

Le lanceur regroupe les étapes de rendu qui doivent suivre l'approbation factuelle d'un plan EventLink :

1. vérifier l'approbation factuelle et l'actif logo ;
2. générer une image Z-Image-Turbo à partir du prompt lié à l'artefact approuvé ;
3. ajouter l’icône officielle de signature, sans modifier le PNG brut ;
4. vérifier le PNG final et les empreintes de ses dépendances ;
5. enregistrer l'état `pending_human_image_review`.

Le lanceur ne note pas l'image, ne crée pas de revue humaine et ne transforme pas une génération en publication approuvée.

## Préparation obligatoire

L'artefact doit avoir été produit par le pipeline Text2Image puis approuvé avec :

- `scripts/pipeline/record_factual_review.py` ;
- `--decision approved` ;
- des notes et au moins une référence de preuve.

L'icône carrée orange officielle d'EventLink est l'actif de signature approuvé par défaut. Elle est versionnée dans `assets/branding/EventLink_app_icon.png`, avec sa provenance et son empreinte dans `assets/branding/EventLink_app_icon.provenance.json`. Un autre actif peut être fourni explicitement avec `--logo`.

Le rendu doit être exécuté sur un environnement disposant d'un GPU CUDA compatible avec Z-Image-Turbo. Le portable local MX550 2 Go n'est pas destiné à cette étape.

## Préflight sans GPU

Vérifier les chemins, l'état d'approbation, le format 16:9, les paramètres de composition et la lisibilité de l’icône de signature sans charger le modèle :

```bash
python scripts/pipeline/run_approved_visual_pipeline.py \
  --artifact-dir outputs/pipeline/TI-OPP-001/<RUN_ID> \
  --preflight-only
```

Cette commande ne lance ni Torch, ni Diffusers, ni génération d'image.

## Exécuter le rendu

Sur l'environnement GPU :

```bash
python scripts/pipeline/run_approved_visual_pipeline.py \
  --artifact-dir outputs/pipeline/TI-OPP-001/<RUN_ID> \
  --position bottom-right
```

Options disponibles :

| Option | Défaut | Signification |
|---|---:|---|
| `--position` | `bottom-right` | Coin inférieur gauche ou droit |
| `--max-width-ratio` | `0.085` | Largeur maximale relative de l'actif |
| `--max-height-ratio` | `0.10` | Hauteur maximale relative de l'actif |
| `--margin-ratio` | `0.03` | Marge relative au petit côté |
| `--opacity` | `1.0` | Opacité de l'actif |
| `--width` / `--height` | `1024` / `576` | Dimensions du rendu, paysage 16:9 |
| `--seed` | déterministe | Remplacer la seed de l'opportunité |
| `--revision` | version par défaut au runtime | Révision Hugging Face à épingler |
| `--output-dir` | `<artifact-dir>/images` | Dossier de rendu personnalisé |

Le script transmet la génération à `scripts/generation/generate_zimage_turbo.py` en mode `--approved-artifact-dir`. Il n'utilise jamais le mode expérimental `--research-mode`.

## Résultat attendu

La commande produit le PNG brut et son sidecar, puis une image marquée `*_eventlink.png` et son sidecar. Elle conserve aussi `visual_pipeline_runs.json`, un historique des tentatives de ce dossier d'opportunité.

À la fin d'un parcours réussi :

- `manifest.status` reste `image_generated` ;
- `manifest.stages.visual_pipeline` vaut `pending_human_image_review` ;
- `manifest.stages.image_composition` vaut `completed` ;
- `manifest.stages.image_review` vaut `pending_human_review` ;
- `visual_pipeline_runs.json` contient le retour de génération et les empreintes du rendu final.

Le lanceur vérifie à nouveau le SHA-256 du PNG final, de ses métadonnées et de l'icône de signature avant d'enregistrer cet état. Les métadonnées distinguent `application_icon_signature` du futur logo horizontal. Un rendu altéré après compositing n'est pas accepté comme prêt pour la revue.

## Revue humaine obligatoire

Ouvrir le fichier final indiqué dans `visual_pipeline_runs.json` et inspecter réellement la composition. Enregistrer ensuite l'évaluation séparée de la fidélité factuelle et de la qualité visuelle :

```bash
python scripts/pipeline/record_image_review.py \
  --artifact-dir outputs/pipeline/TI-OPP-001/<RUN_ID> \
  --reviewer "Nom ou rôle du relecteur" \
  --factual-fidelity pass \
  --factual-notes "Aucun détail non étayé n'est visible." \
  --visual-quality pass \
  --visual-notes "Sujet, cadrage et logo sont lisibles."
```

Deux PASS donnent `approved`, un PARTIAL sans FAIL donne `needs_revision`, et tout FAIL donne `rejected`. Le lanceur ne peut pas enregistrer cet avis à la place d'un relecteur.

## Échecs et reprise

- Un échec de génération est enregistré avec son code de retour ; le même artefact peut être relancé après correction.
- Un échec de compositing conserve le PNG brut et enregistre l'échec ; une reprise est possible tant qu'aucun compositing n'a été enregistré.
- Un compositing déjà enregistré interdit une seconde exécution sur le même artefact.
- Une revue humaine déjà créée interdit le lancement d'un nouveau rendu sur ce même artefact.
- Chaque tentative est ajoutée à l'historique, sans écraser les précédentes.

## Limites

Le lanceur orchestre la génération et le compositing après approbation. Il ne remplace pas l'étape de planification, la revue factuelle préalable, ni l'évaluation humaine des pixels. Le modèle doit être disponible sur l'environnement GPU et son temps de téléchargement/d'exécution dépend de cet environnement.
