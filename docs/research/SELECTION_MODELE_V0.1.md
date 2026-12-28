# Text2Image — Sélection du générateur par défaut (v0.1)

**Date : 27 décembre 2026**  
**Statut : choix documentaire validé pour la baseline ; validation visuelle sur les opportunités EventLink encore à réaliser.**

## 1. Décision

Le générateur par défaut de la première baseline Text2Image est **Z-Image-Turbo** (Tongyi-MAI/Z-Image-Turbo).

Ce choix privilégie la qualité visuelle annoncée et le suivi des instructions, plutôt que la vitesse maximale. Il remplace la comparaison systématique de deux modèles comme prochaine étape de développement. FLUX.2 Klein 4B est conservé comme solution alternative à réexaminer si Z-Image-Turbo ne satisfait pas les exigences après génération et revue visuelle.

**Important :** cette sélection repose sur les documentations officielles consultées. Aucune comparaison d'images n'a été menée à terme ; nous ne prétendons donc pas que Z-Image-Turbo a déjà gagné un benchmark interne.

## 2. Comparaison ciblée des deux candidats

| Critère | Z-Image-Turbo | FLUX.2 Klein 4B |
|---|---|---|
| Éditeur | Tongyi Lab / Alibaba | Black Forest Labs |
| Paramètres | 6 milliards | 4 milliards |
| Licence déclarée | Apache 2.0 | Apache 2.0 |
| Qualité visuelle annoncée par le projet | « Very High » | Modèle compact orienté vitesse et génération à fort volume |
| Force mise en avant | Photoréalisme, respect des instructions, rendu bilingue anglais/chinois | Inférence rapide, génération et édition multi-référence |
| Réglage d'inférence | 9 appels Diffusers, soit 8 passages DiT effectifs ; guidance 0 | 4 étapes ; guidance 1.0 |
| Mémoire annoncée | Adapté à des GPU grand public de 16 Go | Environ 13 Go selon la fiche/documentation BFL |
| Édition d'images | Ce checkpoint Turbo est présenté comme générateur ; autres variantes dédiées à l'édition | Génération et édition dans la même pipeline, jusqu'à 4 images de référence |
| Diversité annoncée | Faible pour la variante Turbo | La variante Klein distillée privilégie la vitesse ; les Base non distillées ont davantage de diversité |

Les descriptions de qualité sont celles des éditeurs et ne constituent pas des mesures indépendantes faites sur notre corpus.

## 3. Pourquoi Z-Image-Turbo correspond au premier besoin EventLink

Le besoin initial est de générer automatiquement une seule image 16:9 qui représente correctement le thème d'une bourse, d'un stage, d'une formation, d'un hackathon ou d'un événement. Le modèle doit avant tout produire une scène crédible et suivre le brief ; la variation créative entre plusieurs sorties n'est pas le besoin principal du parcours normal.

La documentation de Z-Image-Turbo annonce une qualité visuelle « Very High », met en avant le photoréalisme et l'adhérence aux instructions, et classe le modèle parmi les générateurs open-source très performants selon les évaluations citées par son éditeur. Son faible niveau de diversité est un compromis acceptable pour une première baseline qui rend une image unique par fiche, mais il devra être vérifié lors de la revue humaine.

Le modèle est également sous Apache 2.0, en cohérence avec la préférence de licence du projet. Il est annoncé comme tenant sur des GPU grand public de 16 Go. Notre machine locale (MX550, 2 Go VRAM) n'est pas adaptée ; l'inférence devra donc être exécutée sur une ressource distante disposant d'assez de mémoire, par exemple un GPU T4 16 Go si la session Kaggle est effectivement attribuée.

## 4. Configuration de référence

| Paramètre | Valeur retenue |
|---|---|
| Identifiant | Tongyi-MAI/Z-Image-Turbo |
| Pipeline Diffusers | ZImagePipeline |
| Précision | bfloat16 si prise en charge, sinon float16 |
| num_inference_steps | 9 (8 passages DiT effectifs, selon la model card) |
| guidance_scale | 0.0 |
| negative_prompt | Aucun |
| Dimensions de départ | 1024 × 576 |
| Ratio | 16:9 |
| Offload | enable_model_cpu_offload() sur les GPU à mémoire limitée |
| Nombre en production EventLink | Une seule image par opportunité |
| Logo EventLink | Composition déterministe après génération ; jamais demandé au générateur |

Le modèle officiel donne un exemple carré 1024 × 1024. Notre sortie 1024 × 576 est une cible produit 16:9, divisible par 16 ; elle doit être contrôlée au premier test sur le GPU cible. Si la taille ou le ratio est rejeté par la pipeline, ne pas déformer l'image : adapter la stratégie de cadrage en conservant un rendu final 16:9.

Le prompt reste une description naturelle détaillée du brief. Il ne faut pas transmettre de prompt négatif au Turbo. Les informations factuelles inconnues restent absentes du prompt.

## 5. Limites et garde-fous

- Le tableau officiel classe la diversité de Z-Image-Turbo comme faible ; ne pas interpréter deux graines différentes comme un moyen garanti d'obtenir de grandes variations.
- Le modèle est indiqué comme non fine-tunable dans le tableau officiel du projet. Si un LoRA devient nécessaire, étudier séparément le modèle Z-Image complet (non Turbo) et vérifier l'outillage ainsi que la licence avant tout entraînement.
- Les 8 passages internes ne signifient pas que la génération sera instantanée sur un T4 : les temps réels seront mesurés.
- Les affirmations de classement et de qualité publiées par l'éditeur ne remplacent pas une évaluation sur les images et catégories EventLink.
- Le logo et toute typographie de marque restent ajoutés après génération par le pipeline de composition.
- Les images sont évaluées sans logo afin d'isoler la qualité du générateur.

## 6. Prochaine validation empirique

La suite immédiate n'est plus de faire tourner deux modèles en parallèle. Il faut :

1. exécuter un test Z-Image-Turbo sur TI-OPP-001 sur un GPU distant disponible ;
2. vérifier le téléchargement des poids, la compatibilité du pipeline, la VRAM, les dimensions de sortie et le temps d'inférence ;
3. inspecter l'image à l'œil selon le brief et la grille humaine existante ;
4. si le test est acceptable, générer le lot pilote de 20 images avec la même configuration ;
5. examiner les résultats avant tout fine-tuning ou intégration EventLink.

Le notebook comparatif FLUX/Z-Image précédemment soumis à Kaggle est un ancien essai en attente. Il n'est plus un prérequis de développement et ne doit pas entraîner de nouvelles soumissions concurrentes.

## 7. Sources officielles consultées

- Model card Z-Image-Turbo : https://huggingface.co/Tongyi-MAI/Z-Image-Turbo
- Dépôt officiel Tongyi-MAI : https://github.com/Tongyi-MAI/Z-Image
- Model card FLUX.2 Klein 4B : https://huggingface.co/black-forest-labs/FLUX.2-klein-4B
- Vue d'ensemble officielle FLUX.2 : https://docs.us.bfl.ai/flux_2/flux2_overview
- Notebook Diffusers Z-Image : https://huggingface.co/docs/diffusers/main/en/api/pipelines/z_image
