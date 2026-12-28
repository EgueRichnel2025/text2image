# Text2Image — Étude des modèles de génération (v0.3)

**Date de vérification : 27 décembre 2026**  
**Statut : shortlist proposée pour benchmark ; aucun modèle final sélectionné.**

## 1. Ce que nous cherchons

Le premier générateur d'EventLink doit produire automatiquement une image paysage 16:9 qui représente l'opportunité. L'image n'a pas à contenir de texte : le logo officiel sera ajouté après génération.

Critères :
- fidélité au brief visuel et à la fiche source ;
- bonne représentation de scènes humaines et d'activités ;
- rendu photo-réaliste crédible ou illustration réaliste adaptée au sujet ;
- respect de cadrages paysage ;
- licence permettant une utilisation commerciale claire ;
- poids et code disponibles ;
- possibilité de déploiement indépendant à terme ;
- coût et durée d'inférence acceptables ;
- chemin d'adaptation possible si les essais révèlent des limites.

**Licence privilégiée : Apache 2.0**, en respectant ses obligations de conservation des notices et les autres conditions applicables. L'existence de poids ouverts ne suffit pas à elle seule.

## 2. Distinction fondamentale : modèle d'inférence et modèle d'adaptation

Dans plusieurs familles, la version Turbo ou distillée est optimisée pour produire rapidement des images, alors que la version Base/non distillée conserve davantage de flexibilité pour le fine-tuning.

Nous ne devons donc pas supposer que le modèle idéal pour l'inférence est aussi le meilleur point de départ pour le fine-tuning.

## 3. Shortlist de génération pour le benchmark

| Modèle à tester | Rôle | Licence déclarée | Particularités utiles |
|---|---|---|---|
| FLUX.2 Klein 4B (distillé) — `black-forest-labs/FLUX.2-klein-4B` | Candidat d'inférence rapide | Apache 2.0 | 4 étapes d'inférence documentées ; text-to-image et édition ; ~13 Go de VRAM annoncés par BFL. |
| Z-Image-Turbo — `Tongyi-MAI/Z-Image-Turbo` | Challenger principal | Apache 2.0 | 6B paramètres ; 8 NFEs ; annoncé comme compatible avec des GPU grand public de 16 Go ; mise en avant du photoréalisme et de l'adhérence aux instructions. |

Les avantages qualitatifs ci-dessus sont les descriptions des éditeurs, pas nos propres résultats. Le gagnant sera déterminé par notre protocole sur les mêmes textes EventLink.

## 4. Modèles à garder en vue pour une adaptation éventuelle

### 4.1 FLUX.2 Klein 4B Base
Identifiant : `black-forest-labs/FLUX.2-klein-base-4B`.

- Licence Apache 2.0.
- Modèle 4B non distillé.
- Le fabricant le présente explicitement comme un point de départ pour fine-tuning et LoRA.
- Le fabricant indique environ 13 Go de VRAM pour tenir le modèle en mémoire, et sa FAQ évoque 12 Go VRAM et 32 Go de RAM système pour l'entraînement dans une configuration de référence.
- La fiche montre un exemple de génération 1024×1024 avec 50 étapes.

C'est un candidat de formation/adaptation, mais ses exigences doivent être testées sur le GPU Kaggle effectivement attribué. Les chiffres de mémoire publiés dépendent du script, de la résolution, de la précision et de l'optimisation.

### 4.2 Z-Image (modèle complet, non Turbo)
Identifiant : `Tongyi-MAI/Z-Image`.

- Licence Apache 2.0 déclarée sur la fiche officielle.
- Modèle complet non distillé, distinct de Turbo.
- Le projet le présente comme le modèle orienté diversité, styles, contrôle et fine-tuning.
- La fiche officielle recommande des résolutions de 512×512 à 2048×2048 et 28 à 50 étapes selon les paramètres.

Z-Image-Turbo est donné comme non fine-tunable dans le tableau officiel du projet ; pour un éventuel fine-tuning, le candidat à étudier est donc Z-Image complet et non Turbo, sous réserve de compatibilité de l'outillage.

## 5. Pourquoi le benchmark doit commencer sans LoRA

Notre priorité produit n'est pas d'imposer un style artificiel à chaque opportunité. La priorité est de représenter correctement son contenu, dans le format et avec le logo EventLink.

Nous devons donc commencer par :
1. construire un brief visuel structuré fidèle au texte ;
2. rédiger un prompt détaillé adapté à chaque modèle ;
3. générer avec les modèles pré-entraînés ;
4. évaluer les résultats.

Le fine-tuning LoRA ne sera déclenché que si les évaluations montrent des défauts systématiques que l'amélioration du brief, du prompt ou des paramètres ne permet pas de corriger. Cette méthode évite d'entraîner un modèle inutilement et permet de mesurer l'apport réel d'une adaptation.

## 6. Protocole de benchmark proposé

### Corpus
Commencer avec 15 à 20 vraies fiches EventLink, si possible variées :
- bourses ;
- formations ;
- stages et opportunités professionnelles ;
- hackathons ;
- conférences et événements.

Inclure des descriptions courtes, moyennes et longues. Les données devront être conservées avec leurs sources et droits d'utilisation.

### Comparaison
Pour chaque fiche :
1. produire une seule analyse structurée commune ;
2. produire un prompt compatible avec chaque modèle, sans changer les faits source ;
3. générer des images paysage 16:9 à une résolution commune prise en charge ;
4. enregistrer graines, paramètres, versions et temps d'exécution ;
5. évaluer les images sans logo ;
6. appliquer ensuite le même composant d'ajout du logo EventLink.

Pour évaluer les modèles, plusieurs graines peuvent être utilisées en interne. Cela ne signifie pas que l'utilisateur EventLink devra choisir entre plusieurs images.

### Critères de mesure
- fidélité au sujet ;
- présence des éléments importants ;
- cohérence de la scène ;
- absence de contradiction et de faits inventés ;
- qualité visuelle ;
- respect du cadrage ;
- temps d'inférence ;
- mémoire utilisée ;
- stabilité des résultats.

Des métriques automatiques et un jugement multimodal peuvent assister l'évaluation, mais une grille humaine sera utilisée sur les exemples de référence.

## 7. Contraintes Kaggle

La documentation Kaggle décrit notamment des sessions GPU avec P100 ou T4 x2, 29 Go de RAM et jusqu'à 12 heures par session, ainsi qu'un espace auto-sauvegardé de 20 Go. Les quotas GPU sont hebdomadaires et peuvent varier selon la demande.

Attention :
- deux T4 ne deviennent pas automatiquement une seule carte de 32 Go ;
- l'entraînement peut demander davantage de mémoire que l'inférence ;
- un P100 et une T4 n'ont pas les mêmes capacités et précisions prises en charge ;
- les poids, sorties et checkpoints doivent être copiés vers un stockage persistant avant la fin d'une session.

Le premier notebook doit détecter le GPU, la VRAM, la RAM, le disque et les versions CUDA/PyTorch avant de télécharger les poids.

## 8. Recommandation actuelle

Shortlist à benchmarker :
1. FLUX.2 Klein 4B distillé ;
2. Z-Image-Turbo.

Conserver séparément les modèles de base pour une éventuelle adaptation :
1. FLUX.2 Klein 4B Base ;
2. Z-Image complet.

Ne pas choisir le gagnant à partir des seules fiches officielles. Il faut exécuter les deux générateurs sur les mêmes fiches EventLink et mesurer le résultat.

## 9. Sources officielles consultées

### FLUX.2 Klein 4B distillé
- Fiche du modèle : https://huggingface.co/black-forest-labs/FLUX.2-klein-4B
- Vue d'ensemble BFL : https://docs.us.bfl.ai/flux_2/flux2_overview

### FLUX.2 Klein 4B Base
- Fiche du modèle : https://huggingface.co/black-forest-labs/FLUX.2-klein-base-4B
- FAQ officielle sur licence et matériel : https://help.bfl.ai/articles/7108141705-can-i-run-or-fine-tune-flux-2-klein-locally

### Z-Image
- Z-Image-Turbo : https://huggingface.co/Tongyi-MAI/Z-Image-Turbo
- Z-Image complet : https://huggingface.co/Tongyi-MAI/Z-Image
- Dépôt officiel : https://github.com/Tongyi-MAI/Z-Image

### Kaggle
- Notebooks et spécifications : https://www.kaggle.com/docs/notebooks
- Utilisation efficace du GPU : https://www.kaggle.com/docs/efficient-gpu-usage

## 10. Limites et points ouverts

- Le benchmark doit confirmer la qualité sur les catégories et textes réellement présents dans EventLink.
- La capacité effective d'inférence sur Kaggle dépendra du GPU attribué et de l'optimisation.
- Le coût de service en production n'est pas encore étudié.
- La méthode d'adaptation éventuelle dépendra des défauts identifiés et des modèles Base disponibles.
- La licence et les restrictions des versions exactes devront être revérifiées avant tout déploiement.
