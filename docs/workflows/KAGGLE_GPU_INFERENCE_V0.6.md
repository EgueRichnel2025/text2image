# Kaggle GPU inference — prompt v0.4.1 / contract recovery

## But

Tester `grounded_coherence_v0.4.1` avec Qwen/Qwen3-1.7B et l'adaptateur QLoRA v0.2.1 inchangé sur les trois fiches de développement TI-OPP-001, TI-OPP-004 et TI-OPP-009.

## Garanties du run

- GPU Kaggle Tesla T4 requis.
- Aucun entraînement ; aucun accès au holdout ; aucun changement de poids/adaptateur.
- 1 600 tokens maximum pour la génération initiale et jusqu'à 2 tentatives de réparation structurelle par fiche.
- Les sorties originales et les réparations sont conservées dans les artefacts.
- Chaque tentative de réparation repasse par le validateur JSON strict ; un échec final reste bloqué.
- Les validations sémantiques et la revue factuelle ne sont pas contournées.
- Aucune génération d'image dans ce notebook.

## Exécution

Ouvrir `notebooks/kaggle/inference/v0_6_0/Text2Image_Visual_Planner_Inference_Kaggle_V0_6.ipynb`, activer un GPU Tesla T4 et exécuter toutes les cellules. Le notebook clone `main` : la PR qui porte cette version doit donc être fusionnée avant l'exécution.

## Récupération

Le notebook crée `/kaggle/working/text2image_prompt_coherence_v0_4_1_artifacts.zip`. L'archive contient le résumé, les manifestes, les fiches source, les entrées du planner, les sorties brutes, les réponses de réparation éventuelles et les contrôles d'intégrité SHA256.
