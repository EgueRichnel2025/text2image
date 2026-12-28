# Text2Image — Étude des modèles de génération (v0.2)

**Date de vérification : 27 décembre 2026**  
**Statut : étude documentaire actualisée ; aucun modèle final sélectionné.**

## 1. Critères de choix

Le modèle doit :
- produire des scènes fidèles aux prompts détaillés ;
- gérer des images paysage 16:9 ;
- être accessible avec des poids ouverts ;
- permettre l'adaptation par LoRA ou une méthode équivalente ;
- avoir une licence compatible avec la diffusion d'images dans EventLink ;
- être entraînable dans un environnement distant raisonnablement accessible ;
- disposer d'un écosystème logiciel exploitable (Diffusers, code officiel, scripts d'entraînement).

La licence est un critère de sélection, pas un détail administratif : un modèle de recherche ou à usage non commercial ne doit pas devenir automatiquement le moteur d'un produit diffusé.

## 2. Candidats étudiés

| Candidat | Atouts | Licence / réserve | Rôle proposé |
|---|---|---|---|
| FLUX.2 Klein 4B Base | 4B paramètres, text-to-image et édition, checkpoint Base non distillé prévu pour fine-tuning/LoRA, intégration Diffusers. | Apache 2.0 ; BFL documente une utilisation commerciale. Besoin matériel à vérifier sur Kaggle. | Premier candidat à tester. |
| FLUX 3 Image Klein Base | 5,6B paramètres, génération et édition, références multiples, guidage par boîtes, prompt upsampler, Base prévu pour LoRA. | FLUX Kommunity License : usage commercial soumis à des conditions spécifiques et à une exception pour certains utilisateurs qualifiés. | Comparateur de qualité, sous réserve des conditions d'utilisation. |
| Qwen-Image-2.1 | 7B paramètres, génération text-to-image, plusieurs ratios dont 16:9, édition et rendu de texte. | Qwen Research License Agreement ; vérifier les conditions avant toute utilisation commerciale. | Comparateur exploratoire, pas retenu par défaut pour la production. |

## 3. Analyse des candidats

### 3.1 FLUX.2 Klein 4B Base

La fiche officielle Hugging Face indique Apache 2.0, 4 milliards de paramètres, génération à partir du texte, édition multi-référence et un checkpoint Base non distillé destiné notamment au fine-tuning et à LoRA. La fiche indique environ 13 Go de VRAM pour le modèle et cite des GPU de classe RTX 3090/4070 ou supérieurs pour une exécution confortable.

La documentation de Black Forest Labs indique :
- 4B sous Apache 2.0 ;
- modèle Base comme point de départ pour le fine-tuning ;
- environ 12 Go de VRAM et 32 Go de RAM pour entraîner le 4B.

Un tutoriel Hugging Face consacré à un workflow ai-toolkit annonce néanmoins qu'un entraînement LoRA complet peut approcher 24 Go de VRAM. Ces chiffres ne décrivent pas nécessairement le même script, les mêmes réglages ni le même niveau d'optimisation. Il faut donc mesurer la mémoire avec notre configuration précise, et ne pas promettre que chaque session Kaggle pourra entraîner le modèle.

**Pourquoi le tester en premier :** c'est actuellement le candidat le plus simple à défendre du point de vue de la licence, de la personnalisation et de l'intégration produit EventLink.

### 3.2 FLUX 3 Image Klein Base

La fiche officielle décrit un modèle de 5,6B paramètres, capable de text-to-image, d'édition et d'utilisation de jusqu'à 10 images de référence. Le checkpoint Base est destiné au fine-tuning et à LoRA.

La documentation recommande un prompt upsampler qui transforme une requête courte en description complète de scène. Cela correspond bien à notre architecture « brief structuré → prompt développé ».

La licence FLUX Kommunity est plus conditionnelle qu'Apache 2.0 : la fiche mentionne l'utilisation non commerciale et une exception de sortie commerciale pour les utilisateurs qualifiés, sous réserve des conditions. Il faut lire le texte intégral avant de l'envisager en production.

### 3.3 Qwen-Image-2.1

La fiche officielle décrit un modèle de 7B paramètres et indique une licence Qwen Research License Agreement. Elle documente des ratios pris en charge, dont 16:9, avec une résolution native indiquée dans le modèle. Cette prise en charge native du paysage est utile pour notre cas EventLink.

La licence doit être examinée avant tout usage commercial. Il ne faut pas déduire d'une fiche « open weights » une autorisation commerciale sans restriction.

## 4. Compatibilité Kaggle : point de vigilance

La documentation Kaggle consultée indique, à titre de ressources documentées :
- GPU P100 ou double T4 selon l'environnement disponible ;
- environ 29 Go de RAM pour les configurations GPU citées ;
- sessions notebook pouvant aller jusqu'à 12 heures ;
- environ 20 Go de disque auto-sauvegardé dans `/kaggle/working` ;
- quota GPU hebdomadaire limité, généralement autour de 30 heures ou davantage selon l'offre et la demande.

La disponibilité effective varie. De plus, deux GPU T4 ne forment pas automatiquement une seule mémoire vidéo de 32 Go : le code et la stratégie distribuée doivent être adaptés.

**Conséquence :** Kaggle est bien notre environnement cible, mais il faut séparer :
1. exécution d'inférence pour tester les modèles ;
2. entraînement LoRA, dont la faisabilité mémoire et temps doit être vérifiée ;
3. sauvegarde des poids, checkpoints, logs et résultats hors de l'espace temporaire de session.

Si le GPU gratuit attribué ne convient pas à l'entraînement, on pourra d'abord exécuter les tests de génération et d'évaluation, puis optimiser le pipeline d'entraînement avant de reconsidérer l'accès matériel. Aucun service payant n'est présumé nécessaire.

## 5. Benchmark proposé

Le benchmark doit comparer les candidats avec les mêmes fiches EventLink et les mêmes briefs visuels.

### Jeu de test initial
Préparer une collection de fiches représentatives : bourses, stages, formations, hackathons et conférences, avec des descriptions courtes, moyennes et longues.

### Protocole
Pour chaque texte :
1. produire un brief structuré commun ;
2. générer des prompts compatibles avec chaque modèle ;
3. produire des images au même ratio 16:9 et à une résolution comparable, selon ce que chaque modèle supporte ;
4. conserver graine et paramètres ;
5. évaluer l'image sans logo puis l'image finale avec logo ajouté par composition.

### Critères
- fidélité au sujet de l'opportunité ;
- présence des éléments importants ;
- cohérence de la scène ;
- absence de contradiction ou d'informations inventées ;
- qualité et lisibilité du rendu ;
- cohérence de cadrage en 16:9 ;
- facilité d'adaptation et de déploiement ;
- coût en temps GPU et contraintes mémoire ;
- compatibilité de licence.

Les scores automatiques (similarité texte-image, jugement multimodal) seront complétés par une évaluation humaine. Aucun score unique ne doit décider du gagnant.

## 6. Recommandation de travail

**Proposer FLUX.2 Klein 4B Base comme premier candidat de référence, sans le déclarer gagnant avant les essais.**

Comparer ensuite au moins un autre modèle dont les droits sont compatibles avec l'usage visé. Les modèles à licence conditionnelle peuvent être inclus dans une comparaison exploratoire, mais doivent rester exclus du chemin de production tant que les droits n'ont pas été vérifiés.

## 7. Sources primaires

- FLUX.2 Klein 4B Base — fiche officielle : https://huggingface.co/black-forest-labs/FLUX.2-klein-base-4B
- FAQ Black Forest Labs sur l'exécution et le fine-tuning : https://help.bfl.ai/articles/7108141705-can-i-run-or-fine-tune-flux-2-klein-locally
- Dépôt officiel FLUX.2 : https://github.com/black-forest-labs/flux2
- Guide LoRA Hugging Face / Black Forest Labs : https://huggingface.co/blog/black-forest-labs/flux-2-klein-lora
- FLUX 3 Image Klein Base — fiche officielle : https://huggingface.co/black-forest-labs/flux-3-image-klein-base
- Qwen-Image-2.1 — fiche officielle : https://huggingface.co/Qwen/Qwen-Image-2.1
- Kaggle — documentation des notebooks : https://www.kaggle.com/docs/notebooks
- Kaggle — utilisation des GPU : https://www.kaggle.com/docs/efficient-gpu-usage

## 8. Décisions attendues

1. Confirmer ou non FLUX.2 Klein 4B Base comme premier candidat de benchmark (pas comme choix final).
2. Définir si les comparateurs à licence conditionnelle peuvent être évalués uniquement à des fins de recherche, ou si le benchmark doit rester limité aux licences permissives.
3. Définir le comportement attendu côté EventLink : une image générée directement ou plusieurs variantes parmi lesquelles choisir.

