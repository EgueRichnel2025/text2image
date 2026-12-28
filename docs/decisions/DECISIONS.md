# Text2Image — Validations et décisions

Ce document est la référence des décisions explicites de l'utilisateur. Les recommandations techniques encore à tester sont séparées des décisions validées.

## 1. Décisions validées

### Nom et objectif — 27 décembre 2026
- **Nom du projet : Text2Image.**
- Développer un système capable de comprendre un texte et de générer une image qui représente fidèlement son contenu.

### Premier périmètre — 27 décembre 2026
- Commencer par les opportunités EventLink : bourses, stages, formations, hackathons et événements similaires.
- Généraliser à d'autres types de textes dans une étape ultérieure.

### Compréhension et prompts — 27 décembre 2026
- Analyser le texte avant de générer l'image.
- Construire un brief visuel structuré, puis un prompt adapté au modèle.
- Le brief/prompt doit comporter des éléments contrôlables : sujet, scène, acteurs et objets, action, environnement, composition, style, ambiance, couleurs, éléments à inclure et à éviter.
- Distinguer les faits présents dans le texte des choix artistiques ; ne pas inventer de faits.

### Direction artistique EventLink — 27 décembre 2026
- Garder une identité visuelle EventLink cohérente et reconnaissable, avec des adaptations selon le contenu de chaque opportunité.
- L'image doit représenter directement l'événement ou l'opportunité. Aucun style artistique unique n'est imposé à ce stade : le rendu doit servir la représentation fidèle.
- Format paysage **16:9**.
- Ajouter le logo officiel d'EventLink dans un coin inférieur après la génération, par composition séparée. Ne pas demander au générateur de redessiner le logo.
- Les couleurs de la marque sont une référence, mais ne doivent pas être artificiellement imposées aux scènes si cela nuit au réalisme.

### Génération dans EventLink — 27 décembre 2026
- Lorsqu'une opportunité ne possède pas d'image, Text2Image génère automatiquement une image, sans demander à un membre de choisir parmi plusieurs propositions.
- Prévoir éventuellement une action de régénération si l'image n'est pas satisfaisante.
- Les multiples variantes sont autorisées pendant le benchmark interne, mais pas dans le parcours normal de publication.

### Stratégie modèle et licences — 27 décembre 2026
- Démarrer à partir de modèles pré-entraînés.
- Privilégier des modèles dont la licence autorise clairement l'utilisation commerciale ; Apache 2.0 est la préférence actuelle, avec respect de ses obligations.
- Étudier une adaptation avec nos propres données, notamment LoRA si le modèle et sa licence le permettent.
- Commencer par une baseline sans LoRA. N'adapter le modèle que si les évaluations révèlent des limites persistantes que les prompts et les paramètres ne corrigent pas.
- **Générateur par défaut sélectionné le 27 décembre 2026 : Z-Image-Turbo** (Tongyi-MAI/Z-Image-Turbo), sur la base des fiches et documentations officielles. C'est une sélection documentaire provisoire en attente d'une validation visuelle sur le corpus EventLink ; elle ne doit pas être présentée comme un benchmark gagné.

### Environnement d'entraînement — 27 décembre 2026
- Utiliser Kaggle pour les notebooks et les expériences d'entraînement.
- Vérifier au moment de l'expérience le GPU attribué, la VRAM, la RAM, les quotas, la durée de session et le stockage persistant.

### Organisation du travail — 27 décembre 2026
- Présenter les décisions par groupes de **trois questions maximum**.
- Avancer progressivement et ne pas soumettre toutes les questions en même temps.

## 2. Shortlist initiale — remplacée par la sélection documentaire du 27 décembre 2026

Les candidats proposés initialement pour le benchmark d'inférence étaient :
- **FLUX.2 Klein 4B distillé** — `black-forest-labs/FLUX.2-klein-4B`.
- **Z-Image-Turbo** — `Tongyi-MAI/Z-Image-Turbo`.

Les fiches officielles déclarent Apache 2.0 pour ces deux modèles. Cette shortlist est conservée comme historique. La décision actuelle est consignée dans la section « Sélection documentaire du générateur » ci-dessous.

Distinction technique :
- FLUX.2 Klein 4B distillé est destiné à l'inférence rapide ; FLUX.2 Klein 4B Base est non distillé et destiné notamment au fine-tuning.
- Z-Image-Turbo est la variante rapide ; Z-Image complet est le modèle de base orienté contrôle et adaptation.

## 3. Points restant à préciser

- Corpus de fiches EventLink pour le benchmark.
- Méthode d'évaluation (grille humaine, métriques automatiques et jugement multimodal).
- Origine, volume et droits des éventuelles images d'entraînement.
- Résolution de sortie exacte et placement précis du logo.
- Validation empirique de Z-Image-Turbo sur les images du pilote ; réexaminer FLUX.2 Klein 4B seulement si des défauts sont constatés.
- Architecture et hébergement de la génération en production.

## 4. Historique des livrables

- 2026-12-27 : dossier de projet et registre des décisions créés.
- 2026-12-27 : README, conception technique v0.2, guide d'identité visuelle EventLink v0.1 et note sur le matériel créés.
- 2026-12-27 : machine locale inspectée : NVIDIA GeForce MX550 avec 2 Go de VRAM, 14 Go de RAM et environ 191 Go de stockage libre sur la partition système.
- 2026-12-27 : étude des modèles versionnée jusqu'à v0.3 ; les études précédentes sont conservées dans `research/`.
- 2026-12-27 : décisions de génération automatique, licence commerciale, shortlist de benchmark et baseline avant LoRA enregistrées.

## Validations et précisions — jeu de données et évaluation (27 décembre 2026)

- **Validé :** évaluer les images avec une métrique de correspondance texte-image (CLIP ou similaire), un évaluateur multimodal et une grille humaine.
- **Validé dans le principe :** rechercher des images sur le Web, en explorant notamment Pinterest comme source d'inspiration et de découverte, mais uniquement réutiliser les images si les droits couvrent l'entraînement IA et l'exploitation commerciale.
- Le corpus pilote de 15 à 20 fiches est uniquement destiné à vérifier le pipeline et lancer une comparaison exploratoire. Il ne constitue pas un corpus de fine-tuning ni un benchmark final robuste.
- Les données sont séparées en corpus pilote, corpus final d'évaluation, corpus de compréhension/prompts et éventuel corpus image-caption d'entraînement LoRA.
- Le volume LoRA reste à déterminer seulement si la baseline révèle un défaut persistant ; plusieurs centaines d'exemples de qualité sont un ordre de grandeur à étudier, pas un quota définitivement arrêté.
- Les fiches de test final ne seront jamais utilisées pour entraîner ou adapter le générateur.
- **Pinterest :** ne pas scraper ni aspirer ses Pins pour l'entraînement. Ses conditions développeur interdisent l'usage de Pinterest Data pour entraîner des modèles IA/ML sans autorisation écrite préalable expresse. Remonter à la source originale et conserver une preuve des droits.
- Livrables créés : stratégie de données et d'évaluation v0.1, plan de benchmark v0.1, gabarit de fiche EventLink, gabarit de revue humaine et manifeste de droits.


## Avancement du benchmark pilote — 27 décembre 2026

- Le corpus `opportunities_pilot_v0.1.json` contient 20 opportunités référencées ; aucune image n'est requise pour le benchmark text-to-image.
- `briefs_pilot_v0.1.json` contient un brief par opportunité. Le brief de TI-OPP-010 a été corrigé pour représenter une démonstration logicielle d'automatisation, sans robot physique non justifié par la fiche.
- `prompts_pilot_v0.1.json` contient 40 prompts appariés : un format structuré sérialisable en JSON pour FLUX.2 Klein 4B et une description naturelle détaillée pour Z-Image-Turbo. Les deux prompts d'une paire décrivent la même scène.
- Paramètres de départ documentés : FLUX.2 Klein 4B (4 étapes, guidance 1.0) ; Z-Image-Turbo (9 étapes demandées, guidance 0.0). Dimensions visées : 1024 × 576, à valider sur Kaggle.
- Le notebook `notebooks/text2image_eventlink_benchmark_v0.1.ipynb` est créé. Il commence par diagnostiquer GPU, VRAM, RAM et stockage, puis génère une seule image test par modèle avant d'autoriser le lot complet.
- Validation locale effectuée : fichiers JSON valides, 20 briefs, 20 paires de prompts (40 prompts), identifiants alignés ; notebook JSON valide et cellules Python syntaxiquement analysables.
- **Non effectué :** aucune génération n'a encore été exécutée ; aucune performance ni qualité de modèle n'a été mesurée. Le notebook doit être importé et exécuté sur Kaggle avec son GPU attribué.


## Publication Kaggle — 27 décembre 2026

- Jeton API isolé installé dans `/home/richnel/.kaggle-cephasegue/access_token` ; permissions fichier 600. Le cache du CLI confirme `cephasegue`. La valeur du jeton n'a pas été affichée.
- Dataset créé et visible dans les ressources du compte : `cephasegue/text2image-eventlink-pilot`.
- Notebook créé et visible : `cephasegue/text2image-eventlink-benchmark`, version 1 enregistrée sans exécution.
- Les deux ressources ont été publiées comme privées ; aucun drapeau de publication publique n'a été utilisé. Le notebook est associé au dataset pilote et configuré pour demander GPU et Internet.
- Première tentative d'exécution via `kaggle kernels push` refusée par Kaggle : `Your account is too new to run notebooks. Please try again later.` Aucun run GPU n'a commencé et aucune image n'a été générée.
- La documentation officielle Kaggle indique qu'une vérification d'identité supplémentaire est exigée pour les comptes créés après le 15 décembre 2025 afin d'exécuter les notebooks de tâches/benchmark. Faire vérifier l'état de vérification du compte Cephas avant de retenter ; en cas de blocage, contacter le support Kaggle.


## Sélection documentaire du générateur — 27 décembre 2026

- **Choix par défaut : Z-Image-Turbo** (Tongyi-MAI/Z-Image-Turbo). La documentation officielle classe sa qualité visuelle « Very High », met en avant le photoréalisme et l'adhérence aux instructions, indique 8 passages DiT et la licence Apache 2.0.
- Réglages Diffusers conformes à la model card : ZImagePipeline, num_inference_steps=9 (8 passages DiT effectifs), guidance_scale=0.0, aucun negative_prompt.
- FLUX.2 Klein 4B reste une alternative : très rapide, génération/édition multi-référence, mais orienté inférence à haut volume. Il ne sera pas maintenu comme deuxième générateur obligatoire de la baseline.
- Le choix est fondé sur la documentation, pas sur un résultat visuel interne : le test sur TI-OPP-001 puis la revue des 20 images restent à faire.
- La diversité plus faible annoncée pour Z-Image-Turbo est acceptée pour la première version qui produit une seule image par opportunité ; ce point doit être contrôlé par la revue humaine.
- Le notebook comparatif soumis sous habiregue et encore en file d'attente est un ancien essai. Il n'est plus un prérequis et aucune nouvelle exécution comparative ne doit être soumise.
- Livrables créés : docs/SELECTION_MODELE_V0.1.md et scripts/generate_zimage_turbo.py.

- Notebook Kaggle mono-modèle créé sous le compte privé habiregue : habiregue/text2image-z-image-turbo-baseline, version 1 enregistrée avec --no-run ; GPU et Internet demandés, dataset privé habiregue/text2image-eventlink-pilot attaché. Le notebook démarre par un diagnostic GPU, puis ne génère que TI-OPP-001 ; le lot de 20 reste désactivé par défaut. URL : https://www.kaggle.com/code/habiregue/text2image-z-image-turbo-baseline.


## Révision de prompt V0.2 — TI-OPP-001 — 27 décembre 2026

- Observation V1 : l'image est photoréaliste et fidèle à la scène, mais le modèle a créé un faux en-tête et des marques graphiques sur le document.
- Action : produire prompts_pilot_v0.2.json sans modifier les 20 IDs ni les prompts FLUX historiques. Seul le prompt Z-Image-Turbo de TI-OPP-001 est remplacé.
- Consignes V2 : feuilles totalement vierges, aucun texte/caractère/ligne/case/en-tête/logo/emblème/sceau/icône/tampon/signature/QR code/filigrane/graphisme ; surfaces inclinées, partiellement masquées et légèrement hors du plan de netteté ; écran d'ordinateur neutre ou tourné.
- Conservation : la sortie V1 reste intacte ; la sortie V2 est isolée dans text2image_zimage_turbo_v0_2.
- Le notebook V2 utilise prompts_pilot_v0.2.json, journalise prompt_version=v0.2 et conserve RUN_FULL_PILOT=False.
- Le second test doit être revu avant toute génération des 19 autres images.


## Révision ciblée du prompt V0.3 — 28 décembre 2026

- Inspection de l’image V0.2 téléchargée : rendu photoréaliste, mais pseudo-lignes sur le document et marques sur l’écran du portable.
- Action : V0.3 montre uniquement le verso vierge du document côté caméra ; les éventuelles faces imprimées sont masquées côté étudiant ; les pages additionnelles restent face cachée dans une chemise fermée ; le portable est complètement fermé.
- Portée : seul le champ `z_image_turbo_prompt` de `TI-OPP-001` change ; les 20 identifiants, les 19 autres prompts et les prompts FLUX sont conservés.
- Notebook : sortie isolée `text2image_zimage_turbo_v0_3`, `PROMPT_VERSION=v0.3`, GPU guard conservé, `RUN_FULL_PILOT=False`.
- Validation à venir : générer uniquement TI-OPP-001 V0.3 et inspecter l’image originale avant tout lancement des 19 autres opportunités.


## Mise à jour — environnement d'entraînement et premier modèle (28 décembre 2026)

- Décision utilisateur : utiliser Google Colab comme environnement du premier entraînement, à la place du parcours Kaggle prévu initialement pour cette expérience. L'accès au GPU gratuit reste soumis à la disponibilité et aux limites de Colab.
- Périmètre du notebook : entraîner le planificateur visuel qui convertit une fiche EventLink en brief structuré puis en prompt de génération.
- Modèle initial : Qwen/Qwen3-1.7B, adapté avec QLoRA 4 bits et PEFT. La fiche officielle du modèle déclare la licence Apache 2.0.
- Générateur d'images : Tongyi-MAI/Z-Image-Turbo reste pré-entraîné et séparé ; ce notebook ne réalise pas de LoRA sur le générateur d'images.
- Corpus : les 20 opportunités pilotes servent uniquement au premier essai du pipeline (16 train / 2 validation / 2 test). Elles ne constituent pas un corpus suffisant pour revendiquer une généralisation robuste.
- Livrables : colab/Text2Image_Visual_Planner_Training_Colab.ipynb et data/training/text2image_visual_planner_pilot_v0.1.zip.


## Révision du corpus et du notebook — 28 décembre 2026

- Corpus v0.2 préparé à partir des 20 fiches source conservées en v0.1 : 20 briefs révisés et 40 exemples supervisés (deux compositions par fiche).
- Les variantes partagent le même opportunity_id et doivent rester dans la même partition. Le split déterministe est 16 fiches train, 2 validation, 2 test, soit 32/4/4 exemples.
- La variation visuelle est conditionnée par une consigne interne distincte (scène directe ou composition alternative) afin d'éviter deux cibles contradictoires pour une entrée strictement identique.
- Le notebook Colab unique a été mis à jour pour charger le ZIP v0.2, valider le schéma exact, séparer par fiche source, et contrôler les 13 clés du brief à l'évaluation.
- Les 40 cibles restent synthétiques et dérivées de 20 fiches ; elles ne constituent pas 40 observations indépendantes et ne prouvent pas une généralisation production.
- Livrables : benchmark/AUDIT_DATASET_V0.2.md ; data/benchmark/briefs_pilot_v0.2.json ; data/benchmark/prompts_pilot_v0.5.json ; data/training/visual_planning_pairs_pilot_v0.2.json ; data/training/text2image_visual_planner_pilot_v0.2.zip ; notebook Colab version 0.2.

## Validation utilisateur — corpus v0.2.1 (28 décembre 2026)

- L'utilisateur a explicitement validé la revue éditoriale des 40 exemples et la candidate v0.2.1.
- Cette approbation autorise la préparation du nouveau notebook d'entraînement ; elle ne constitue pas une validation de performance du modèle.
- Candidate : data/training/text2image_visual_planner_pilot_v0.2.1_candidate.zip et data/training/visual_planning_pairs_pilot_v0.2.1_candidate.json.
- Rapport : benchmark/REVUE_40_EXEMPLES_V0.2.1_CANDIDATE_2026-12-28.md.
- Archive et adaptateur v0.2 conservés comme référence immuable.
- Jeu indépendant préparé : data/benchmark/independent_holdout_v0.1.zip, cinq fiches externes absentes des 20 sources d'entraînement.
- Les entrées modèle et le corrigé évaluateur sont séparés pour éviter toute fuite.
- Aucun nouvel entraînement n'a encore été lancé.

## Préparation des notebooks v0.2.1 — 28 décembre 2026

- Notebook d'entraînement créé : colab/Text2Image_Visual_Planner_Training_Colab_V0_2_1.ipynb.
- Il conserve le prompt système original v0.2 et utilise uniquement la candidate validée v0.2.1.
- Nouveau dossier de sauvegarde Google Drive : Text2Image/training_runs/text2image_visual_planner_qwen3_1_7b_v0_2_1/. Le notebook refuse d'écraser un run existant.
- Les deux sources historiques TI-OPP-005 et TI-OPP-020 sont étiquetées diagnostic interne, et non holdout indépendant.
- Notebook d'évaluation indépendante créé : colab/Text2Image_Visual_Planner_Independent_Holdout_Evaluation_V0_1.ipynb.
- Il utilise seulement data/benchmark/independent_holdout_inputs_v0.1.json ; la référence évaluateur reste séparée et n'est pas intégrée au code d'inférence.
- Les cellules Python des deux notebooks ont passé une vérification AST locale. Aucun entraînement, chargement GPU ou inférence Colab v0.2.1 n'a encore été exécuté.

