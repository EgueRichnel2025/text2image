# Prompt système du visual planner — v0.3.1

## Pourquoi cette version

Le run Kaggle v0.3 a montré que le prompt système long (4 528 caractères) poussait le modèle à violer le contrat de sortie malgré une réponse JSON complète : `factual_basis` devenait une chaîne au lieu d'une liste, `color_palette` parfois une liste au lieu d'une chaîne, et le `generation_prompt` était parfois rédigé en français. Le run a également produit une consigne de légende lisible contradictoire avec la politique sans texte.

La version v0.3.1 est un prompt plus court, organisé d'abord autour des types exacts du contrat. Elle conserve les principes de fidélité et de cohérence de la v0.3, mais explicite les types champ par champ.

## Contrat rappelé explicitement

- Chaînes non vides : `main_subject`, `scene`, `action`, `environment`, `composition`, `visual_style`, `mood_and_lighting`, `color_palette`.
- Listes de chaînes : `actors_and_objects`, `must_include`, `must_avoid`, `factual_basis`, `uncertainties`.
- `factual_basis` est toujours une liste, même si un seul fait est donné.
- Champs `rendering_constraints` : quatre chaînes (`aspect_ratio`, `text_policy`, `logo_policy`, `factual_policy`) ; `aspect_ratio` vaut `16:9`.
- Brief français ; prompt de génération anglais uniquement, un paragraphe d'au moins 150 caractères.
- Aucune alternative de composition, aucun logo ni texte lisible dans l'image de base.

## Règles maintenues

- Aucune inférence démographique non présente dans la fiche source.
- Une scène choisie et un nombre précis de personnes, cohérents dans tous les champs.
- Couleurs/matériaux dans `color_palette`, ambiance/lumière dans `mood_and_lighting`.
- Un prompt anglais qui reprend exactement la scène et la lumière du brief.

## Résultat d'évaluation et statut

Le run Kaggle v0.3.1 (version 5) a échoué sur les trois fiches au contrat structurel : `rendering_constraints` devenait une liste, `aspect_ratio` remontait à la racine, plusieurs champs requis disparaissaient et certaines réponses étaient tronquées. Le prompt v0.3.1 est donc conservé comme expérience historique, mais **n'est plus le prompt actif**. Le pipeline revient au prompt `original_v0.2`, qui correspond à l'adaptateur entraîné et avait passé la validation structurelle lors du run v0.2.

## Compatibilité et versioning

- `original_v0.2` et `grounded_coherence_v0.3` sont conservés pour la traçabilité.
- Prompt actif : `grounded_coherence_v0.3.1`.
- Base Qwen3-1.7B et adaptateur QLoRA v0.2.1 inchangés ; aucun entraînement n'est associé à cette mise à jour.
- La validation structurelle et la validation sémantique restent bloquantes en cas d'erreur.

## Évaluation

Le notebook `notebooks/kaggle/inference/v0_3_1/` exécute les trois mêmes fiches de développement sur T4. Il enregistre la version et l'empreinte SHA-256 du prompt actif, les sorties brutes, les rapports de validation et crée automatiquement une archive de récupération vérifiée.

Ce test ciblé mesure la régression observée sur le même mini-lot ; il ne constitue pas une évaluation indépendante ni une certification de fidélité factuelle.
