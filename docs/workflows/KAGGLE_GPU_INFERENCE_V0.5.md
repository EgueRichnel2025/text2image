# Expérience Kaggle — prompt de cohérence v0.4

## But

Comparer `grounded_coherence_v0.4` avec le même Qwen3-1.7B et le même adaptateur QLoRA v0.2.1. Le schéma de sortie ne change pas. Ce run est de l'inférence uniquement : aucun entraînement, aucun holdout et aucune génération d'image.

## Fiches de développement

- `TI-OPP-001` — bourse BID.
- `TI-OPP-004` — Youth Innovation Challenge.
- `TI-OPP-009` — AI Solution Makers Hackathon.

Le notebook enregistre le commit du dépôt, la version et l'empreinte SHA-256 du prompt, les sorties brutes, les rapports sémantiques et une archive ZIP vérifiée. Les résultats sont comparables au run précédent mais ne constituent pas une évaluation indépendante.

## Reproduction

```bash
python3 scripts/notebooks/create_kaggle_inference_notebook_v0_5.py
kaggle kernels push -p notebooks/kaggle/inference/v0_5_0 --no-run
```

Le notebook est privé, utilise un Tesla T4 et clone `main` au démarrage. Après fusion de la PR contenant le prompt et le validateur, exécuter le notebook v0.5. Ne pas réutiliser les sorties v0.4 comme résultats de ce nouvel essai.

## Critères de réussite

- Les trois sorties respectent le contrat structurel.
- Aucune alternative individuelle/équipe ne subsiste dans la composition.
- Aucun genre non sourcé ni logo à générer n'est introduit.
- Le prompt anglais reprend la même scène et le même éclairage que le brief.
- Les erreurs bloquantes et avertissements sont archivés ; toute opportunité `ready_for_factual_review` reste soumise à une revue factuelle humaine.
