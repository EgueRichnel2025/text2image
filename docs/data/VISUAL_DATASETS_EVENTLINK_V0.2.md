# Text2Image — Stratégie des deux datasets visuels EventLink (v0.2)

**Décision validée :** deux corpus distincts, avec des objectifs et des règles d'utilisation différents.
**Statut :** protocole de curation ; aucune image n'est encore déclarée approuvée.
**Contrainte :** aucune banque payante, aucun crédit acheté et aucun service dont les conditions imposent un paiement.

## 1. Architecture retenue

| Corpus | Contenu | Rôle |
|---|---|---|
| **Dataset A — Visual Artworks** | Visuels de campagne / key art sans texte ajouté | Fine-tuning LoRA du modèle de diffusion |
| **Dataset B — Complete Posters** | Affiches promotionnelles complètes | Références de conception, annotations de mise en page et benchmark du Poster Composer |

Les deux corpus ne sont **pas interchangeables**. Une affiche complète du Dataset B ne doit jamais être fournie directement au fine-tuning du générateur de visuels. Le Dataset A est la seule source candidate pour cet entraînement.

Une même œuvre ne peut figurer dans les deux corpus que si les droits couvrent les deux usages. Extraire le visuel d'une affiche complète pour le Dataset A constitue une adaptation : cette extraction doit être autorisée, documentée et revue séparément. Le fait qu'une image soit accessible publiquement ou téléchargeable gratuitement ne donne pas ces droits.

## 2. Dataset A — Visual Artworks

### Objectif

Apprendre au modèle de diffusion un langage visuel de campagne compatible avec EventLink : qualité artistique, composition, profondeur, lumière, matières, palettes et diversité de représentations.

Le générateur reçoit la direction artistique structurée produite par le Visual Planner et génère uniquement le visuel principal. Il ne décide pas des faits de l'opportunité et ne dessine pas les textes officiels de l'affiche.

### Images recherchées

- Key art promotionnel professionnel, conçu pour annoncer une activité, un sujet ou une expérience.
- Illustration éditoriale, 3D stylisée, scène cinématographique ou composition graphique aboutie.
- Sujet héro identifiable et lié à une action ou un thème concret.
- Point focal clair, scène cohérente et hiérarchie visuelle lisible.
- Éclairage, palette, matières et profondeur maîtrisés.
- Espace de respiration utile à une future composition, lorsque cela correspond à l'image.
- Variété de cadrages, environnements, sujets, gestes, atmosphères et techniques.

La référence artistique EventLink part notamment de l'affiche AI Solution Expo 2026 partagée par l'équipe : composition expressive, sujet fort, ambiance élaborée et peu d'accroches essentielles. Cette référence définit une intention créative, pas un modèle à recopier.

### Exclusions du Dataset A

Ne pas retenir comme cible d'entraînement :
- affiche complète, titre, paragraphe, date, prix, numéro ou pseudo-texte ;
- logo, marque, filigrane, signature, QR code ou élément de sponsor ;
- capture d'écran, interface, tableau de bord ou slide ;
- grille, mosaïque, collage arbitraire ou panneaux indépendants ;
- sujet décoratif sans relation visible avec le thème décrit ;
- image générique qui pourrait illustrer indifféremment toutes les catégories ;
- œuvre dont la source, les droits ou l'autorisation d'entraînement ne sont pas établis.

Les personnes reconnaissables nécessitent des droits à l'image / autorisations appropriés. À défaut, choisir une image où les personnes ne sont pas identifiables ou rejeter le fichier.

### Catégories et annotations

Couvrir les catégories EventLink : hackathon et compétition ; événement et conférence ; formation et programme éducatif ; bourse et financement ; stage, emploi et opportunité professionnelle ; ressource, innovation et autres opportunités.

La catégorie ne doit pas déterminer seule le sujet de l'image. Chaque image reçoit une description fidèle de son contenu visible : sujet héro et action, environnement, composition, médium, lumière, atmosphère, palette et espace négatif éventuel. La légende ne doit pas inventer le nom d'un événement, un public, un lieu, un organisateur ou une promesse absente de l'image.

Une caption automatique peut aider au pré-remplissage, mais l'approbation reste humaine. Le modèle apprendra la représentation visuelle et le style ; la fidélité du concept à une opportunité donnée restera évaluée séparément à partir du brief et de la génération finale.

## 3. Dataset B — Complete Posters

### Objectif

Étudier comment les affiches promotionnelles professionnelles organisent l'information et construisent leur identité graphique. Ce corpus sert à documenter et évaluer le Poster Composer ; il peut aussi servir de référence à une future approche d'apprentissage de la mise en page, uniquement si les droits l'autorisent.

Le Dataset B ne sert **pas** au fine-tuning du modèle de diffusion du Dataset A.

### Ce que nous annotons

Pour chaque affiche complète :
- catégorie ou domaine, format, orientation et proportions ;
- concept visuel et sujet héro ;
- organisation générale et type de composition ;
- hiérarchie entre titre, accroche, informations et éléments secondaires ;
- zones de texte et leur position relative ;
- alignements, marges, rythme, densité et espaces négatifs ;
- caractéristiques typographiques (échelles, graisses, contrastes), sans prétendre identifier une police sans preuve ;
- palette dominante et couleurs d'accent ;
- placement des logos et signatures ;
- ordre de lecture et équilibre visuel.

L'annotation porte sur les **principes de conception**, pas sur la reprise du texte, du logo, de la marque ou de l'identité d'un tiers. Les contenus visibles ne doivent pas être copiés dans les affiches EventLink.

### Usages autorisés

Chaque affiche reçoit un mode d'utilisation explicite : référence humaine interne ; analyse de mise en page ; entraînement éventuel d'un modèle de mise en page ; ou évaluation uniquement.

Par défaut, une affiche peut rester une référence humaine si les droits le permettent, sans être autorisée pour l'entraînement d'un modèle. L'usage pour entraîner une IA, y compris un modèle de layout ou un modèle dérivé, exige une autorisation/licence compatible, une exploitation commerciale permise lorsque nécessaire, et un traitement cloud autorisé avant transfert vers Kaggle ou Colab.

Les affiches complètes peuvent contenir des textes, logos et sponsors : contrairement au Dataset A, leur présence n'entraîne pas automatiquement un rejet visuel. Elle doit être annotée, et les droits de chaque élément pertinent doivent être examinés.

## 4. Direction artistique commune

La qualité attendue ne se résume pas à un rendu « futuriste », « technologique » ou « 3D ». Les critères de revue portent sur :
1. pertinence du sujet et du concept ;
2. force et lisibilité du sujet héro ;
3. cohérence de la composition ;
4. maîtrise du cadrage, de la profondeur, de la lumière et des couleurs ;
5. finition professionnelle et intention publicitaire.

Les notes sont attribuées par des personnes qui examinent réellement les fichiers. Un corpus ne doit pas être approuvé à partir de noms de fichiers, de prompts ou d'une description textuelle uniquement.

## 5. Provenance et droits — filtre obligatoire pour A et B

La gratuité du téléchargement n'est pas une autorisation de réutilisation, d'adaptation, d'entraînement ou d'exploitation commerciale.

Sources à privilégier :
1. créations détenues par l'équipe, avec preuve de propriété et droits couvrant l'usage envisagé ;
2. créations commandées ou fournies par un auteur avec autorisation écrite explicite couvrant les usages visés ;
3. œuvres CC0 vérifiées individuellement ;
4. œuvres réellement dans le domaine public, après vérification des droits distincts (personnalité, vie privée, marques, etc.).

Pour chaque fichier, conserver la page d'origine, l'auteur / titulaire des droits, la licence exacte, son lien, la date de vérification et la preuve d'autorisation. Pour un usage de fine-tuning, vérifier expressément l'entraînement IA, les adaptations, l'exploitation commerciale du modèle résultant et le traitement sur l'infrastructure cloud envisagée.

Ne pas considérer comme autorisation suffisante : une image visible dans Google Images, Pinterest ou un réseau social ; une mention « gratuit », « libre de droits » ou « usage commercial » sans examen des restrictions d'entraînement IA ; une licence dont les obligations n'ont pas été vérifiées ; ou une image d'une banque dont les conditions ne couvrent pas clairement l'usage prévu.

### Sources exclues par défaut

- **Unsplash :** ne pas utiliser pour les datasets IA sans autorisation écrite spécifique compatible avec l'usage.
- **Pexels :** ne pas utiliser pour constituer un dataset ou entraîner un modèle sans autorisation expresse.
- **Pinterest :** outil de découverte seulement ; pas de scraping ni de téléchargement massif. Remonter à la page originale et contrôler ses droits.

Si la source, la licence, les droits sur les personnes ou les conditions de transfert cloud restent incertains, le fichier reste exclu de l'entraînement. Nous ne compléterons jamais un quota avec des images de droits inconnus.

## 6. Préparation et stockage

- Conserver les fichiers originaux de manière immuable et calculer le SHA-256 de chaque fichier.
- Préserver les dimensions d'origine et consigner toute transformation.
- Dataset A : viser des visuels paysage adaptés au format final EventLink ; ne jamais étirer une image. Documenter chaque recadrage.
- Dataset B : conserver le format original de l'affiche ; ne pas forcer toutes les affiches dans un ratio 16:9.
- Ne pas committer les binaires sources dans Git. Le dépôt contient les schémas, les règles et les manifestes non sensibles ; les images et preuves restent dans un espace privé contrôlé.
- Ne transférer des images sur Kaggle ou Colab qu'après contrôle des conditions de traitement et autorisation cloud correspondante.

Structure privée suggérée :

~~~text
eventlink_visual_datasets/
├── A_visual_artworks/
│   ├── originals/
│   ├── processed/
│   ├── evidence/
│   ├── manifests/
│   └── reports/
└── B_complete_posters/
    ├── originals/
    ├── evidence/
    ├── manifests/
    └── reports/
~~~

## 7. Répartition et contrôle qualité

Repérer les doublons et quasi-doublons avant la répartition. Les variantes d'une même campagne, d'un même événement, d'un même auteur ou d'une même collection restent dans une seule partition afin de limiter les fuites.

Partitions possibles : train (apprentissage autorisé) ; validation (contrôle intermédiaire) ; test (évaluation finale indépendante) ; unassigned (non réparti).

Pour Dataset A, une répartition initiale 80/10/10 pourra être envisagée après curation, en groupant par campagne, auteur ou source. Pour Dataset B, la répartition dépendra de son usage réel : un corpus de référence manuelle n'a pas besoin d'être artificiellement forcé dans des partitions d'entraînement.

Les volumes ne sont pas fixés. Nous commencerons par un petit lot de candidats, nous validerons ensemble leur qualité et leurs droits, puis nous déciderons du volume cible. Aucun quota ne justifie de diminuer les exigences de qualité ou de provenance.

## 8. Conditions d'approbation

**Dataset A :** fichier et empreinte valides ; source et titulaire identifiés ; droits couvrant l'entraînement IA ; usage commercial du modèle adapté autorisé ; traitement cloud autorisé ; droits à l'image réglés ; qualité visuelle validée ; caption fidèle relue ; catégorie et split cohérents ; approbation humaine enregistrée.

**Dataset B :** source, auteur, licence et droits pertinents vérifiés ; mode d'utilisation choisi ; autorisation d'analyse ou d'entraînement correspondant à ce mode ; contenu et zones de mise en page annotés ; droits sur personnes, marques et logos examinés ; split et approbation humaine enregistrés.

Une affiche approuvée pour référence humaine n'est pas automatiquement approuvée pour l'entraînement d'un modèle.

## 9. Cibles initiales — propositions de travail

Ces chiffres sont des repères de planification, pas des seuils déjà validés :
- Dataset A : premier lot d'examen de 20 à 30 candidats autorisés ; décider ensuite si l'on poursuit vers 60 à 100 visuels approuvés.
- Dataset B : premier lot d'examen de 20 à 30 affiches autorisées, assez diverses pour analyser plusieurs structures de mise en page.

Ces lots pilotes servent à vérifier le processus ; ils ne suffisent pas à prétendre entraîner un modèle généraliste.

## 10. Choix du modèle et entraînement

Le choix de la base de diffusion, de la méthode LoRA, de la résolution, des optimisations mémoire et du notebook d'entraînement interviendra après le premier lot A approuvé, la validation des captions, la mesure des capacités GPU gratuites et la vérification des licences du modèle de base.

Le Visual Planner QLoRA v0.2.1 reste chargé de proposer une direction artistique. Le futur générateur fine-tuné apprendra le langage visuel. Le Poster Composer reste responsable du contenu exact et de la mise en page déterministe ; le Dataset B l'aidera à analyser et benchmarker des principes de composition.

Le LoRA ne garantit ni le choix du bon concept ni l'absence de texte parasite. Nous comparerons les sorties avant et après adaptation avec les mêmes briefs, sur des données de test séparées, avant d'adopter le modèle.

## 11. État initial vérifié du dépôt

- Le Visual Planner possède déjà un adaptateur QLoRA v0.2.1, entraîné sur 40 exemples supervisés issus de 20 fiches.
- Les fichiers data/training/visual_planning_pairs_* contiennent des paires de planification textuelle : ce ne sont pas les images du Dataset A et ne doivent pas être fournis à un entraîneur de diffusion.
- data/reviews/visual_reference_gallery_v0.1.json répertorie cinq anciens visuels explicitement marqués comme références historiques non approuvées. Ils ne sont pas ajoutés automatiquement au Dataset A ou B.
- Au démarrage de cette curation, aucun des deux corpus n'a d'exemple approuvé.
- Cette PR prépare la politique et les manifestes. Elle ne collecte pas encore d'images et ne lance pas d'entraînement.

## Références de politique et de technique

- Unsplash Terms : https://unsplash.com/terms
- Pexels Terms of Service : https://www.pexels.com/terms-of-service/
- Pexels AI / ML restrictions : https://help.pexels.com/hc/en-us/articles/900005880463-What-are-the-Terms-and-Conditions
- Creative Commons — CC0 / domaine public : https://creativecommons.org/public-domain/
- Wikimedia Commons — vérification des licences par fichier : https://commons.wikimedia.org/wiki/Commons:Reusing_content_outside_Wikimedia/en
- Hugging Face Diffusers — entraînement LoRA : https://huggingface.co/docs/diffusers/training/lora
- Kaggle — notebooks et GPU gratuits (disponibilité limitée) : https://www.kaggle.com/docs/notebooks
