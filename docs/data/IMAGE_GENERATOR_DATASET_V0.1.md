# Text2Image — Critères du dataset image du générateur (v0.1)

**Statut :** protocole de curation initial ; aucune image n'est encore approuvée ni incluse.  
**Objectif :** préparer un corpus d'images permettant d'adapter le générateur visuel d'EventLink, sans payer de banque d'images ni utiliser des œuvres sans droits suffisants.

## 1. Ce que le modèle doit apprendre

Le générateur produit uniquement le **visuel principal / key art** de l'affiche. Il ne doit pas apprendre à reproduire les titres, dates, logos ou blocs d'information : ceux-ci restent ajoutés par le Poster Composer à partir des données vérifiées.

Le dataset doit donc contenir en priorité des visuels promotionnels propres, sans typographie superposée : illustrations de campagne, scènes 3D éditoriales, compositions graphiques, scènes cinématographiques et visuels héro conçus pour annoncer une activité.

Une affiche complète contenant du texte, une marque ou un filigrane n'est pas automatiquement un bon exemple d'entraînement. Elle est exclue du corpus cible, sauf si une zone d'illustration indépendante peut être utilisée légalement et proprement, sans reconstituer ni conserver le texte ou la marque.

## 2. Direction visuelle recherchée

Un exemple doit ressembler à un visuel de campagne professionnelle, et non à une simple image illustrative ou à une photo générique.

Critères obligatoires :
- **Sujet héro identifiable :** un sujet ou une action dominante, directement relié à l'activité annoncée.
- **Concept spécifique :** l'image ne doit pas pouvoir illustrer indistinctement n'importe quel événement.
- **Scène cohérente :** une composition principale lisible, sans mosaïque, grille, collage arbitraire ou juxtaposition de scènes.
- **Hiérarchie visuelle :** un point focal clair, quelques éléments secondaires maximum et une profondeur maîtrisée.
- **Intention publicitaire :** cadrage, lumière, matières et atmosphère travaillés comme une campagne.
- **Espace de composition :** zones de respiration possibles pour accueillir ultérieurement le titre et les informations.
- **Finition professionnelle :** bonne résolution, contours propres, cohérence de perspective, éclairage et couleurs.

La référence artistique EventLink privilégie les visuels expressifs et aboutis, souvent en 3D stylisée / éditoriale. D'autres techniques peuvent être admises si elles respectent les mêmes critères de force visuelle et de cohérence.

## 3. Exclusions visuelles

Rejeter un fichier si l'un des éléments suivants est présent dans l'image cible :
- texte lisible, pseudo-texte, lettres ou chiffres décoratifs ;
- logo, marque, filigrane, signature ou QR code ;
- interface d'application, tableau de bord ou capture d'écran ;
- affiche déjà composée avec titres, dates, sponsors ou blocs de texte ;
- assemblage en plusieurs panneaux ou grille ;
- éléments mécaniques, technologiques ou symboliques sans lien démontrable avec le sujet ;
- personnages identifiables sans autorisations adaptées ;
- contenu flou, très compressé, fortement dégradé ou visuellement incohérent.

Les symboles, objets et personnages doivent avoir une raison visuelle liée au thème. « Futuriste » ou « technologique » ne suffit pas à rendre une image pertinente.

## 4. Couverture des catégories

Le corpus doit couvrir les familles d'opportunités EventLink, sans apprendre un seul cliché pour chaque catégorie :

| Catégorie | Exemples de sujets à représenter |
|---|---|
| Hackathon / compétition | création, expérimentation, prototype, défi, démonstration |
| Événement / conférence | échange d'idées, intervention, découverte, rencontre professionnelle |
| Formation / programme | apprentissage, pratique, accompagnement, progression |
| Bourse / financement | recherche, parcours académique, projet, accès à une opportunité |
| Stage / emploi / opportunité | activité professionnelle, collaboration, métier, environnement de travail |
| Ressource / innovation / autre | sujet concret de la ressource ou de l'innovation, à partir de sa fiche réelle |

La catégorie n'est qu'un point de départ. Le concept précis doit être tiré du sujet, de l'activité, des objectifs et du public décrits par la source.

## 5. Résolution et préparation

- Cible finale : paysage **16:9**.
- Pour le corpus pilote, privilégier des images d'au moins **1280 × 720** ; 1920 × 1080 ou plus est préférable.
- Conserver le fichier source original et créer une copie de travail identifiée.
- Ne jamais étirer une image pour lui imposer le ratio.
- Un recadrage 16:9 n'est autorisé que si le sujet héro, l'action et les éléments de contexte restent intacts.
- Enregistrer dimensions originales, dimensions préparées, opération de recadrage et empreinte SHA-256.
- Les tailles et buckets définitifs seront fixés après sélection du modèle de diffusion et vérification de sa résolution native.

## 6. Provenance et droits — filtre obligatoire

Une image n'est admissible que si son origine et les droits nécessaires sont vérifiables. La gratuité du téléchargement ne vaut pas autorisation d'entraînement IA.

Sources privilégiées :
1. créations appartenant à l'équipe, avec preuve de propriété et droits de traitement ;
2. œuvres commandées ou fournies par un créateur avec autorisation écrite couvrant explicitement l'entraînement IA, le fine-tuning, les adaptations, le traitement sur un service cloud et l'usage commercial du modèle/résultat ;
3. œuvres CC0 dont la page d'origine et l'application de la licence au fichier ont été vérifiées ;
4. œuvres réellement dans le domaine public, avec justification documentée et contrôle des droits distincts (personnalité, vie privée, marques, etc.).

Pour chaque fichier, conserver la page source originale, le créateur / titulaire des droits, la licence exacte, le lien vers le texte de licence, la date de vérification et une preuve. Toute information inconnue reste « unknown » / « needs_review » ; elle ne devient jamais implicitement autorisée.

**Ne pas considérer comme autorisation suffisante :**
- une image affichée dans Google Images, Pinterest ou un réseau social ;
- une mention « gratuit », « libre de droits » ou « usage commercial » sans vérification de l'usage IA ;
- une licence CC BY / BY-SA / autre licence sans examen distinct des obligations et de leur compatibilité avec notre entraînement et notre exploitation ;
- une image provenant d'une banque dont les conditions ne permettent pas clairement l'entraînement.

### Sources exclues par défaut

- **Unsplash :** ses conditions excluent explicitement l'utilisation des images dans des datasets d'apprentissage automatique / IA, sauf dispositif d'autorisation distinct. Ne pas utiliser sans autorisation écrite spécifique.
- **Pexels :** ses conditions interdisent la collecte destinée à constituer des datasets ou entraîner des modèles ML/IA sans autorisation expresse. Ne pas utiliser sans autorisation écrite spécifique.
- **Pinterest :** outil de découverte seulement ; ne pas scraper ni télécharger en masse. Remonter à la source originale et vérifier ses droits.

Une image dont le statut juridique est incertain reste hors du dataset d'entraînement. Aucun compromis pour atteindre artificiellement un quota.

## 7. Annotations image-caption

La légende doit décrire fidèlement **ce qui est visible**, et non inventer l'événement ou ajouter des détails non observables.

Chaque légende doit mentionner, lorsque c'est visible :
- sujet héro et action ;
- environnement et éléments de contexte utiles ;
- cadrage et composition ;
- médium / rendu visuel ;
- lumière, atmosphère et palette ;
- espace négatif pertinent.

Le champ d'annotation « catégorie EventLink » peut être séparé de la légende. Ne pas forcer une catégorie si l'image ne l'exprime pas.

Exemple de légende acceptable :
> Stylized 3D editorial campaign artwork showing a small team testing a climate-monitoring prototype outdoors; one clear hero device in the foreground, a visible landscape in the background, dramatic late-afternoon light, restrained green and amber palette, wide 16:9 composition with open space on the left.

La légende est relue par un humain. Une génération automatique de caption peut aider au pré-remplissage, mais ne suffit pas à approuver l'exemple.

## 8. Volume et répartition — objectifs de travail

Les volumes ci-dessous sont des objectifs de curation, pas des garanties de performance :
- **Pilote de curation :** 60 à 100 images approuvées, avec toutes les catégories représentées autant que les sources autorisées le permettent. Ce pilote sert à vérifier la qualité, les annotations et le pipeline ; il n'autorise pas à conclure à une généralisation.
- **Corpus de première adaptation :** viser environ 300 à 450 images de qualité, équilibrées entre catégories et directions artistiques. Si une catégorie est sous-représentée, documenter le déséquilibre plutôt que de dupliquer des fichiers.
- Si les droits ou la qualité ne permettent pas ce volume, réduire explicitement le périmètre de la première LoRA à une famille de visuels au lieu de compléter avec des images douteuses.

## 9. Découpage train / validation / test

- Répartition de départ : 80 % train, 10 % validation, 10 % test.
- Le découpage est groupé par événement, auteur, campagne ou collection source afin que des variantes quasi identiques ne se retrouvent pas dans plusieurs partitions.
- Les quasi-doublons sont repérés avant le split.
- Le test final reste fermé : aucune image, caption ou référence évaluateur de ce split ne doit être utilisée pour l'entraînement, le choix du prompt ou le réglage des hyperparamètres.
- Les images non encore examinées gardent le split « unassigned ».

## 10. Processus de validation d'un exemple

Un fichier ne passe à `approved` que si toutes les conditions sont satisfaites :
1. fichier lisible et empreinte SHA-256 calculée ;
2. page d'origine et créateur identifiés ;
3. droit d'entraînement IA vérifié ;
4. usage commercial et traitement cloud autorisés ;
5. contraintes d'attribution et autres obligations enregistrées ;
6. qualité visuelle validée ;
7. absence de texte, logo, filigrane et élément hors sujet ;
8. légende fidèle relue ;
9. catégorie et split cohérents ;
10. approbation humaine enregistrée.

États permis : `pending_rights_review`, `pending_visual_review`, `approved`, `rejected`. Seuls les exemples `approved` sont exportables pour l'entraînement.

La grille comporte cinq notes de 0 à 2 : clarté du sujet héro, pertinence pour l'événement, cohérence de scène, finition de campagne et espace de composition. **L'approbation exige 2/2 sur chacun des cinq critères** ; une note de 0 ou 1 bloque l'entrée dans le corpus approuvé.

## 11. Emplacement et confidentialité

Les images binaires ne seront pas ajoutées au dépôt Git. Le dépôt contiendra les schémas, scripts, manifestes expurgés si nécessaire et documentation. Les fichiers sources et preuves de licence seront conservés dans un espace privé organisé ; leur transfert vers Kaggle ou Colab ne sera fait qu'après vérification du droit de traitement par le service concerné.

Structure de travail proposée :

```text
image_generator_dataset/
├── originals/          # sources conservées, immuables
├── processed/          # copies préparées pour entraînement
├── evidence/           # licences, autorisations, captures/pages archivées
├── manifests/
│   ├── candidates.jsonl
│   └── approved.jsonl
└── reports/
    ├── rights_audit.csv
    └── visual_quality_audit.csv
```

## 12. Décision de démarrage

La curation commence par les catégories Hackathon, Événement/Conférence et Formation, puis s'étend aux autres familles. Chaque lot est examiné avant d'entrer dans le manifeste approuvé.

Le modèle de diffusion, la méthode LoRA, la résolution d'entraînement et le notebook Kaggle seront choisis après validation du premier lot et vérification de la compatibilité matérielle. Les ressources GPU gratuites de Kaggle sont limitées et soumises à disponibilité ; aucun service payant ni crédit acheté ne fait partie de ce plan.

Le fine-tuning LoRA vise à mieux reproduire un langage visuel commun (rendu, composition, lumière, palette et finition). Il ne garantit pas à lui seul que le bon concept sera choisi pour chaque opportunité, et ne garantit pas l'absence de texte parasite. La pertinence du sujet reste portée par le Visual Planner et les revues ; le résultat sera comparé à la baseline avec les mêmes briefs avant toute adoption.

## Références de politique et de technique

- Unsplash Terms : https://unsplash.com/terms
- Pexels Terms of Service : https://www.pexels.com/terms-of-service/
- Pexels AI / ML restrictions : https://help.pexels.com/hc/en-us/articles/900005880463-What-are-the-Terms-and-Conditions
- Creative Commons — CC0 / domaine public : https://creativecommons.org/public-domain/
- Wikimedia Commons — réutilisation et vérification des licences par fichier : https://commons.wikimedia.org/wiki/Commons:Reusing_content_outside_Wikimedia/en
- Hugging Face Diffusers — entraînement LoRA : https://huggingface.co/docs/diffusers/training/lora
- Kaggle — notebooks et GPU gratuit (disponibilité limitée) : https://www.kaggle.com/docs/notebooks


## 13. État initial vérifié du dépôt

- Le Visual Planner possède déjà un adaptateur QLoRA v0.2.1, entraîné sur 40 exemples supervisés issus de 20 fiches.
- Les fichiers de `data/training/` sont des paires de planification textuelle ; ils ne sont pas un dataset image-caption et ne doivent pas être fournis à un entraîneur de diffusion.
- `data/reviews/visual_reference_gallery_v0.1.json` répertorie cinq anciens visuels explicitement marqués comme références historiques non approuvées. Ils ne sont pas acceptés automatiquement comme données d'entraînement.
- Au démarrage de ce chantier, aucun manifeste d'images du générateur n'est approuvé. La curation commence donc à zéro, sans confondre les anciennes images de test avec un corpus légalement et visuellement validé.
