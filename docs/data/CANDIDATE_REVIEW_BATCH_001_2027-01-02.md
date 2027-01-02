# Revue des candidats visuels — lot 001

Date de repérage : 2 janvier 2027
Statut : candidats à examiner, aucun actif approuvé.

## Bilan

- Dataset A : 0 visuel approuvé pour le fine-tuning.
- Dataset B : 7 affiches candidates de référence et d'analyse de mise en page.
- Aucun fichier image binaire téléchargé dans le workspace à ce stade.
- Aucun candidat n'est approuvé pour l'entraînement IA ou pour un transfert vers Kaggle/Colab.

Les vignettes officielles ont servi à un premier tri visuel, et les notices officielles à un premier tri documentaire. Les originaux haute résolution n'ont pas tous été ouverts et examinés. L'état de chaque candidat est donc maintenu en attente.

## Dataset B — affiches complètes candidates

### B-001 — Keeping up with science
- Créatrice : Shari Weisberg.
- Date : 1936–1939.
- Technique : sérigraphie en couleurs.
- Source : https://www.loc.gov/pictures/item/98518267/
- Identifiant de reproduction : LC-DIG-ppmsca-86708.
- Intérêt : affiche éducative avec un sujet scientifique central et une organisation typographique forte.
- Avis droits affiché par la Library of Congress : « No known restrictions on publication ».
- Décision : candidate pour analyse de mise en page seulement, en attente de revue des droits. Cet avis n'est pas une autorisation explicite de fine-tuning ou de traitement cloud.

### B-002 — Understanding the arts
- Créatrice : Shari Weisberg.
- Date : 1936–1941.
- Technique : sérigraphie en couleurs.
- Source : https://www.loc.gov/pictures/item/98518272/
- Intérêt : affiche éducative et composition abstraite ; utile pour comparer le traitement du titre, du visuel et des marges.
- Avis droits affiché : « No known restrictions on publication ».
- Décision : candidate pour analyse de mise en page, en attente de revue des droits. Ne pas utiliser pour l'entraînement IA à ce stade.

### B-003 — Photography exhibition: Photographs by the W.P.A. Federal Art Project
- Créateur : Anthony Velonis.
- Date : 1941.
- Technique : sérigraphie en couleurs.
- Source : https://www.loc.gov/item/98507251/
- Intérêt : affiche d'exposition ; relation graphique entre appareil photo, photographie et informations de l'événement.
- Avis droits affiché : « No known restrictions on publication ».
- Décision : candidate pour analyse de mise en page, en attente de revue des droits et de l'examen du fichier complet.

### B-004 — Be careful near machinery
- Créateur : Robert Lachenmann.
- Date : 1936–1941.
- Technique : gravure sur bois en couleurs.
- Source : https://www.loc.gov/item/98518717/
- Intérêt : sujet humain immédiatement identifiable, action et environnement liés à un thème précis ; palette et titrage graphiques.
- Avis droits affiché : « No known restrictions on publication ».
- Décision : candidate pour analyse de mise en page seulement. L'imagerie industrielle n'est pas un modèle à imposer à EventLink.

### B-005 — A book mark would be better!
- Créateur : Arlington Gregg.
- Date : 1936–1940.
- Technique : sérigraphie en couleurs.
- Source : https://www.loc.gov/item/2011645389/
- Intérêt : illustration figurative et accroche typographique intégrées dans une composition simple.
- Avis droits affiché : « No known restrictions on publication ».
- Décision : candidate pour analyse de mise en page, en attente de revue des droits.

### B-006 — Don't gum up a book
- Créateur : Arlington Gregg.
- Date : 1936–1940.
- Technique : sérigraphie en couleurs.
- Source : https://www.loc.gov/pictures/item/2011645391/
- Intérêt : contraste coloré, illustration narrative et hiérarchie d'affiche concise.
- Avis droits affiché : « No known restrictions on publication ».
- Décision : candidate pour analyse de mise en page, en attente de revue des droits.

### B-007 — Keep Us Flying!
- Créatrice : Betsy Graves Reyneau.
- Date : 1943.
- Source : https://www.si.edu/object/nmaahc_2011.168
- Sujet : portrait illustré de l'aviateur Robert W. Deiz, avec titre et appel à l'action.
- Statut de droits indiqué par le Smithsonian sur la page de l'objet : domaine public pour le média présenté.
- Intérêt : campagne historique, sujet héro fort et articulation entre portrait, titre et appel à l'action.
- Décision : candidate Dataset B pour l'étude de la composition. Le visuel complet contient du texte et une personne identifiable ; ne pas le mettre dans Dataset A tel quel. Toute extraction de l'illustration serait un dérivé à examiner séparément.

## Dataset A — œuvres examinées mais non retenues

### A-001 — Springtime
- Artiste : Jean-Baptiste Carpeaux, 1871.
- Source : https://www.si.edu/object/springtime:saam_1929.8.395
- Statut affiché : CC0.
- Observation : buste en marbre isolé sur fond sombre ; pas de texte ni de logo.
- Décision : écartée du lot de fine-tuning. Bien que le statut CC0 soit intéressant, l'œuvre est une photographie d'une sculpture de musée et ne correspond pas au langage visuel de campagne recherché.

### A-002 — Landscape with Rainbow
- Artiste : Robert S. Duncanson, 1859.
- Source : https://www.si.edu/object/landscape-rainbow:saam_1983.95.160
- Statut affiché : CC0.
- Observation : paysage peint panoramique avec arc-en-ciel, animaux et personnages.
- Décision : référence secondaire possible pour la couleur et la profondeur, mais pas une cible prioritaire de fine-tuning. C'est une peinture pastorale historique, pas un visuel de campagne promotionnelle.

## Limites et règles pour ce lot

1. « No known restrictions on publication » sur une notice LOC ne signifie pas automatiquement CC0 ni autorisation d'entraînement d'un modèle. La Library of Congress avertit qu'elle ne détient pas nécessairement les droits et que l'utilisateur doit vérifier les restrictions éventuelles.
2. Le statut CC0 ou domaine public affiché par un musée doit être conservé depuis la notice de l'œuvre précise. Les droits de tiers, droits à l'image, marques et autres restrictions doivent rester examinés séparément.
3. Aucune affiche complète du Dataset B ne doit être fournie au fine-tuning du générateur d'images du Dataset A.
4. Aucun fichier binaire n'a été téléchargé dans ce lot. Les tentatives de téléchargement direct depuis le PC ont reçu des réponses HTTP 403/404 ; les fichiers originaux doivent être obtenus via une voie autorisée avant toute revue haute résolution.
5. Les candidats restent des pistes documentaires. La sélection de référence visuelle par l'équipe, la revue des droits et l'autorisation de traitement cloud sont trois validations distinctes.

## Sources institutionnelles

- Library of Congress — WPA Posters: https://www.loc.gov/free-to-use/wpa-posters/
- Library of Congress — Free to Use and Reuse: https://www.loc.gov/free-to-use/
- Smithsonian — Keep Us Flying!: https://www.si.edu/object/nmaahc_2011.168
- Smithsonian — Springtime: https://www.si.edu/object/springtime:saam_1929.8.395
- Smithsonian — Landscape with Rainbow: https://www.si.edu/object/landscape-rainbow:saam_1983.95.160