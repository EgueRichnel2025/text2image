# Kaggle inference notebooks

## GPU smoke test v0.1

Location: `v0_1_0/`

Kernel URL: https://www.kaggle.com/code/richnelegue/text2image-visual-planner-gpu-inference-v0-1

The notebook runs the repository's first executable planning pipeline on three development records (scholarship, innovation challenge, hackathon), using the Qwen3-1.7B base model and the v0.2.1 QLoRA adapter.

- Accelerator: NVIDIA Tesla T4.
- Internet: enabled to clone the public repository and download Qwen3.
- Training: disabled; this is inference only.
- Holdout: not loaded.
- Output: raw generation, validated plan, prompt file and manifests under `/kaggle/working/text2image_gpu_smoke_v0_1/`.

The notebook is private. Do not change its visibility without reviewing the adapter and dataset publication policy.

### Submit and inspect

From the repository root:

```bash
kaggle kernels push -p notebooks/kaggle/inference/v0_1_0
kaggle kernels status richnelegue/text2image-visual-planner-gpu-inference-v0-1
kaggle kernels output richnelegue/text2image-visual-planner-gpu-inference-v0-1 -p outputs/kaggle/inference-v0_1 --force
```

The generator is `scripts/notebooks/create_kaggle_inference_notebook_v0_1.py`. It regenerates the notebook and metadata deterministically and refuses to overwrite existing generated files.


## Validation prompt v0.3 — notebook v0.2

Location: `v0_2_0/`

Ce notebook utilise le prompt système `grounded_coherence_v0.3` avec le même adaptateur QLoRA v0.2.1. Il réexécute TI-OPP-001, TI-OPP-004 et TI-OPP-009 pour comparer les comportements avec le test sémantique précédent.

- Il conserve les réponses brutes, les candidats, les rapports de validation sémantique et les manifestes.
- Il inscrit la version et l'empreinte SHA-256 du prompt système dans `run_summary.json`.
- Sa dernière cellule produit automatiquement `text2image_gpu_prompt_v0_3_artifacts.zip` et vérifie son intégrité.
- Toujours privé, GPU Tesla T4, Internet activé ; aucun entraînement et aucun accès au holdout.

Génération reproductible :

```bash
python3 scripts/notebooks/create_kaggle_inference_notebook_v0_2.py
kaggle kernels push -p notebooks/kaggle/inference/v0_2_0
```

Utiliser le numéro de version Kaggle retourné après la soumission pour interroger précisément le statut, les journaux et les sorties.


## Validation prompt v0.3.1 — notebook v0.3.1

Location: `v0_3_1/`

Ce notebook utilise le prompt système compact `grounded_coherence_v0.3.1` avec le même adaptateur QLoRA v0.2.1. Il rejoue TI-OPP-001, TI-OPP-004 et TI-OPP-009 après l'échec structurel du prompt v0.3, dont les sorties avaient utilisé des types incorrects et des prompts parfois rédigés en français.

- Types JSON rappelés explicitement champ par champ ; prompt final en anglais uniquement.
- Détecteurs bloquants pour un prompt de génération rédigé en français ou une demande de texte lisible incompatible avec la politique.
- Empreinte SHA-256 du prompt inscrite au résumé.
- Archive de récupération créée et vérifiée automatiquement dans la dernière cellule.
- Notebook privé, T4, aucun entraînement et aucun accès au holdout.

Reproduction :

```bash
python3 scripts/notebooks/create_kaggle_inference_notebook_v0_3_1.py
kaggle kernels push -p notebooks/kaggle/inference/v0_3_1
```

Utiliser la version Kaggle retournée par la soumission pour suivre statut, journaux et sorties ; ne pas supposer que le numéro de version reste constant.


## Baseline training-matched — notebook v0.4

Location: `v0_4_0/`

Ce run revient au prompt système `original_v0.2`, exactement celui qui correspond au format appris par l'adaptateur v0.2.1. Les changements v0.3 et v0.3.1 ont été essayés sur T4 et ont échoué au contrat structurel ; leurs versions et leurs sorties restent conservées pour analyse.

- Même modèle et même adaptateur, sans entraînement.
- Même lot de trois fiches de développement ; aucun holdout.
- Prompt version lu dynamiquement depuis `ACTIVE_SYSTEM_PROMPT_VERSION` et empreinte SHA-256 enregistrée.
- Archive automatique `text2image_gpu_training_matched_v0_2_artifacts.zip` vérifiée à la dernière cellule.

Génération reproductible :

```bash
python3 scripts/notebooks/create_kaggle_inference_notebook_v0_4.py
kaggle kernels push -p notebooks/kaggle/inference/v0_4_0
```

Le but est d'obtenir une baseline structurelle reproductible ; la validation sémantique peut toujours bloquer les contradictions.


## Baseline training-matched — notebook v0.4

Location: `v0_4_0/`

Ce run revient au prompt système `original_v0.2`, exactement celui qui correspond au format appris par l'adaptateur v0.2.1. Les changements v0.3 et v0.3.1 ont été essayés sur T4 et ont échoué au contrat structurel ; leurs versions et leurs sorties restent conservées pour analyse.

- Même modèle et même adaptateur, sans entraînement.
- Même lot de trois fiches de développement ; aucun holdout.
- Version du prompt lue dynamiquement depuis `ACTIVE_SYSTEM_PROMPT_VERSION` et empreinte SHA-256 enregistrée.
- Archive automatique `text2image_gpu_training_matched_v0_2_artifacts.zip` vérifiée à la dernière cellule.

Génération reproductible :

```bash
python3 scripts/notebooks/create_kaggle_inference_notebook_v0_4.py
kaggle kernels push -p notebooks/kaggle/inference/v0_4_0
```


## Prompt cohérence v0.4 — notebook v0.5

Location: `v0_5_0/`

Ce notebook teste le prompt `grounded_coherence_v0.4` avec le modèle et l'adaptateur v0.2.1 inchangés. Il vise les problèmes sémantiques du précédent run : alternatives individuel/équipe, genre non sourcé, logos et séparation palette/éclairage. C'est une expérience d'inférence, pas un nouvel entraînement ni une preuve de généralisation.

- Trois fiches de développement : TI-OPP-001, TI-OPP-004 et TI-OPP-009.
- Aucun holdout ; aucun rendu image ; aucune mise à jour de l'adaptateur.
- Archive `text2image_prompt_coherence_v0_4_artifacts.zip` créée et vérifiée automatiquement.

Génération et soumission après fusion du code :

```bash
python3 scripts/notebooks/create_kaggle_inference_notebook_v0_5.py
kaggle kernels push -p notebooks/kaggle/inference/v0_5_0 --no-run
```


## Prompt source guardrails v0.6 — notebook v0.8

Location: `v0_8_0/`

Ce notebook évalue `grounded_coherence_v0.6` avec Qwen3-1.7B et l'adaptateur QLoRA v0.2.1 inchangé. Il réutilise trois fiches de développement (TI-OPP-001, TI-OPP-004 et TI-OPP-009), sans accès au holdout ni nouvel entraînement.

- Garde-fous explicites sur l'état d'attribution des bourses, la nationalité/résidence/pays d'études et le texte lisible dans les documents et écrans.
- Scènes orientées sur l'activité centrale, au lieu de formulaires génériques systématiques.
- Commit du dépôt, empreinte SHA-256 du prompt, sorties brutes et rapports sémantiques conservés.
- Archive `text2image_semantic_guardrails_v0_6_artifacts.zip` créée et vérifiée automatiquement.

Après fusion du code v0.6 :

```bash
python3 scripts/notebooks/create_kaggle_inference_notebook_v0_8.py
kaggle kernels push -p notebooks/kaggle/inference/v0_8_0 --no-run
```

Le notebook est privé, configuré sur Tesla T4 ; aucun entraînement et aucun accès au holdout.


## Réparation sémantique durcie — notebook v0.9

Location: `v0_9_0/`

Cette évaluation rejoue les trois fiches de développement avec le prompt `grounded_coherence_v0.6`, après le correctif de récupération JSON et de validation des réparations fusionné dans la PR #25. Le modèle Qwen3-1.7B et l'adaptateur QLoRA v0.2.1 restent inchangés.

- Les sorties de réparation sont normalisées avant validation structurelle et sémantique.
- Les JSON tronqués ou incomplets restent bloqués.
- Dépendances compatibles avec Transformers 5.27.1 : `huggingface-hub>=2.4.0,<3.0` et `pillow>=10.0.1,<13.0`. Le précédent pin `<2.0` était incompatible avec les métadonnées publiées de Transformers 5.27.1.
- Aucun entraînement, aucun holdout, aucune génération d'image.
- Archive `text2image_semantic_repair_v0_9_artifacts.zip` vérifiée automatiquement.

Génération et soumission après fusion :

```bash
python3 scripts/notebooks/create_kaggle_inference_notebook_v0_9.py
kaggle kernels push -p notebooks/kaggle/inference/v0_9_0 --no-run
```


## Récupération sémantique renforcée — notebook v0.10

Location: `v0_10_0/`

Ce notebook valide le prompt `grounded_coherence_v0.7` et le nouveau chemin de récupération après les trois échecs enregistrés en v0.9. Qwen3-1.7B et l'adaptateur QLoRA v0.2.1 restent inchangés.

- Jusqu'à deux passes de réparation sémantique ciblées, chacune entièrement revalidée.
- Récupération de l'objet JSON complet si seul un délimiteur final manque ; aucune valeur n'est inventée.
- Conversion sans perte de `color_palette` de liste de chaînes en chaîne, conformément au contrat ; autres erreurs de types bloquantes.
- Prompt v0.7 : types explicites, anglais exclusivement dans `generation_prompt`, aucun logo ou texte lisible demandé.
- Même lot de développement (TI-OPP-001, 004, 009), sans entraînement ni holdout.
- Archive `text2image_semantic_recovery_v0_10_artifacts.zip` vérifiée automatiquement.

Génération et soumission après fusion :

```bash
python3 scripts/notebooks/create_kaggle_inference_notebook_v0_10.py
kaggle kernels push -p notebooks/kaggle/inference/v0_10_0 --no-run
```
