# Contrats JSON du visual planner

Le contrat Python de référence est text2image.planner.contracts.

## Objet de sortie attendu

L'objet racine possède exactement trois clés : visual_brief, generation_prompt et rendering_constraints.

Le brief comprend treize clés : sujet principal, scène, acteurs/objets, action, environnement, composition, style visuel, ambiance/lumière, palette, éléments à inclure, éléments à éviter, base factuelle et incertitudes.

actors_and_objects, must_include, must_avoid, factual_basis et uncertainties sont des listes de chaînes. Les autres valeurs du brief sont des chaînes.

Le prompt image est une chaîne en anglais. Les contraintes de rendu comprennent exactement aspect_ratio, text_policy, logo_policy et factual_policy, avec aspect_ratio = 16:9.

## Validation sémantique déterministe

Après validation structurelle, `text2image.planner.semantic_validation.validate_visual_plan_semantics` contrôle un ensemble volontairement limité de contradictions à haut niveau de confiance :

- attribut de genre explicite absent de la fiche source ;
- logo demandé dans le brief ou le prompt alors que la politique réserve les logos au compositing ;
- désaccord entre le brief et le prompt anglais sur la présence d'une personne seule ou d'un groupe ;
- consignes d'éclairage rangées dans la palette de couleurs ou contradictoires entre brief et prompt ;
- répétition exacte de certaines expressions dans le prompt anglais.

Chaque résultat porte un code, une sévérité (`error` ou `warning`), un message et les champs concernés. Les erreurs bloquent l'export du prompt ; les avertissements sont conservés dans `semantic_validation.json` et la revue humaine. Le validateur est déterministe et fondé sur des règles lexicales : il ne comprend pas toute la sémantique d'une scène et ne vérifie pas la vérité des faits.

## Limites

Ni le contrôle de schéma ni les règles sémantiques ne certifient la vérité des faits. La fidélité nécessite une comparaison avec la source d'opportunité et une revue humaine dédiée.
