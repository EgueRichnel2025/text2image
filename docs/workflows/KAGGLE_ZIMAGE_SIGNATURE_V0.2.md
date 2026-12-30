# Exécution Kaggle Z-Image-Turbo + signature EventLink — revue visuelle V0.2

## Objet

Deuxième génération TI-OPP-005, isolée de V0.1, après constat d'un robot parasite à l'extrême gauche et de graphismes d'écran proches de pseudo-texte. Le prompt v0.3.1-human-visual-revision impose exactement cinq personnages humains, interdit explicitement robots/mascottes/mannequins et limite tous les écrans à des formes géométriques abstraites sans glyphes.

## Traçabilité

- Le prompt de base est `data/benchmark/prompts_pilot_v0.3.json`.
- Une copie modifiée est écrite dans l'espace de sortie : `prompt_override_ti_opp_005_v0_2.json`.
- La modification est manuelle et ne valide pas le planificateur QLoRA.
- Seed : `20261233`.
- Modèle : `Tongyi-MAI/Z-Image-Turbo`, révision Hugging Face résolue et épinglée au runtime.
- Dimensions : 1024×576, 9 étapes, guidance 0.0.
- Signature : icône officielle EventLink en bas à droite, compositing déterministe.
- Le PNG brut et le PNG signé sont conservés séparément.

## Résultat et statut

Le résultat reste `research_baseline_not_approved`, `publication_ready=false`. Une revue visuelle humaine doit vérifier en particulier : exactement cinq personnes, aucun robot/mascotte à aucun bord de l'image, aucune pseudo-écriture sur les écrans, scène unique, bon rendu 16:9, et signature exacte. La revue factuelle et la vérification de la source d'opportunité restent séparées.

## Téléchargement

La dernière cellule vérifie et liste les membres du ZIP puis affiche un lien `FileLink` relatif directement cliquable. Archive : `text2image_eventlink_zimage_signature_v0_2.zip`.
