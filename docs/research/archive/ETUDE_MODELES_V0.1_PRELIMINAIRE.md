# Text2Image — Étude préliminaire des modèles (v0.1)

**Statut : comparaison documentaire, non benchmarkée.**  
**Date : 27 décembre 2026**

## 1. Critères de sélection

Les modèles seront comparés selon :
- qualité et fidélité au prompt ;
- capacité à représenter des scènes complexes ;
- possibilités de génération text-to-image ;
- poids ouverts et possibilité de fine-tuning ;
- licence et possibilité d'utilisation commerciale ;
- mémoire GPU requise ;
- qualité de l'écosystème (Diffusers, scripts, exemples, quantification) ;
- coût réel des essais et de l'entraînement.

## 2. Candidats repérés

| Modèle | Intérêt pour Text2Image | Points de vigilance |
|---|---|---|
| FLUX.2 Klein 4B Base | Candidat de référence pour le premier benchmark ; variante 4B, poids ouverts, génération depuis texte et base non distillée destinée au fine-tuning. | Entraînement documenté à partir de 12 Go de VRAM et 32 Go de RAM. Il faudra un GPU distant. |
| FLUX 3 Image Klein Base | Candidat plus récent ; text-to-image, édition et composition avec références ; checkpoint Base prévu pour fine-tuning. | Licence FLUX Kommunity avec conditions spécifiques ; charge mémoire élevée (jusqu'à 31 Go de VRAM en BF16 dans les mesures publiées, hors prompt upsampler). |
| Qwen-Image-2.1 | Modèle 7B ; génération et édition, transparence native, amélioration du rendu de texte et gestion de références. | Licence Qwen Research License Agreement : vérifier les droits précis avant tout usage commercial ; exigences matérielles à mesurer. |

## 3. Première lecture

### FLUX.2 Klein 4B Base
Black Forest Labs indique que FLUX.2 Klein 4B est sous Apache 2.0 et que les variantes Base non distillées sont les versions adaptées au fine-tuning. Le fabricant indique 12 Go de VRAM et 32 Go de RAM pour entraîner Klein 4B. Cela en fait un candidat de départ intéressant pour étudier une adaptation dans un environnement distant.

### FLUX 3 Image Klein Base
Ce modèle plus récent possède un checkpoint Base prévu pour le fine-tuning et un prompt upsampler séparé. La fiche technique indique un pic de 31 Go de VRAM en BF16 pour le modèle seul à 1024×1024, et précise que le prompt upsampler ajoute une charge importante. Sa licence est plus conditionnelle que l'Apache 2.0 : elle ne doit pas être considérée comme une autorisation commerciale générale.

### Qwen-Image-2.1
Ce modèle de 7 milliards de paramètres est intéressant pour ses fonctions de génération et d'édition, notamment la transparence et le rendu de texte. Sa fiche Hugging Face affiche la Qwen Research License Agreement. Il reste candidat de comparaison, mais ses conditions d'usage doivent être lues avant d'envisager une intégration commerciale.

## 4. Recommandation provisoire

**Ne pas choisir définitivement un modèle sur la seule base de sa fiche technique.**

Proposition de benchmark :
1. FLUX.2 Klein 4B Base comme premier candidat, notamment pour la licence Apache 2.0 et les possibilités d'adaptation documentées.
2. FLUX 3 Image Klein Base comme candidat de comparaison qualité, sous réserve de l'analyse de sa licence et des ressources disponibles.
3. Qwen-Image-2.1 comme candidat complémentaire, sous réserve des conditions de la licence Qwen Research.

Cette liste est une sélection pour les essais, pas une validation de modèle. La disponibilité d'un GPU distant, les coûts et les résultats sur notre propre jeu de textes devront guider la décision finale.

## 5. Sources primaires

- FLUX.2 Klein — FAQ officielle (licence, entraînement et matériel) : https://help.bfl.ai/articles/7108141705-can-i-run-or-fine-tune-flux-2-klein-locally
- Dépôt officiel FLUX.2 : https://github.com/black-forest-labs/flux2
- FLUX 3 Image Klein Base — fiche modèle : https://huggingface.co/black-forest-labs/flux-3-image-klein-base
- FLUX 3 Image Klein — annonce officielle : https://bfl.ai/blog/flux-3-image-klein
- Qwen-Image-2.1 — fiche modèle : https://huggingface.co/Qwen/Qwen-Image-2.1

## 6. Limites de cette étude

- Les chiffres publiés par les éditeurs ne constituent pas un benchmark indépendant.
- Les résultats peuvent varier selon la résolution, le nombre d'étapes, la quantification et le pipeline.
- La licence doit être vérifiée dans sa version complète au moment du choix.
- Aucun modèle n'a encore été téléchargé, exécuté ou comparé sur notre jeu de tests.
