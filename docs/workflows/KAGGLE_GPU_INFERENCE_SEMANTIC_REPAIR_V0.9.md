# Inférence GPU Kaggle — réparation sémantique v0.9

## Objectif

Réévaluer le pipeline après le correctif de réparation sémantique fusionné dans `main` (PR #25). Le prompt actif reste `grounded_coherence_v0.6`, le modèle reste `Qwen/Qwen3-1.7B` et l'adaptateur QLoRA v0.2.1 n'est pas modifié. Il s'agit d'une expérience d'inférence uniquement.

## Cas évalués

- `TI-OPP-001` — bourse ;
- `TI-OPP-004` — concours d'innovation ;
- `TI-OPP-009` — hackathon.

Ce sont des fiches de développement déjà utilisées, pas un holdout indépendant. Aucun entraînement, aucun chargement du holdout et aucune génération d'image. Toute sortie `ready_for_factual_review` nécessite encore une revue humaine.

## Corrections évaluées

- Les sorties de réparation passent par la récupération JSON déterministe avant validation.
- Les objets incomplets restent bloqués ; aucune accolade ou valeur n'est inventée.
- Chaque candidat réparé repasse la validation structurelle et tous les garde-fous sémantiques.
- Le prompt de réparation rappelle l'anglais obligatoire pour `generation_prompt`, l'interdiction de texte lisible et l'exclusion des logos comme éléments à dessiner.
- Les dépendances suivent les métadonnées de Transformers 5.27.1 : `huggingface-hub>=2.4.0,<3.0`. Pillow est borné à `>=10.0.1,<13.0` pour satisfaire l’extra vision tout en restant compatible avec Gradio préinstallé. Le précédent pin `<2.0` était contradictoire avec Transformers 5.27.1.

## Reproduction

```bash
python3 scripts/notebooks/create_kaggle_inference_notebook_v0_9.py
kaggle kernels push -p notebooks/kaggle/inference/v0_9_0 --no-run
```

Le kernel reste privé, avec GPU Tesla T4 et Internet activé. Il clone `main` au démarrage ; le notebook ne doit être lancé qu'après fusion du code contenant cette version.

## Artefacts

Le notebook conserve les sorties brutes, les candidats JSON, les réparations normalisées, les rapports de validation et le résumé. L'archive `/kaggle/working/text2image_semantic_repair_v0_9_artifacts.zip` est vérifiée avant la fin du run.
