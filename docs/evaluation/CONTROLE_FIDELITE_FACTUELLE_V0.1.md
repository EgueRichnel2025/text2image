# Contrôle de fidélité factuelle — Text2Image v0.1

Date : 28 décembre 2026

## Principe
Text2Image doit produire une illustration éditoriale fidèle au sens de la fiche, pas une photographie prétendant documenter un événement réel. Le système peut choisir une scène visuelle cohérente, mais doit distinguer :
1. les faits explicitement présents dans la fiche ;
2. les choix artistiques utilisés uniquement pour rendre le sujet visible ;
3. les informations inconnues qui ne doivent pas être transformées en faits.

Un espace de travail générique peut être un décor illustratif. Il ne doit pas être présenté comme le lieu réel de l'événement. Un ordinateur peut visualiser une activité numérique ; il ne doit pas être décrit comme un produit réellement développé si la source ne le confirme pas.

## TI-OPP-005 — Continental Youth AI Challenge
Faits confirmés :
- Le concours invite les jeunes innovateurs à proposer une solution d'IA répondant à un défi africain.
- Les thèmes affichés couvrent plusieurs domaines, notamment langues africaines, agriculture, santé, éducation, climat et services publics.
- L'inscription est annoncée comme gratuite.
- Un grand prix global et des prix par catégorie sont annoncés.

Choix visuels autorisés :
- Une équipe de jeunes innovateurs qui collabore autour d'un ordinateur.
- Une représentation abstraite de l'intelligence artificielle et des données.
- Un espace de travail générique traité comme un décor éditorial.
- Une illustration 3D semi-réaliste et une composition unique.

Interprétations interdites ou non étayées :
- Dire que les solutions doivent être open source ou gratuites : seule l'inscription est annoncée gratuite.
- Attribuer un secteur précis à la solution représentée.
- Inventer une application, un appareil, un robot physique ou un prototype matériel.
- Inventer le lieu réel, un logo, un montant, une date ou une récompense déjà remportée.

## TI-OPP-020 — AfricaTech Prize 2027
Faits confirmés :
- Les startups candidates sont basées en Afrique et utilisent la technologie pour répondre à des défis économiques, sociaux ou environnementaux.
- Les produits sont commercialisés sur au moins un marché africain et les entreprises doivent démontrer une traction.
- Plusieurs secteurs sont éligibles, mais aucun secteur précis n'est attribué à une startup particulière.
- Les six finalistes seront invités à Paris pour pitcher devant un jury d'investisseurs et de décideurs.

Choix visuels autorisés :
- Une équipe fondatrice présentant un produit technologique générique et non marqué.
- Un pitch illustratif pour une startup finaliste, sans faire croire que toutes les candidatures sont finalistes.
- Un espace d'exposition ou de présentation générique, non identifié comme un stand réel de VivaTech.
- Un produit technologique non spécifié, sans lui attribuer un secteur.

Interprétations interdites ou non étayées :
- Remplacer le produit déjà commercialisé par un prototype non confirmé.
- Choisir arbitrairement la fintech, la santé, l'agriculture ou tout autre secteur pour une startup particulière.
- Présenter RFI, France 24 ou VivaTech comme des startups candidates.
- Présenter toutes les candidatures comme finalistes ou dire qu'un prix a déjà été remporté.
- Inventer des statistiques, montants, noms de sociétés, logos ou chiffres de traction.

## Grille d'évaluation séparée

### Fidélité factuelle
- PASS : aucune affirmation factuelle non étayée ; les choix de décor restent clairement illustratifs.
- PARTIAL : sens global correct, mais des détails non confirmés apparaissent ou un fait important est omis/mal décrit.
- FAIL : contradiction factuelle ou invention qui change le sens de l'opportunité.

### Qualité visuelle
- PASS : sujet clair, composition cohérente, scène unique, anatomie et objets crédibles, format 16:9 exploitable.
- PARTIAL : image globalement utilisable après correction de prompt ou retouche limitée.
- FAIL : mosaïque non voulue, texte/logo inventé gênant, sujet ambigu, artefacts majeurs ou composition inutilisable.

Les deux verdicts sont indépendants : une image peut être visuellement belle mais factuellement trompeuse.
