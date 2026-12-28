# Contrats JSON du visual planner

Le contrat Python de référence est text2image.planner.contracts.

## Objet de sortie attendu

L'objet racine possède exactement trois clés : visual_brief, generation_prompt et rendering_constraints.

Le brief comprend treize clés : sujet principal, scène, acteurs/objets, action, environnement, composition, style visuel, ambiance/lumière, palette, éléments à inclure, éléments à éviter, base factuelle et incertitudes.

actors_and_objects, must_include, must_avoid, factual_basis et uncertainties sont des listes de chaînes. Les autres valeurs du brief sont des chaînes.

Le prompt image est une chaîne en anglais. Les contraintes de rendu comprennent exactement aspect_ratio, text_policy, logo_policy et factual_policy, avec aspect_ratio = 16:9.

## Limites

Le contrôle de schéma ne vérifie pas la vérité des faits. La fidélité nécessite une comparaison avec la source d'opportunité et une revue dédiée.
