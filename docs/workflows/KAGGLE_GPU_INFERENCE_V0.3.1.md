# Validation GPU du prompt v0.3.1

## Contexte

Le run Kaggle v0.3 (version 4) a été bloqué sur les trois fiches parce que le modèle rendait certains champs sous les mauvais types (`factual_basis` chaîne au lieu de liste, `color_palette` liste au lieu de chaîne) et rédigeait parfois le `generation_prompt` en français. L'un des prompts demandait également une légende lisible alors que la politique d'image interdit le texte lisible.

Le prompt système `grounded_coherence_v0.3.1` est une variante schema-first compacte (1 827 caractères), contre 4 528 caractères pour v0.3. Il énonce explicitement les types de chaque champ, impose un prompt de génération anglais et conserve les contraintes de fidélité, de composition, de logos et d'éclairage.

## Configuration du test

- Base : `Qwen/Qwen3-1.7B`.
- Adaptateur gelé : QLoRA v0.2.1 (inchangé).
- GPU : Tesla T4, mode inférence.
- Trois fiches de développement : TI-OPP-001, TI-OPP-004 et TI-OPP-009.
- Entraînement : aucun.
- Holdout indépendant : non chargé.
- Sorties : `run_summary.json`, `recovery_manifest.json`, sorties brutes, candidats, erreurs de contrat et rapports sémantiques.
- La dernière cellule crée `text2image_gpu_prompt_v0_3_1_artifacts.zip` et vérifie l'intégrité du ZIP.

## Reproduction

```bash
python3 scripts/notebooks/create_kaggle_inference_notebook_v0_3_1.py
kaggle kernels push -p notebooks/kaggle/inference/v0_3_1
```

Après soumission, relever le numéro de version renvoyé et utiliser explicitement ce numéro pour `kaggle kernels status`, `kaggle kernels logs` et `kaggle kernels output`. Ne pas se fier au statut d'une version précédente.

## Résultat réel — Kaggle version 5

L'exécution s'est achevée mais les trois fiches ont été bloquées au contrôle structurel :

| Fiche | Résultat | Motif principal |
|---|---|---|
| TI-OPP-001 | Bloquée | `rendering_constraints` rendu comme liste, `aspect_ratio` déplacé à la racine, plusieurs champs absents, `composition` en liste |
| TI-OPP-004 | Bloquée | JSON tronqué/invalide à la colonne 2019 |
| TI-OPP-009 | Bloquée | JSON tronqué/invalide à la colonne 2823 |

L'archive a été créée et vérifiée (`INTEGRITY: OK`, 14 fichiers), mais aucun plan n'a atteint la validation sémantique. Aucun rendu image n'a été lancé. Le run est documenté dans `outputs/kaggle/inference-v0_3_1/REVIEW_GPU_PROMPT_V0.3.1.md`.

**Décision : prompt v0.3.1 désactivé.** Le prompt actif revient à `original_v0.2`, apparié à l'entraînement de l'adaptateur v0.2.1. Le notebook v0.4 rejoue les trois fiches avec ce couple connu pour établir une baseline reproductible.
