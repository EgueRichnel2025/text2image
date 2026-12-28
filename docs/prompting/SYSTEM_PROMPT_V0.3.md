# Prompt système du visual planner — v0.3

## Objectif

La version v0.3 remplace le prompt système v0.2 à l'inférence. Elle vise les erreurs constatées sur la T4 le 28 décembre 2026 : attribution démographique non étayée, confusion entre contenu dessiné et logo, cardinalité incohérente, description de lumière contradictoire et répétitions.

Le contrat JSON ne change pas. Le modèle reste Qwen3-1.7B avec l'adaptateur QLoRA v0.2.1 ; aucun réentraînement n'est associé à cette évolution de prompt.

## Règles ajoutées

1. **Ancrage démographique :** ne pas inférer genre, nationalité, origine, âge ou apparence. Employer une description neutre lorsque la source ne précise pas l'attribut.
2. **Scène unique :** si la source autorise un individu ou une équipe, sélectionner une option. Décrire le nombre de personnes, puis maintenir ce choix dans le sujet, la scène, les acteurs, la composition et le prompt anglais.
3. **Logos et texte :** aucun logo dans `must_include` ni dans l'image générée. Les marques sont exclues de la base générée ; un éventuel logo officiel ne peut être ajouté qu'en compositing séparé depuis un fichier fourni et validé.
4. **Palette et lumière :** `color_palette` contient les couleurs et matériaux seulement. `mood_and_lighting` contient l'ambiance et la lumière. Le prompt anglais reprend la même lumière.
5. **Prompt final :** un paragraphe anglais qui décrit la même scène, sans alternatives, détails inventés ni répétitions.

## Compatibilité

- Ancien prompt conservé : `original_v0.2`.
- Prompt actif : `grounded_coherence_v0.3`.
- Contrat de sortie : inchangé, trois clés racines (`visual_brief`, `generation_prompt`, `rendering_constraints`).
- Validateur sémantique : toujours actif après la validation structurelle ; les erreurs restent bloquantes.

## Évaluation

Le notebook `notebooks/kaggle/inference/v0_2_0/` exécute les trois mêmes fiches de développement que le run précédent. Il enregistre la version et l'empreinte SHA-256 du prompt actif, les sorties brutes, les rapports sémantiques et un paquet de récupération vérifié. Cette comparaison ciblée sert au diagnostic ; elle ne remplace pas une évaluation sur des fiches indépendantes.
