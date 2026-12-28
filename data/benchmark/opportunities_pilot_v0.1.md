# Corpus pilote d’opportunités EventLink — v0.1

**Collecte : 27 décembre 2026**  
**Nombre : 20 fiches**  
**Usage :** benchmark exploratoire Text2Image ; les fiches servent à construire les briefs et prompts. Aucune image n’est requise pour cette étape.

## Fiches collectées

| ID | Opportunité | Catégorie | Échéance | Zone / public |
|---|---|---|---|---|
| TI-OPP-001 | Bourses BID 2027–2028 | Bourse | 08/01/2027 | Pays membres BID, dont Bénin |
| TI-OPP-002 | Vice-Chancellor’s Africa Undergraduate Scholarship | Bourse | 31/01/2027 | Étudiants africains avec offre à Dundee |
| TI-OPP-003 | #MyLittleBigThing 2026/27 | Concours d’innovation | 31/12/2026 | Africains de 18 à 35 ans |
| TI-OPP-004 | AACOSE Youth Innovation Challenge | Concours d’innovation | 15/01/2027 | Africains de 18 à 35 ans |
| TI-OPP-005 | Continental Youth AI Challenge | Concours IA | 28/02/2027 | Solutions IA pour l’Afrique |
| TI-OPP-006 | Africa Futures Challenge | Challenge d’innovation | Pré-candidature : 15/01–28/02 | Étudiants, chercheurs, innovateurs, startups |
| TI-OPP-007 | OTL Downstream Innovation Challenge | Concours scientifique | 26/01–26/03/2027 | Africains de 18 à 27 ans |
| TI-OPP-008 | STAR.VISION Winter Internship | Stage | 15/01/2027 | Candidats internationaux ; présentiel en Chine |
| TI-OPP-009 | AI Solution Makers Hackathon | Hackathon | Inscriptions rolling | En ligne, international |
| TI-OPP-010 | Beyond the Prompt 2027 | Hackathon | Inscriptions ouvertes | En ligne ; restriction de prix liée à l’Australie |
| TI-OPP-011 | Africoders AI Build Challenge | Hackathon | 18–20/01/2027 | Événement virtuel annoncé pour le Nigeria |
| TI-OPP-012 | Deep Learning Indaba — Call for Papers | Appel scientifique | 28/12/2026 | Auteur basé en Afrique requis |
| TI-OPP-013 | Deep Learning Indaba — Call for Workshops | Appel à ateliers | 27/01/2027 | Propositions de sessions communautaires |
| TI-OPP-014 | Deep Learning Indaba — Call for African Datasets | Appel à jeux de données | 13/01/2027 | Détenteurs de datasets africains |
| TI-OPP-015 | Deep Learning Indaba — African Startups Track | Appel à startups | 13/01/2027 | Startups IA/ML/DL africaines |
| TI-OPP-016 | Deep Learning Indaba — Delegate applications | Conférence | 10/01/2027 | Étudiants, chercheurs, praticiens |
| TI-OPP-017 | Road to SWEAT 2027 | Concours de startups | 22/01/2027 | Startups pré-seed / seed, tout pays |
| TI-OPP-018 | AT SPARK AFRICA 2027 | Concours d’innovation | 31/01/2027 | Entreprises et équipes universitaires africaines, technologies d’assistance |
| TI-OPP-019 | NewSpace Africa Startup Pitch Competition | Concours de startups spatiales | 30/01/2027 | Startups du spatial africain ; ouverture annoncée le 28/12 |
| TI-OPP-020 | AfricaTech Prize 2027 | Prix de l’innovation | 10/02/2027 | Startups basées en Afrique avec traction commerciale |

## Précautions de qualité

- Les descriptions ont été reformulées en français à partir des pages officielles ; elles ne doivent pas être prises pour une traduction juridique des règlements.
- Les URL des sources originales sont conservées dans le champ `source_reference` de chaque objet JSON.
- Le champ `application_status` distingue les appels ouverts, les inscriptions continues, les simples inscriptions d’intérêt et les fenêtres qui n’ouvrent qu’en janvier.
- Certaines opportunités sont soumises à des restrictions spécifiques : offre universitaire préalable (Dundee), résidence australienne pour accéder aux prix (Beyond the Prompt), validation de l’hôte (Africoders), profil startup ou équipe universitaire (plusieurs concours).
- Les différentes candidatures du Deep Learning Indaba sont des appels séparés rattachés à une même conférence ; elles ont volontairement été gardées séparées car les publics, les objets soumis et les visuels attendus diffèrent.
- Le corpus ne contient aucune image et ne constitue pas un dataset d’entraînement LoRA.
- Les dates et statuts doivent être recontrôlés avant toute publication publique par EventLink, car les organisateurs peuvent modifier leurs appels.

## Statut du corpus

La collecte initiale des 20 fiches est effectuée. Avant génération, il restera à préparer et relire les briefs visuels, puis à exécuter les deux modèles sur les mêmes fiches.
