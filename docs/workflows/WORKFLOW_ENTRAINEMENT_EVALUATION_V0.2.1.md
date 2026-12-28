# Text2Image — Mode opératoire v0.2.1 et holdout indépendant

Date : 28 décembre 2026
Statut : préparation terminée ; aucun entraînement v0.2.1 lancé.

## Phase A — Entraînement du planificateur v0.2.1

Notebook à ouvrir dans Google Colab :
- colab/Text2Image_Visual_Planner_Training_Colab_V0_2_1.ipynb

Fichier à téléverser lorsque la cellule 5 le demande :
- data/training/text2image_visual_planner_pilot_v0.2.1_candidate.zip

Étapes :
1. Choisir un runtime GPU dans Colab.
2. Ouvrir le notebook v0.2.1, pas le notebook d'entraînement v0.2.
3. Exécuter les cellules dans l'ordre.
4. Autoriser Google Drive.
5. Téléverser uniquement l'archive candidate v0.2.1.
6. Laisser se terminer la validation, l'entraînement, le diagnostic interne et l'export.
7. Vérifier le message de validation technique finale et les fichiers du nouveau dossier Drive.

Dossier de sortie attendu :
MyDrive/Text2Image/training_runs/text2image_visual_planner_qwen3_1_7b_v0_2_1/

Le dossier v0.2 est immuable et ne doit pas être remplacé. Le notebook v0.2.1 refuse d'écraser un dossier Drive qui contient déjà des résultats.

Le split interne reste 16 groupes train / 2 validation / 2 diagnostic interne (32/4/4 exemples). Les diagnostics TI-OPP-005 et TI-OPP-020 ne sont pas un test aveugle : ces deux opportunités ont déjà servi au développement des prompts.

## Phase B — Évaluation indépendante

À exécuter seulement après sauvegarde réussie du nouvel adaptateur :
- Notebook : colab/Text2Image_Visual_Planner_Independent_Holdout_Evaluation_V0_1.ipynb
- Fichier à téléverser : data/benchmark/independent_holdout_inputs_v0.1.json

Le notebook :
- charge le modèle Qwen3-1.7B et l'adaptateur v0.2.1 depuis Drive ;
- reprend le prompt système original v0.2 et les paramètres de génération déterministes ;
- génère une sortie par fiche ;
- sauvegarde les sorties brutes dans MyDrive/Text2Image/evaluations/independent_holdout_v0_1/ ;
- ne charge ni ne lit le corrigé évaluateur.

Ne jamais téléverser independent_holdout_reference_v0.1.json dans Colab avant que les cinq générations soient sauvegardées.

## Phase C — Revue humaine après génération

Après la génération et la sauvegarde :
1. Récupérer les sorties brutes sur Drive.
2. Ouvrir localement data/benchmark/independent_holdout_reference_v0.1.json.
3. Comparer les cinq sorties aux faits, distinctions critiques, choix visuels autorisés et éléments interdits.
4. Noter séparément conformité JSON, fidélité factuelle, cohérence de scène et style visuel.

Le holdout comporte cinq sources : il s'agit d'une évaluation exploratoire, pas d'une estimation statistique de la qualité en production. Après consultation et utilisation pour corriger le modèle ou le prompt, il devient un jeu de développement ; il faudra de nouvelles sources pour un test final aveugle.

## Règles non négociables

- Ne pas relancer l'entraînement v0.2.
- Ne pas remplacer les poids de l'adaptateur v0.2.
- Ne pas incorporer les cinq fiches holdout ou leur référence dans l'entraînement.
- Ne pas interpréter une bonne perte de validation ou un JSON valide comme une preuve de fidélité factuelle.
- Aucune génération d'image complète n'est nécessaire avant d'avoir évalué les briefs et prompts du planificateur.
