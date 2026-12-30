# Independent holdout v0.1

Five external opportunities, separate from the 20 training sources.

- inputs/: the only file set that may be supplied to model inference.
- reviewer_reference/: expected facts, allowed content and forbidden claims; evaluator-only.
- archive/: original combined archive retained for provenance. Do not upload it to a model notebook because it contains both inputs and the reviewer reference.

After inspecting predictions, this holdout becomes a development set. A future final test must use fresh opportunities.

## Exécution de l'évaluation

Notebook Colab : `notebooks/colab/evaluation/Text2Image_Visual_Planner_Independent_Holdout_Evaluation_V0_1.ipynb`. Il réalise uniquement de l'inférence avec l'adaptateur v0.2.1 ; il ne réentraîne ni le planificateur ni le générateur d'images.

Le notebook sauvegarde un checkpoint après chaque fiche dans `Text2Image/evaluations/independent_holdout_v0_1/` sur Google Drive. En cas d'interruption, il peut reprendre les fiches restantes uniquement si l'empreinte des entrées, de l'adaptateur et du prompt système correspond au run initial. Il refuse de mélanger des runs, d'écraser des sorties ou de relancer un holdout déjà terminé.

Après sauvegarde des cinq prédictions, examiner séparément `reviewer_reference/independent_holdout_reference_v0.1.json`. Ne jamais téléverser ce fichier dans Colab ni l'inclure dans l'inférence.
