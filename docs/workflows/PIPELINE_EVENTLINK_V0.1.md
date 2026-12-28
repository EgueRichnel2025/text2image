# Exécuter le premier pipeline Text2Image pour EventLink

## Périmètre de cette version

La version 0.1 orchestre les étapes suivantes :

1. chargement d'une fiche du dataset EventLink ;
2. normalisation et construction d'une entrée contextualisée ;
3. inférence du visual planner Qwen3 + adaptateur QLoRA ;
4. validation structurelle du JSON ;
5. sauvegarde du brief et du prompt Z-Image-Turbo.

La fidélité factuelle n'est pas certifiée automatiquement. Une revue humaine reste obligatoire avant la génération de l'image. Le compositing et l'évaluation visuelle ne sont pas encore orchestrés.

## Prérequis

- Python 3.10 ou plus récent ;
- installation du dépôt avec `python -m pip install -e ".[planner-training]"` ;
- GPU NVIDIA/CUDA adapté au chargement de Qwen3-1.7B en 4-bit ;
- adaptateur disponible dans `models/visual_planner/v0.2.1/adapter`.

Le portable local avec MX550 2 GB n'est pas une cible d'exécution pour cette inférence. Utiliser un runtime GPU Colab/Kaggle compatible, en transférant le dépôt et l'adaptateur sans exposer les références réservées à l'évaluateur.

## Étape 1 — Générer le brief

Depuis la racine du dépôt :

```bash
python scripts/pipeline/plan_opportunity.py --opportunity-id TI-OPP-001
```

Le dataset par défaut est `data/benchmark/opportunities_pilot_v0.1.json`. Il est possible de remplacer le dataset, l'adaptateur ou le dossier de sortie :

```bash
python scripts/pipeline/plan_opportunity.py \
  --opportunity-id TI-OPP-001 \
  --dataset data/benchmark/opportunities_pilot_v0.1.json \
  --adapter-dir models/visual_planner/v0.2.1/adapter \
  --output-dir outputs/pipeline
```

Chaque exécution crée un nouveau dossier :

```text
outputs/pipeline/<OPPORTUNITY_ID>/<RUN_ID>/
├── source.json
├── planner_input.txt
├── planner_output_raw.txt
├── visual_plan.json
├── generation_prompt.txt
├── z_image_prompts.json
└── manifest.json
```

Les fichiers bruts sont conservés même si la sortie du modèle ne respecte pas le contrat. Un dossier existant n'est jamais écrasé.

## Étape 2 — Revue factuelle obligatoire

Ouvrir `source.json`, `visual_plan.json` et `manifest.json`.

Vérifier notamment :

- que les personnes, institutions, lieux, prix, montants et dates représentés sont soutenus par la fiche ;
- qu'une date absente reste inconnue ;
- que le statut de candidature n'est pas transformé en admission, sélection ou financement ;
- que `factual_basis` correspond à la fiche ;
- que les incertitudes sont visibles dans `uncertainties` ;
- que la scène représente le type réel d'opportunité, sans scène passe-partout.

Le statut `ready_for_factual_review` signifie uniquement que la sortie respecte le schéma JSON. Il ne signifie pas que les faits ont été vérifiés.

## Étape 3 — Générer l'image après approbation

Après la revue factuelle, utiliser le prompt préparé par le pipeline avec le CLI Z-Image-Turbo existant :

```bash
python scripts/generation/generate_zimage_turbo.py \
  --opportunity-id TI-OPP-001 \
  --prompts outputs/pipeline/TI-OPP-001/<RUN_ID>/z_image_prompts.json \
  --output-dir outputs/pipeline/TI-OPP-001/<RUN_ID>/images
```

Cette étape requiert elle aussi un GPU CUDA adapté. Elle sauvegarde une image et ses métadonnées. Le logo EventLink n'est pas ajouté par le générateur ; tout compositing doit rester déterministe et séparé.

## Limites connues

- aucune vérification factuelle automatique n'est présentée comme acquise ;
- aucun appel direct à Z-Image-Turbo n'est encore intégré dans l'orchestrateur Python ;
- aucun compositing ou contrôle qualité visuel automatique n'est encore déclenché ;
- le pipeline doit être exécuté sur un runtime GPU : la génération de tests utilise un faux planner et ne télécharge aucun modèle.
