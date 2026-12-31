# Text2Image

Pipeline de conception d’affiches promotionnelles professionnelles et de génération de visuels pour les opportunités EventLink.

Text2Image transforme une fiche d’opportunité (bourse, formation, hackathon, stage, prix, etc.) en une affiche promotionnelle au format paysage 16:9. L’affiche présente autant d’informations vérifiées que possible, avec une direction artistique adaptée au contenu. Aucun objet visuel (personne, ordinateur, ampoule, code, etc.) n’est obligatoire.

## État technique

| Stack | Technologie / version de référence | État |
|---|---|---|
| Données supervisées | 20 fiches sources, 40 paires v0.2.1 candidate | Préparées et auditées |
| Visual planner | Qwen/Qwen3-1.7B + QLoRA NF4 / PEFT | Adaptateur v0.2.1 entraîné |
| Adaptateur | models/visual_planner/v0.2.1/adapter | Récupéré et vérifié |
| Prompt engineering | Brief JSON contrôlé puis prompt anglais | Méthode documentée |
| Image generation | Tongyi-MAI/Z-Image-Turbo | Baseline retenue, poids non inclus |
| Compositing | Pillow + OpenCV | Prototypes déterministes |
| Évaluation | Contrôle de schéma, revue factuelle, holdout et revue visuelle | En cours de consolidation |

Le modèle reste expérimental. Le corpus est petit et la conformité JSON ne prouve ni la fidélité factuelle ni la généralisation. Le holdout indépendant de cinq opportunités est séparé des données de développement.

## Architecture fonctionnelle

~~~text
Fiche EventLink et sources officielles
    |
    v
Normalisation + liste blanche des faits affichables
    |
    +-------------------------------+
    |                               |
    v                               v
Texte exact de l’affiche       Brief artistique sans texte
    |                               |
    |                               v
    |                         Z-Image-Turbo
    |                         image de fond uniquement
    |                               |
    +---------------+---------------+
                    v
       Composition déterministe Pillow
       typographie + blocs + visuel
                    |
                    v
       Contrôles de provenance / débordement
                    |
                    v
       Revue factuelle + revue visuelle
                    |
                    v
             Publication EventLink
~~~

Le planner Qwen3-1.7B + QLoRA v0.2.1 reste conservé dans le dépôt pour les expériences de planification. La première version de l’affiche ne lui délègue ni les faits publics ni les textes finaux.

## Composition d’affiches promotionnelles (prototype v0.1)

Un premier moteur déterministe est disponible dans `src/text2image/composition/opportunity_poster.py`. Il conserve le planner QLoRA et Z-Image-Turbo existants, mais sépare strictement le contenu textuel exact du visuel d’arrière-plan.

- Les textes publics proviennent d’une liste blanche de champs source explicites : titre, catégorie, organisateur, description et informations optionnelles (public, éligibilité, domaines, durée, format, lieu, dates, avantages, récompenses, modalités, etc.).
- Les notes internes, dates de collecte, états techniques et sorties du planner ne sont jamais affichés.
- La description complète doit tenir sur l’affiche. Si le titre, une information ou la mise en page ne tient pas sans couper le contenu, le rendu échoue au lieu de supprimer silencieusement une donnée.
- Le sidecar conserve les valeurs exactes du titre, de la catégorie, de l’organisateur, de la description et des informations affichées, ainsi que les empreintes SHA-256 de la fiche source, du poster, du prompt artistique et de l’icône officielle.
- Le brief artistique `.artwork_prompt.txt` demande un visuel réaliste et éditorial, sans texte et sans imposer de personnes, d’ordinateur ou d’objet cliché.
- `scripts/generation/generate_poster_artwork_zimage.py` peut utiliser ce brief avec le Z-Image-Turbo existant pour générer un fond d’affiche sans texte. Cette commande exige CUDA et ne produit qu’un aperçu non approuvé. La génération GPU réelle n’a pas encore été exécutée sur cette branche ; les tests du CLI utilisent un pipeline simulé.
- Le compositeur ajoute les textes avec des polices réelles et appose la véritable icône carrée EventLink après vérification de son fichier de provenance et de son SHA-256. Un artwork externe sans sidecar est marqué non vérifié ; un sidecar incohérent bloque le rendu.
- Les fichiers existants ne sont jamais remplacés sans l’option explicite `--overwrite`. Le prototype ne publie rien : les revues factuelle et visuelle restent obligatoires.

Exemple de prévisualisation :

~~~bash
PYTHONPATH=src python scripts/composition/render_opportunity_poster.py \
  --source-json data/benchmark/opportunities_pilot_v0.1.json \
  --opportunity-id TI-OPP-009 \
  --output outputs/posters/TI-OPP-009.png
~~~

Pour compléter le visuel, Z-Image-Turbo peut générer le fond sans texte à partir du brief lié à l’aperçu :

~~~bash
python scripts/generation/generate_poster_artwork_zimage.py \
  --poster-metadata outputs/posters/TI-OPP-009.json \
  --prompt-file outputs/posters/TI-OPP-009.artwork_prompt.txt \
  --output outputs/artwork/TI-OPP-009.png

PYTHONPATH=src python scripts/composition/render_opportunity_poster.py \
  --source-json data/benchmark/opportunities_pilot_v0.1.json \
  --opportunity-id TI-OPP-009 \
  --artwork outputs/artwork/TI-OPP-009.png \
  --output outputs/posters/TI-OPP-009.png \
  --overwrite
~~~

Le guide et les limites de cette première tranche sont documentés dans `docs/composition/OPPORTUNITY_POSTER_V0.1.md`. L’intégration au pipeline de production après approbation factuelle est une étape distincte ; ce CLI reste un outil de prévisualisation.

Le run GPU complet du premier poster EventLink est préparé dans `notebooks/kaggle/generation/v0_3_0/`. Son protocole, ses sorties attendues et ses contrôles de revue sont documentés dans `docs/composition/KAGGLE_OPPORTUNITY_POSTER_V0.3.md`.

## Installation locale

Python 3.10 ou plus récent est requis.

~~~bash
git clone https://github.com/EgueRichnel2025/text2image.git
cd text2image
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev,composition]"
~~~

Les dépendances lourdes sont séparées :

~~~bash
# Entraînement / inférence QLoRA (Linux + GPU NVIDIA recommandé)
python -m pip install -e ".[planner-training]"

# Génération Z-Image-Turbo (GPU NVIDIA recommandé)
python -m pip install -e ".[image-generation]"
~~~

Les versions utilisées durant l’entraînement v0.2.1 sont aussi listées dans requirements/planner-training.txt. Les notebooks Colab/Kaggle conservent leurs propres contrôles de runtime.

## Modèle v0.2.1

L’adaptateur QLoRA et ses fichiers de tokenizer sont fournis dans :

~~~text
models/visual_planner/v0.2.1/
├── adapter/
│   ├── adapter_config.json
│   ├── adapter_model.safetensors
│   ├── tokenizer.json
│   ├── tokenizer_config.json
│   └── chat_template.jinja
├── run_config.json
├── training_history.json
└── training_report.json
~~~

Le modèle de base Qwen/Qwen3-1.7B n’est pas copié dans le dépôt : il est téléchargé depuis Hugging Face à l’inférence. Les poids Z-Image-Turbo ne sont pas inclus non plus.

Résultat d’entraînement vérifié : huit époques, meilleure perte de validation 1.345904678106308 (époque 7). Le diagnostic de format interne est passé de 0/4 à 4/4 sur les exemples TI-OPP-005 et TI-OPP-020. Ces exemples ont déjà servi au développement des prompts ; ils ne constituent pas un test indépendant.

## Inférence du visual planner

Le planner est appelable depuis Python, sans reprendre le code d'un notebook :

~~~python
from text2image.planner.inference import load_visual_planner

runtime = load_visual_planner("models/visual_planner/v0.2.1/adapter")
plan = runtime.generate_plan("Fiche EventLink vérifiée : ...")
~~~

L'implémentation exige un GPU CUDA pour le chargement QLoRA 4-bit. generate_raw permet de conserver une sortie brute pour l'évaluation ; generate_plan vérifie le contrat JSON. Ces contrôles ne remplacent pas la vérification factuelle.

Détails : docs/workflows/INFERENCE_VISUAL_PLANNER_V0_2_1.md.

## Exécution et validation

~~~bash
make test
make validate
# Après planification et revue factuelle explicite :
python scripts/pipeline/record_factual_review.py \
  --artifact-dir outputs/pipeline/TI-OPP-001/<RUN_ID> \
  --decision approved \
  --reviewer "Nom ou rôle du relecteur" \
  --notes "Source officielle comparée au brief."
python scripts/generation/generate_zimage_turbo.py \
  --approved-artifact-dir outputs/pipeline/TI-OPP-001/<RUN_ID>
~~~

La génération de production vérifie la décision de revue et les empreintes SHA-256 de la source, du plan et des prompts. Les modes directs `--opportunity-id` et `--all` restent réservés aux benchmarks/recherches et affichent un avertissement. Z-Image-Turbo exige CUDA ; le GPU local MX550 2GB n'est pas considéré suffisant pour cette baseline.

Après le rendu, `scripts/pipeline/composite_eventlink_logo.py` peut ajouter l'actif officiel EventLink dans un coin inférieur sans écraser l'image brute ; l'actif doit être fourni explicitement. Guide : [docs/workflows/LOGO_COMPOSITION_V0.1.md](docs/workflows/LOGO_COMPOSITION_V0.1.md).

Après approbation factuelle, scripts/pipeline/run_approved_visual_pipeline.py enchaîne la génération Z-Image-Turbo et le compositing du logo officiel, vérifie les empreintes et s'arrête avant la revue humaine. Guide : [docs/workflows/APPROVED_VISUAL_RUN_V0.1.md](docs/workflows/APPROVED_VISUAL_RUN_V0.1.md).

Les rendus historiques sont comparables dans une galerie locale produite par python scripts/evaluation/build_visual_review_gallery.py. Elle calcule les empreintes des cinq références, les marque toutes comme non approuvées et crée une feuille CSV pour la revue humaine. Guide : [docs/evaluation/VISUAL_REFERENCE_GALLERY_V0.1.md](docs/evaluation/VISUAL_REFERENCE_GALLERY_V0.1.md).

Après le rendu, une revue humaine distincte peut enregistrer la fidélité factuelle et la qualité visuelle de l’image avec `scripts/pipeline/record_image_review.py`. Elle est liée par SHA-256 aux fichiers inspectés et n’est pas un jugement automatique. Guide : [docs/workflows/IMAGE_REVIEW_V0.1.md](docs/workflows/IMAGE_REVIEW_V0.1.md).

## Données et séparation du holdout

- data/training contient les datasets supervisés versionnés.
- data/benchmark contient les briefs, prompts, exemples et cas de revue.
- data/benchmark/holdout/v0.1/inputs contient uniquement les entrées destinées au modèle.
- data/benchmark/holdout/v0.1/reviewer_reference contient le corrigé factuel réservé à l’évaluateur.
- Le notebook `notebooks/colab/evaluation/Text2Image_Visual_Planner_Independent_Holdout_Evaluation_V0_1.ipynb` évalue l’adaptateur v0.2.1 sur cinq fiches indépendantes, sans entraînement. Il sauvegarde chaque prédiction sur Google Drive et peut reprendre un run interrompu si les empreintes des entrées, du prompt et de l’adaptateur correspondent.

Ne jamais joindre reviewer_reference à un notebook d’entraînement ou d’inférence avant d’avoir sauvegardé les prédictions brutes. Après consultation des résultats, ce holdout devient un jeu de développement ; un futur test final doit utiliser de nouvelles sources.

## Structure du dépôt

- src/ : contrats et composants Python réutilisables.
- scripts/ : commandes de préparation, génération et validation.
- configs/ : configurations explicites des stacks.
- data/ : sources, données supervisées et benchmarks.
- models/ : adaptateurs entraînés et rapports.
- notebooks/ : notebooks Colab et Kaggle.
- benchmark/ : protocoles, audits et rapports d’évaluation.
- artifacts/ : exemples visuels sélectionnés et traces d’expériences.
- docs/ : conception, décisions, recherche et procédures.

## Licence et droits

Aucune licence de redistribution n’est déclarée pour ce dépôt ou ses datasets. Les images et contenus sources doivent être utilisés selon leurs droits respectifs. Le modèle de base et les modèles téléchargés conservent leurs propres conditions d’utilisation.

## Premier pipeline exécutable

La première tranche d'orchestration est disponible :

```bash
python scripts/pipeline/plan_opportunity.py --opportunity-id TI-OPP-001
```

Elle charge la fiche EventLink, construit l'entrée contextualisée du planner Qwen3, sauvegarde sa sortie brute, valide le contrat JSON puis contrôle les contradictions sémantiques les plus détectables (genre non sourcé, conflit de logo, personne seule/groupe et consignes d'éclairage). Les erreurs bloquent l'export du prompt ; les avertissements sont conservés pour la revue humaine.

Chaque exécution est conservée dans `outputs/pipeline/<OPPORTUNITY_ID>/<RUN_ID>/`. Le statut `ready_for_factual_review` ne vaut pas approbation factuelle. La revue humaine doit être enregistrée avec `record_factual_review.py` ; l'approbation est liée par empreintes aux fichiers exacts inspectés. Le CLI de production n'accepte que ce dossier approuvé et bloque toute modification ultérieure de la source, du plan ou du prompt. Les règles sémantiques restent heuristiques et ne certifient pas l'exactitude des faits.

Guide détaillé : [docs/workflows/PIPELINE_EVENTLINK_V0.1.md](docs/workflows/PIPELINE_EVENTLINK_V0.1.md).

## Inférence GPU Kaggle

Un notebook privé Kaggle exécute le pipeline sur trois fiches de développement avec l'adaptateur v0.2.1 et un accélérateur Tesla T4. Il ne réalise aucun entraînement et ne charge pas le holdout indépendant.

- Notebook historique : `notebooks/kaggle/inference/v0_1_0/`
- Notebook historique de validation prompt v0.3 : `notebooks/kaggle/inference/v0_2_0/`
- Notebook historique schema-first v0.3.1 (échec du contrat) : `notebooks/kaggle/inference/v0_3_1/`
- Baseline courante training-matched v0.4 : `notebooks/kaggle/inference/v0_4_0/`
- Guide v0.1 : [docs/workflows/KAGGLE_GPU_INFERENCE_V0.1.md](docs/workflows/KAGGLE_GPU_INFERENCE_V0.1.md)
- Guide du prompt v0.3 : [docs/prompting/SYSTEM_PROMPT_V0.3.md](docs/prompting/SYSTEM_PROMPT_V0.3.md)
- Guide du prompt v0.3.1 : [docs/prompting/SYSTEM_PROMPT_V0.3.1.md](docs/prompting/SYSTEM_PROMPT_V0.3.1.md)
- Guide de la baseline actuelle : [docs/workflows/KAGGLE_GPU_INFERENCE_V0.4.md](docs/workflows/KAGGLE_GPU_INFERENCE_V0.4.md)
- Générateurs reproductibles : `scripts/notebooks/create_kaggle_inference_notebook_v0_2.py`, `scripts/notebooks/create_kaggle_inference_notebook_v0_3_1.py` et `scripts/notebooks/create_kaggle_inference_notebook_v0_4.py`
