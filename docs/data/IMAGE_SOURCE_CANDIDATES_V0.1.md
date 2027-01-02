# Text2Image — Sources gratuites candidates pour les deux datasets (v0.1)

**Vérification des pages officielles : 2 janvier 2027**  
**Statut :** pistes de recherche seulement. Aucune œuvre n'est encore approuvée ni téléchargée.

Ce document distingue les plateformes de découverte des titulaires de droits. Une collection peut être intéressante sans que chacun de ses fichiers soit automatiquement admissible à notre dataset.

## 1. Dataset A — Visual Artworks

### Smithsonian Open Access — candidat prioritaire à examiner

- Portail : https://www.si.edu/openaccess
- FAQ officielle : https://www.si.edu/openaccess/faq
- Outils développeur : https://www.si.edu/openaccess/devtools

Le Smithsonian annonce plus de 5,2 millions d'objets numériques 2D et 3D. Les fichiers explicitement désignés CC0 peuvent être réutilisés, transformés et exploités commercialement sans frais ni autorisation du Smithsonian. La FAQ précise cependant que CC0 ne règle pas automatiquement les droits de tiers, les droits à l'image, les marques ou autres restrictions.

**Usage proposé :** examiner les objets CC0 qui peuvent fournir des visuels artistiques ou des matières visuelles pertinentes pour le Dataset A. Ce n'est pas une collection de key art promotionnel moderne : chaque candidat devra être évalué pour sa pertinence par rapport à la direction artistique EventLink.

**Filtre obligatoire :** la fiche individuelle doit afficher la désignation CC0 ; conserver l'URL de l'objet, son identifiant, le créateur, la preuve CC0, les éventuelles restrictions de tiers et les dimensions du média. Ne jamais inférer CC0 à partir du seul nom du musée ou de la collection.

### Wikimedia Commons — source secondaire à filtrer fichier par fichier

- Guide officiel de réutilisation : https://commons.wikimedia.org/wiki/Commons:Reusing_content_outside_Wikimedia/en
- Résumé des licences : https://commons.wikimedia.org/wiki/Commons:Reusing_content_outside_Wikimedia/licenses

Wikimedia Commons héberge des médias sous des licences différentes : domaine public, CC0, CC BY, CC BY-SA et d'autres conditions. La page de chaque fichier identifie le créateur, le statut du droit d'auteur et la licence.

**Usage proposé :** recherche ciblée de visuels artistiques, illustrations et rendus adaptés au Dataset A. Commencer par CC0 et domaine public dont la provenance est démontrable. Les autres licences restent en revue jusqu'à ce que leurs obligations soient explicitement jugées compatibles avec l'entraînement, le modèle adapté, l'usage commercial et la conservation des preuves.

## 2. Dataset B — Complete Posters

### Library of Congress — Free to Use and Reuse

- Portail des collections : https://www.loc.gov/free-to-use/
- WPA Posters : https://www.loc.gov/free-to-use/wpa-posters/
- Poster Parade : https://www.loc.gov/free-to-use/poster-parade/

La Library of Congress propose plus de 100 ensembles de contenus présentés comme libres à utiliser et réutiliser. La collection WPA comprend des affiches créées de 1936 à 1943 pour annoncer des expositions, activités communautaires, spectacles, programmes de santé et programmes éducatifs. La page met notamment en avant des affiches intitulées « Keeping up with science », « Careers ahead » et « Photography exhibition ».

**Usage proposé :** première source candidate pour étudier des structures d'affiches complètes : titre, illustration héro, organisation du contenu, contraste, lecture, marges et hiérarchie. Ces affiches sont historiques ; elles ne représentent pas à elles seules le style moderne ou 3D recherché pour EventLink.

**Filtre obligatoire :** ouvrir la notice de chaque affiche et vérifier son statut, ses éventuelles exceptions, son créateur, sa provenance et les conditions de réutilisation. L'appartenance à un ensemble « Free to Use and Reuse » en fait une piste prioritaire, mais nous conservons quand même la preuve individuelle avant de l'approuver pour une utilisation déterminée. La permission de consultation ou de référence humaine n'est pas automatiquement enregistrée comme permission d'entraînement IA.

## 3. Openverse — moteur de découverte, pas autorité de licence

- Portail : https://openverse.org/
- Documentation : https://docs.openverse.org/api/

Openverse agrège des œuvres sous licences Creative Commons ou dans le domaine public et fournit une API accessible gratuitement, avec des limites d'utilisation. Sa propre documentation avertit qu'il ne garantit pas l'exactitude des informations de licence ni des attributions.

**Usage proposé :** découvrir des candidats pour A ou B, puis revenir à la page du créateur ou à la notice institutionnelle originale. Aucun résultat Openverse n'entre directement dans le manifeste approuvé sans cette vérification.

## 4. Sources exclues par défaut pour notre entraînement

- **Unsplash :** les conditions générales interdisent l'utilisation des images dans des datasets ML/IA ou pour entraîner des modèles, sauf dispositif d'autorisation spécifique. Ne pas ingérer sans autorisation écrite compatible.
- **Pexels :** les conditions interdisent la collecte automatisée ou systématique destinée à des usages ML/IA sans autorisation expresse. Ne pas ingérer sans autorisation écrite compatible.
- **Pinterest :** découverte visuelle seulement. Ne pas scraper ni télécharger en masse. Retrouver l'auteur et la source originale ; la présence d'un Pin ne confère aucun droit sur l'image.

## 5. Procédure de collecte proposée

Pour chaque candidat :
1. enregistrer l'URL de la notice originale et l'URL du fichier ;
2. vérifier la licence ou le statut de domaine public directement sur la notice ;
3. vérifier que l'usage envisagé correspond au corpus A ou B ;
4. vérifier séparément l'entraînement IA, l'usage commercial du modèle adapté et le traitement cloud si l'image doit servir à l'apprentissage ;
5. vérifier les droits à l'image, logos, marques, sponsors et autres éléments de tiers ;
6. télécharger uniquement après vérification, puis conserver le fichier original et calculer son SHA-256 ;
7. créer la fiche de manifeste correspondante et laisser son statut en attente jusqu'à la revue humaine.

Si la page originale est inaccessible, ambiguë ou contradictoire, ne pas télécharger le fichier pour entraînement. Conserver éventuellement l'URL comme piste non résolue, jamais comme actif approuvé.

## 6. Décision de départ

- Dataset A : commencer par explorer les actifs Smithsonian explicitement CC0 et les œuvres CC0 / domaine public vérifiées sur leur source originale.
- Dataset B : commencer par la collection WPA Posters et Poster Parade de la Library of Congress, en vérifiant chaque notice individuelle.
- Openverse et Wikimedia Commons servent de canaux de découverte complémentaires, avec vérification à la source.
- Aucun quota ne justifie d'abaisser les exigences de droits ou de qualité.

## Sources officielles consultées

- Smithsonian Open Access FAQ : https://www.si.edu/openaccess/faq
- Smithsonian Open Access Developer Tools : https://www.si.edu/openaccess/devtools
- Library of Congress Free to Use and Reuse : https://www.loc.gov/free-to-use/
- Library of Congress WPA Posters : https://www.loc.gov/free-to-use/wpa-posters/
- Wikimedia Commons Reusing content outside Wikimedia : https://commons.wikimedia.org/wiki/Commons:Reusing_content_outside_Wikimedia/en
- Openverse API documentation : https://docs.openverse.org/api/
- Unsplash Terms : https://unsplash.com/terms
- Pexels Terms and Conditions : https://help.pexels.com/hc/en-us/articles/900005880463-What-are-the-Terms-and-Conditions
