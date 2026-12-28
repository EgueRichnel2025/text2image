# Text2Image — Conception technique (v0.2)

**Statut : conception mise à jour avec les validations du 27 décembre 2026.**  
**Date : 27 décembre 2026**

## 1. Vision et premier terrain d'application

Text2Image doit transformer le contenu d'un texte en une image pertinente, cohérente et exploitable.

Le premier terrain d'application est **EventLink** : lorsqu'une opportunité (bourse, stage, formation, hackathon, conférence, etc.) ne possède pas de visuel, Text2Image doit pouvoir en générer un à partir de son titre et de sa description.

Le système devra ensuite pouvoir être généralisé à d'autres catégories de textes et d'usages. Cette généralisation ne fait pas partie du premier périmètre fonctionnel.

## 2. Objectifs du premier système

À partir d'une fiche d'opportunité, le système devra :
- comprendre le thème et les informations importantes ;
- identifier les éléments qui peuvent être représentés visuellement ;
- séparer les faits présents dans la fiche des choix artistiques ;
- produire un **brief visuel structuré** ;
- transformer ce brief en un ou plusieurs prompts adaptés au modèle d'image utilisé ;
- générer une image ;
- évaluer la cohérence de l'image avec la fiche originale ;
- conserver les données nécessaires pour reproduire et analyser la génération.

Le système ne doit pas inventer des dates, lieux, organisations, partenaires, logos, récompenses ou personnes réelles qui ne sont pas confirmés dans la fiche.

## 3. Architecture fonctionnelle proposée

### A. Entrée et normalisation
Entrées principales : titre et description de l'opportunité. Des champs supplémentaires (catégorie, organisation, lieu, public cible, langue ou URL source) pourront être transmis lorsqu'ils sont disponibles.

Le texte est nettoyé sans supprimer les faits importants. Les champs absents restent inconnus : ils ne doivent pas être complétés par invention.

### B. Compréhension du texte
Un modèle de langage ou un composant de compréhension extrait les informations dans un format structuré, par exemple :
- catégorie de l'opportunité ;
- sujet et objectif ;
- domaine (IA, agriculture, entrepreneuriat, climat, etc.) ;
- public cible ;
- acteurs ou objets mentionnés ;
- contexte et environnement pertinents ;
- faits à préserver ;
- informations absentes ou incertaines.

Cette extraction constitue une représentation fidèle du contenu source. Elle n'est pas encore le prompt envoyé au générateur d'images.

### C. Planification visuelle et construction du prompt
C'est une étape centrale de Text2Image.

À partir de l'analyse structurée, le système construit un **brief visuel structuré**. Ce brief décrit ce que l'image doit représenter avant d'être converti en prompt en langage naturel adapté au modèle de génération.

Structure de départ envisagée :

| Champ | Rôle |
|---|---|
| `main_subject` | Sujet visuel principal |
| `scene` | Scène ou situation à représenter |
| `actors_and_objects` | Personnes, objets et éléments utiles |
| `action` | Ce qui se passe dans l'image |
| `environment` | Lieu ou contexte visuel |
| `composition` | Cadrage, point de vue et organisation |
| `visual_style` | Photographie, illustration, rendu 3D, affiche éditoriale, etc. |
| `mood_and_lighting` | Ambiance et éclairage |
| `color_palette` | Palette ou contraintes de couleurs |
| `must_include` | Éléments visuels indispensables |
| `must_avoid` | Éléments à éviter |
| `text_policy` | Règles concernant le texte visible dans l'image |
| `aspect_ratio` | Format de sortie souhaité |

Cette structure sera affinée au cours des expériences. Elle devra rester indépendante du générateur choisi.

Le système transformera ensuite le brief en :
1. un **prompt positif** décrivant précisément l'image attendue ;
2. un **prompt négatif** lorsque le modèle le prend en charge ;
3. des paramètres de génération (format, résolution, graine, etc.).

Le style visuel est donc bien contrôlé par le prompt. Il pourra être proposé par le planificateur en fonction du contenu, mais les règles de sélection du style et l'éventuelle possibilité de le choisir manuellement restent à définir. Il ne s'agit pas de laisser le générateur improviser sans consignes.

### D. Génération d'image
Le générateur reçoit le prompt préparé et les paramètres. Le premier prototype utilisera un modèle pré-entraîné. Le choix du modèle final sera fait à partir d'un benchmark sur des fiches EventLink représentatives.

### E. Évaluation de l'image
L'image est évaluée par rapport :
- au texte original ;
- aux faits extraits ;
- au brief visuel structuré.

Critères initiaux :
- pertinence par rapport au sujet ;
- présence des éléments attendus ;
- cohérence de la scène ;
- absence de contradiction avec le texte ;
- qualité visuelle ;
- absence d'éléments factuels inventés.

Les évaluations automatiques (similarité texte-image ou jugement multimodal) seront comparées à des évaluations humaines. Aucune métrique unique ne sera considérée comme preuve suffisante de fidélité.

### F. Sauvegarde et traçabilité
Pour chaque génération, conserver autant que possible :
- identifiant et source de la fiche EventLink ;
- texte source ;
- extraction structurée ;
- brief visuel ;
- prompt positif et négatif ;
- modèle et version ;
- paramètres et graine aléatoire ;
- image générée ;
- scores automatiques ;
- retours et validation humaine.

## 4. Exemple simplifié de transformation

**Texte source fictif :**

« Bourse de formation en intelligence artificielle destinée aux étudiants africains. Le programme comprend des cours pratiques et des projets encadrés. »

**Analyse du contenu :**
- type : bourse / formation ;
- sujet : apprentissage de l'intelligence artificielle ;
- public : étudiants africains ;
- activités confirmées : cours pratiques et projets encadrés ;
- faits à ne pas inventer : nom d'université, montant de la bourse, lieu, dates ou partenaires.

**Brief visuel structuré (exemple de travail, non figé) :**
- sujet : groupe d'étudiants participant à une formation en IA ;
- action : collaboration autour d'un projet informatique ;
- environnement : espace de formation moderne ;
- composition : scène horizontale, groupe au premier plan, éléments informatiques visibles ;
- style : à déterminer par la règle de direction artistique retenue ;
- à éviter : logos inventés, textes illisibles, diplômes ou récompenses non mentionnés.

**Prompt produit :** une description visuelle fluide générée à partir de tous les champs ci-dessus. Le prompt final dépendra du modèle choisi.

Cet exemple montre pourquoi Text2Image doit produire un brief structuré avant de rédiger le prompt : il devient possible de contrôler, inspecter et améliorer chaque décision visuelle.

## 5. Stratégie de développement et d'entraînement

### Phase 1 — Baseline
Construire une première chaîne sans entraînement spécialisé :
fiche EventLink → compréhension → brief structuré → prompt → modèle pré-entraîné → image → évaluation.

Le but est d'établir un résultat de référence et d'identifier les erreurs avant de préparer un entraînement.

### Phase 2 — Dataset
Construire un jeu de données adapté au cas EventLink. Les exemples devront relier :
- le texte source de l'opportunité ;
- l'analyse ou le brief visuel structuré ;
- le prompt final ;
- une image cible validée et dont les droits d'utilisation sont documentés.

Les données ne devront pas être collectées ou réutilisées sans vérifier leurs licences et conditions d'utilisation.

### Phase 3 — Adaptation du modèle
La stratégie retenue est de partir d'un modèle open source pré-entraîné, puis d'étudier son adaptation avec nos propres données, notamment au moyen de LoRA lorsque le modèle et sa licence le permettent.

Un entraînement plus poussé ne sera envisagé qu'après analyse des limites de cette première adaptation.

### Phase 4 — Évaluation comparative
Comparer le modèle de base et le modèle adapté sur un jeu de test distinct, avec les mêmes textes et les mêmes critères d'évaluation. Mesurer les améliorations, les régressions et les coûts.

## 6. Environnement de développement et d'entraînement

- Le développement, la préparation des données et la gestion du code seront effectués localement lorsque cela est raisonnable.
- **Kaggle est retenu comme environnement prévu pour les notebooks et les expériences d'entraînement**, sous réserve des GPU, quotas, durées de session et conditions réellement disponibles.
- La configuration précise de Kaggle (GPU, versions de bibliothèques, stockage, stratégie de sauvegarde des checkpoints) sera établie avant le premier entraînement.
- La machine locale dispose d'une NVIDIA GeForce MX550 avec 2 Go de VRAM et de 14 Go de RAM ; elle n'est pas adaptée à l'entraînement des modèles de génération étudiés.

## 7. Principes de conception

1. **Fidélité sémantique :** représenter le sens du texte, et non seulement quelques mots-clés.
2. **Faits et choix artistiques séparés :** le style et la composition sont des choix créatifs ; ils ne doivent pas devenir de faux faits.
3. **Prompts contrôlables :** le brief et le prompt doivent pouvoir être examinés, corrigés et versionnés.
4. **Modularité :** compréhension, planification visuelle, génération et évaluation doivent pouvoir évoluer séparément.
5. **Reproductibilité :** préserver modèles, versions, paramètres et graines.
6. **Traçabilité :** documenter les licences et la provenance des données et images.
7. **Sécurité et authenticité :** ne pas fabriquer de faux logos, fausses identités ou fausses informations factuelles.

## 8. Décisions validées

- Le premier domaine est celui des opportunités EventLink : bourses, stages, formations, hackathons et événements similaires.
- La généralisation à tous les types de textes est une ambition ultérieure.
- Le système doit construire des prompts bien structurés à partir du contenu analysé.
- La stratégie de départ est l'adaptation d'un modèle pré-entraîné, notamment avec LoRA si approprié.
- Kaggle est l'environnement prévu pour l'entraînement.

## 9. Points encore ouverts

- Quel modèle sera retenu après benchmark ?
- Quelle règle choisira le style visuel : automatique, preset par catégorie, profil graphique EventLink, ou combinaison ?
- Faut-il permettre à EventLink de sélectionner un style ou imposer une direction visuelle cohérente ?
- Quelle structure finale de brief et de prompt sera la plus efficace ?
- Quelles sources d'images et quelles modalités de licences permettront de construire le dataset ?
- Quels GPU, quotas et durées Kaggle seront disponibles au moment des expériences ?

Ces éléments ne sont pas encore validés.

## Annexe A — Exemple de brief visuel structuré

Cet exemple illustre la forme intermédiaire que Text2Image pourrait produire. Il ne constitue pas encore le schéma définitif.

Texte d'entrée fictif : « Formation en Machine Learning destinée aux étudiants, avec cours pratiques et projets encadrés. »

```json
{
  "main_subject": "un groupe d'étudiants participant à une formation en Machine Learning",
  "scene": "une séance de travail collaboratif autour d'un projet informatique",
  "actors_and_objects": [
    "étudiants",
    "ordinateurs portables",
    "tableau présentant des concepts de données"
  ],
  "action": "les étudiants travaillent ensemble sur un exercice pratique",
  "environment": "un espace de formation",
  "composition": {
    "framing": "plan moyen et scène horizontale",
    "focus": "le groupe et son travail collaboratif"
  },
  "visual_style": "à définir par la direction artistique retenue",
  "mood_and_lighting": "ambiance positive, éclairage naturel",
  "color_palette": "à définir",
  "must_include": [
    "activité d'apprentissage",
    "collaboration",
    "éléments informatiques"
  ],
  "must_avoid": [
    "logos inventés",
    "noms d'organisations inventés",
    "dates ou montants non présents dans le texte",
    "texte décoratif illisible"
  ],
  "text_policy": "ne pas intégrer de texte dans l'image",
  "aspect_ratio": "à définir selon le format d'affichage EventLink"
}
```

Le composant de génération de prompts transforme ensuite cette représentation en une description naturelle complète, adaptée aux instructions et aux capacités du modèle choisi. Le style peut être injecté à cette étape à partir d'une règle validée. Les champs inconnus restent configurables ou neutres : ils ne doivent pas être inventés comme des faits.

## Annexe B — Direction artistique EventLink (décision validée le 27 décembre 2026)

La direction artistique retenue combine :
- une identité visuelle cohérente et reconnaissable à l'échelle d'EventLink ;
- des adaptations du style visuel en fonction du contenu et de la catégorie de l'opportunité.

L'objectif est d'éviter deux extrêmes : une série d'images toutes identiques et une collection d'images sans cohérence visuelle. Les règles concrètes (palette, typographie éventuelle, composition, traitement des sujets, usage du logo et variations par catégorie) restent à spécifier.

## Annexe C — Règles visuelles EventLink validées

L'image générée doit d'abord représenter clairement l'événement ou l'opportunité décrite. Aucun style artistique unique n'est imposé ; le rendu doit servir la compréhension et la fidélité à la scène, et non ajouter un habillage décoratif disproportionné.

Le format retenu est le paysage 16:9. Le logo officiel EventLink est ajouté après la génération, dans un coin inférieur, par un composant de composition séparé. Le générateur ne doit pas essayer de reproduire le logo.

La palette du thème EventLink (`lib/config/theme.dart`) est une référence de marque, pas une contrainte imposant des tons orange à chaque scène. Le contenu visuel doit conserver des couleurs naturelles et crédibles.

## Annexe D — Parcours automatique et séparation inférence / adaptation

Le comportement normal dans EventLink est une génération automatique : une fiche sans image doit recevoir une seule image finale, sans étape de sélection humaine. Une régénération peut être proposée si le résultat ne convient pas.

Pour les travaux internes, plusieurs graines et plusieurs modèles peuvent être testés afin de mesurer la qualité. Ces variantes servent à l'évaluation et ne modifient pas le parcours automatique prévu dans EventLink.

Les modèles rapides d'inférence et les modèles de base pour fine-tuning doivent être distingués :
- FLUX.2 Klein 4B distillé pour l'inférence rapide ; FLUX.2 Klein 4B Base non distillé pour une éventuelle adaptation.
- Z-Image-Turbo pour l'inférence rapide ; Z-Image complet comme candidat à l'adaptation.

La baseline doit être évaluée avant d'engager des travaux LoRA. L'adaptation reste une option validée à étudier, et non une étape obligatoire avant le premier prototype.

## Annexe F — Stratégie de données et évaluation

Le projet distingue le corpus pilote EventLink, le corpus d'évaluation final, le corpus de compréhension/prompts et un éventuel corpus image-caption pour l'adaptation LoRA. Le corpus pilote initial de 15 à 20 opportunités sert uniquement à valider le pipeline et à lancer une première comparaison exploratoire.

La méthode d'évaluation combine une métrique de correspondance texte-image (CLIP ou similaire), un évaluateur multimodal et une grille humaine. Le volume du corpus LoRA n'est pas fixé tant que la baseline n'a pas démontré le besoin d'une adaptation.

Les images découvertes sur Internet ne seront réutilisées pour l'entraînement que si la licence ou une autorisation explicite couvre l'entraînement IA et l'exploitation commerciale. Pinterest peut servir à découvrir des références, mais pas à aspirer des images ou Pinterest Data pour entraîner le modèle sans autorisation écrite préalable expresse. Les conditions officielles Pinterest Developers précisent cette restriction : https://developers.pinterest.com/terms/


## Addendum — entraînement du planificateur sur Google Colab (28 décembre 2026)

La décision d'environnement a évolué : le premier entraînement du planificateur visuel sera exécuté sur Google Colab. Cette décision remplace Kaggle pour ce run précis, sans signifier que les ressources GPU gratuites de Colab sont garanties.

Le notebook colab/Text2Image_Visual_Planner_Training_Colab.ipynb adapte Qwen/Qwen3-1.7B par QLoRA 4 bits. Il apprend à produire le brief visuel structuré et le prompt destiné au générateur. Il ne fine-tune pas le modèle de diffusion Z-Image-Turbo, qui reste séparé et pré-entraîné.

Le corpus pilote de 20 opportunités sert à valider techniquement la chaîne d'entraînement. La séparation prévue est 16 exemples d'entraînement, 2 de validation et 2 de test. Les résultats ne doivent pas être interprétés comme une preuve de généralisation ; le corpus devra être enrichi et revu avant toute mise en production.


## Addendum — corpus supervisé v0.2 (28 décembre 2026)

Les 20 fiches source du pilote sont conservées. Les briefs ont été audités et révisés ; deux compositions visuelles distinctes ont été préparées par fiche, soit 40 cibles supervisées. Pour ne pas créer de fuite de données, les deux variantes d'une même opportunité sont toujours affectées au même groupe train, validation ou test.

La séparation attendue est 16 fiches train, 2 validation et 2 test, correspondant à 32/4/4 exemples. Les variantes sont conditionnées par une consigne interne (scène directe ou composition alternative) afin que des sorties différentes ne soient pas associées à des entrées strictement identiques.

Ces données sont synthétiques et dérivées des 20 fiches ; elles renforcent la diversité de planification mais ne remplacent pas un corpus plus large de sources indépendantes. La prochaine évaluation doit mesurer séparément conformité du schéma, fidélité factuelle, adéquation visuelle et diversité.
