# Prompt système du visual planner — v0.4.1

## Objectif

`grounded_coherence_v0.4.1` conserve le modèle Qwen3-1.7B et l'adaptateur QLoRA v0.2.1. Cette révision rétablit explicitement le contrat JSON original, ajoute un squelette de structure complet et clarifie les règles de composition, de neutralité démographique, de logos et d'éclairage.

Ce prompt est un candidat d'inférence. Il n'a pas été utilisé pour réentraîner l'adaptateur.

## Contrat structurel non négociable

- Les seules clés racines sont `visual_brief`, `generation_prompt` et `rendering_constraints`.
- `visual_brief` est un objet avec exactement 13 champs. Les champs textuels sont des chaînes non vides ; `actors_and_objects`, `must_include`, `must_avoid`, `factual_basis` et `uncertainties` sont des listes de chaînes.
- `generation_prompt` est une chaîne en anglais d'au moins 150 caractères.
- `rendering_constraints` est un objet, jamais une liste, contenant exactement quatre chaînes : `aspect_ratio`, `text_policy`, `logo_policy` et `factual_policy`.
- `aspect_ratio` vaut exactement `16:9` et reste dans `rendering_constraints`, jamais à la racine.
- Aucune clé ne peut être ajoutée ou omise ; aucune citation double non échappée n'est admise dans une valeur JSON.

## Récupération contrôlée

Si la première sortie échoue à `validate_visual_plan`, le pipeline peut demander au même modèle et au même adaptateur jusqu'à deux réparations structurelles. Chaque sortie est sauvegardée séparément et revalidée intégralement. Une réparation n'est jamais acceptée implicitement. Si les deux tentatives échouent, le plan reste bloqué. Les contrôles sémantiques et la revue factuelle humaine restent obligatoires ; aucune image ne peut être générée avant approbation factuelle.

## Limites

La reprise corrige une sortie au niveau du format, mais ne prouve pas la véracité de son contenu. Toute modification issue de la réparation doit encore passer les validations sémantiques et factuelles existantes.
