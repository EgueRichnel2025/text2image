# Exécution GPU Kaggle — Text2Image v0.1

## Objectif

Exécuter le pipeline planner sur une vraie carte NVIDIA distante, en réutilisant Qwen3-1.7B et l'adaptateur QLoRA v0.2.1. Il s'agit d'une inférence, pas d'un nouvel entraînement.

## Configuration

- Compte Kaggle : richnelegue.
- Notebook privé : Text2Image Visual Planner GPU Inference v0.1.
- Accélérateur prévu : NVIDIA Tesla T4.
- Internet activé pour cloner le dépôt public et télécharger la base Qwen.
- Versions d'inférence alignées sur l'expérience v0.2.1 : Transformers 5.27.1, PEFT 0.22.0, Accelerate 1.16.0, bitsandbytes 0.51.0 et safetensors >= 0.8.0.

Le notebook vérifie la présence CUDA, la VRAM et la compute capability avant de charger le modèle. La MX550 locale de 2 Gio n'est pas utilisée.

## Périmètre du premier run

Trois fiches du jeu de développement sont exécutées :
- TI-OPP-001 : bourse ;
- TI-OPP-004 : concours d'innovation ;
- TI-OPP-009 : hackathon.

Le holdout indépendant et ses références évaluateur ne sont pas chargés. Le notebook ne réalise aucun entraînement et ne modifie pas l'adaptateur.

## Artefacts

Pour chaque fiche, le pipeline sauvegarde :
- source.json ;
- planner_input.txt ;
- planner_output_raw.txt ;
- visual_plan.json si le contrat JSON est respecté ;
- generation_prompt.txt et z_image_prompts.json si le contrat est respecté ;
- manifest.json avec les états des étapes.

Le résumé du run est écrit dans run_summary.json. Les fichiers sont disponibles dans les sorties du notebook Kaggle, sous /kaggle/working/text2image_gpu_smoke_v0_1/.

## Soumission

Depuis la racine du dépôt :

```bash
kaggle kernels push -p notebooks/kaggle/inference/v0_1_0
kaggle kernels status richnelegue/text2image-visual-planner-gpu-inference-v0-1
kaggle kernels output richnelegue/text2image-visual-planner-gpu-inference-v0-1 -p outputs/kaggle/inference-v0_1 --force
```

## Interprétation

- ready_for_factual_review signifie seulement que la sortie respecte le contrat structurel ;
- blocked signifie que la sortie brute n'a pas passé la validation ;
- runtime_error signale une erreur d'exécution à diagnostiquer.

Aucun statut n'est un certificat de fidélité factuelle. Relire les sources, les briefs et les prompts avant tout rendu Z-Image-Turbo.

## Limites

Le pipeline Python orchestre la source, le planner et la validation structurelle. Le rendu Z-Image-Turbo reste une étape séparée ; il sera lancé après l'examen des briefs.
