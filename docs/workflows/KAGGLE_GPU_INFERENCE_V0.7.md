# Kaggle GPU inference — semantic guardrails v0.5

## But

Tester `grounded_coherence_v0.5` sur TI-OPP-001, TI-OPP-004 et TI-OPP-009 avec Qwen/Qwen3-1.7B et l'adaptateur QLoRA v0.2.1 inchangé.

## Garanties

- GPU Kaggle Tesla T4 requis ; Internet doit être activé pour cloner GitHub et télécharger les dépendances/modèle.
- Aucun entraînement, aucun accès au holdout, aucun changement des poids ou de l'adaptateur.
- Jusqu'à deux réparations structurelles JSON par fiche.
- Une seule tentative de correction sémantique par fiche, uniquement après une sortie conforme au schéma.
- Chaque sortie brute et chaque correction restent archivées. Toute correction repasse le contrat JSON et toutes les validations sémantiques.
- Un échec final reste bloqué et ne produit pas de prompt à exporter.
- Aucune génération d'image dans ce notebook ; la revue factuelle humaine reste obligatoire.

## Exécution

Ouvrir `notebooks/kaggle/inference/v0_7_0/Text2Image_Visual_Planner_Inference_Kaggle_V0_7.ipynb`, activer un GPU Tesla T4, vérifier que l'option Internet est activée, puis exécuter toutes les cellules. Le notebook clone `main` : fusionner la PR qui porte cette version avant le Run All.

## Récupération

L'archive `/kaggle/working/text2image_semantic_guardrails_v0_5_artifacts.zip` contient le résumé, les manifestes, les fiches sources, les entrées du planner, les sorties brutes, les tentatives de réparation structurelle et sémantique, les plans candidats et les contrôles SHA256.
