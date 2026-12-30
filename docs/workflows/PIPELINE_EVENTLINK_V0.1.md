# Exécuter le premier pipeline Text2Image pour EventLink

## Périmètre de cette version

La version 0.2.0 de cette première tranche orchestre les étapes suivantes :

1. chargement d'une fiche du dataset EventLink ;
2. normalisation et construction d'une entrée contextualisée ;
3. inférence du visual planner Qwen3 + adaptateur QLoRA ;
4. validation structurelle du JSON ;
5. validation sémantique déterministe des contradictions à haut niveau de confiance ;
6. sauvegarde du candidat, du brief, du rapport de validation et du prompt Z-Image-Turbo si aucun blocage n'est détecté.

La validation sémantique détecte notamment les attributs de genre non sourcés, les conflits de logos, les contradictions personne seule/groupe et certaines incohérences d'éclairage. Elle s'appuie sur des règles lexicales, pas sur une compréhension exhaustive de la scène. La fidélité factuelle n'est pas certifiée automatiquement. Une revue humaine reste obligatoire avant la génération. Après cette approbation, un lanceur dédié relie la génération Z-Image-Turbo, le compositing du logo et la préparation de la revue humaine post-génération ; il ne note jamais l'image à la place d'un humain.

## Prérequis

- Python 3.10 ou plus récent ;
- installation du dépôt avec `python -m pip install -e ".[planner-training]"` ;
- GPU NVIDIA/CUDA adapté au chargement de Qwen3-1.7B en 4-bit ;
- adaptateur disponible dans `models/visual_planner/v0.2.1/adapter`.

Le portable local avec MX550 2 GB n'est pas une cible d'exécution pour cette inférence. Utiliser un runtime GPU Colab/Kaggle compatible, en transférant le dépôt et l'adaptateur sans exposer les références réservées à l'évaluateur.

## Étape 1 — Générer le brief

Depuis la racine du dépôt :

```bash
python scripts/pipeline/plan_opportunity.py --opportunity-id TI-OPP-001
```

Le dataset par défaut est `data/benchmark/opportunities_pilot_v0.1.json`. Il est possible de remplacer le dataset, l'adaptateur ou le dossier de sortie :

```bash
python scripts/pipeline/plan_opportunity.py \
  --opportunity-id TI-OPP-001 \
  --dataset data/benchmark/opportunities_pilot_v0.1.json \
  --adapter-dir models/visual_planner/v0.2.1/adapter \
  --output-dir outputs/pipeline
```

Chaque exécution crée un nouveau dossier :

```text
outputs/pipeline/<OPPORTUNITY_ID>/<RUN_ID>/
├── source.json
├── planner_input.txt
├── planner_output_raw.txt
├── visual_plan_candidate.json
├── semantic_validation.json
├── visual_plan.json              # présent si aucune erreur sémantique bloquante
├── generation_prompt.txt         # présent si aucune erreur sémantique bloquante
├── z_image_prompts.json           # présent si aucune erreur sémantique bloquante
├── factual_review.json            # après décision explicite d'un relecteur
├── images/                        # après génération approuvée
└── manifest.json
```

La sortie brute du modèle et le manifeste sont conservés même si la validation structurelle échoue. Si le contrat JSON passe, `visual_plan_candidate.json` est sauvegardé avant la validation sémantique. En cas d'erreur sémantique, ce candidat et `semantic_validation.json` restent disponibles, le manifeste porte le statut `blocked_semantic_validation` et aucun prompt Z-Image n'est exporté. Les avertissements ne bloquent pas l'export : ils sont enregistrés avec le statut de validation `passed_with_warnings`. Un dossier existant n'est jamais écrasé.

## Étape 2 — Revue factuelle obligatoire

Ouvrir `source.json`, `visual_plan.json` et `manifest.json`.

Vérifier notamment :

- que les personnes, institutions, lieux, prix, montants et dates représentés sont soutenus par la fiche ;
- qu'une date absente reste inconnue ;
- que le statut de candidature n'est pas transformé en admission, sélection ou financement ;
- que `factual_basis` correspond à la fiche ;
- que les incertitudes sont visibles dans `uncertainties` ;
- que la scène représente le type réel d'opportunité, sans scène passe-partout.

Le statut `ready_for_factual_review` signifie que la sortie respecte le schéma JSON et qu'aucune erreur sémantique bloquante n'a été détectée. Des avertissements peuvent rester présents dans `semantic_validation.json`. Ce statut ne signifie pas que les faits ont été vérifiés ni que l'image est approuvée. Après décision explicite, `ready_for_image_generation` signifie qu'une approbation liée aux empreintes des artefacts est valide ; `rejected_factual_review` bloque la génération ; `image_generated` indique que le rendu est terminé et tracé.

## Étape 3 — Générer l'image après approbation

Après la revue factuelle, enregistrer explicitement la décision humaine. Le fichier est lié par empreintes SHA-256 à la source, au plan visuel et aux deux fichiers de prompt :

```bash
python scripts/pipeline/record_factual_review.py \
  --artifact-dir outputs/pipeline/TI-OPP-001/<RUN_ID> \
  --decision approved \
  --reviewer "Nom ou rôle du relecteur" \
  --notes "Source officielle comparée au brief ; aucune affirmation visuelle non étayée." \
  --evidence "https://source-officielle.example/appel"
```

Pour refuser le plan, utiliser `--decision rejected` avec les raisons dans `--notes`. Une décision existante ne peut pas être écrasée : il faut relancer la planification pour obtenir un nouveau dossier, ce qui préserve la traçabilité.

Générer ensuite uniquement depuis l'artefact approuvé :

```bash
python scripts/generation/generate_zimage_turbo.py \
  --approved-artifact-dir outputs/pipeline/TI-OPP-001/<RUN_ID>
```

Dans ce mode, le CLI recharge le prompt lié à l'approbation, vérifie les empreintes et bloque si la source, le plan ou le prompt ont changé. Après génération, le manifeste passe à `image_generated` et enregistre les empreintes de l'image et de ses métadonnées. Cette étape requiert un GPU CUDA adapté.

Le mode de recherche `--opportunity-id` / `--all` reste disponible pour les benchmarks de prompts historiques ; il affiche un avertissement et ne constitue pas le chemin de publication EventLink. Le logo EventLink n'est jamais dessiné par Z-Image ; tout compositing reste déterministe et séparé.

### Parcours recommandé : génération + logo en une commande

Préflight sans chargement GPU :

    python scripts/pipeline/run_approved_visual_pipeline.py \
      --artifact-dir outputs/pipeline/TI-OPP-001/<RUN_ID> \
      --logo /chemin/vers/le/logo-officiel.png \
      --preflight-only

Génération Z-Image-Turbo puis compositing déterministe :

    python scripts/pipeline/run_approved_visual_pipeline.py \
      --artifact-dir outputs/pipeline/TI-OPP-001/<RUN_ID> \
      --logo /chemin/vers/le/logo-officiel.png \
      --position bottom-right

Le lanceur appelle le CLI de génération en mode artefact approuvé, ajoute le logo officiel et vérifie les empreintes du PNG final, de ses métadonnées et de l'actif. Il conserve chaque tentative dans visual_pipeline_runs.json et s'arrête avec pending_human_image_review. La revue humaine reste l'étape suivante obligatoire. Détails : [APPROVED_VISUAL_RUN_V0.1.md](APPROVED_VISUAL_RUN_V0.1.md).


## Étape 4 — Ajouter le logo officiel EventLink

Après la génération, composer l'actif officiel dans un coin inférieur, sans modifier le PNG brut :

```bash
python scripts/pipeline/composite_eventlink_logo.py \
  --artifact-dir outputs/pipeline/TI-OPP-001/<RUN_ID> \
  --logo /chemin/vers/le/logo-officiel.png \
  --position bottom-right
```

La commande refuse tout artefact non approuvé ou image modifiée. Elle crée un PNG final séparé et enregistre les empreintes SHA-256 de l'image brute, du logo et du rendu final. L'actif officiel n'est pas actuellement versionné dans Text2Image : le chemin doit pointer vers le véritable fichier de marque, pas vers une approximation. Les options de placement et de taille sont décrites dans [LOGO_COMPOSITION_V0.1.md](LOGO_COMPOSITION_V0.1.md).

## Étape 5 — Revue humaine de l'image rendue

Après la génération et, si l'actif est disponible, le compositing du logo, l'image finale doit être examinée séparément sur deux dimensions : sa fidélité factuelle à la fiche et sa qualité visuelle. Cette étape est un outil de validation expérimentale ; elle ne signifie pas qu'un modèle a automatiquement jugé l'image. Lorsqu'un compositing est enregistré, le registre cible le PNG final marqué ; sinon, il cible le PNG brut.

```bash
python scripts/pipeline/record_image_review.py \
  --artifact-dir outputs/pipeline/TI-OPP-001/<RUN_ID> \
  --reviewer "Nom ou rôle du relecteur" \
  --factual-fidelity pass \
  --factual-notes "Aucun fait non étayé n'est visible." \
  --visual-quality partial \
  --visual-notes "Composition utilisable, mais artefacts à corriger."
```

Les deux notes acceptent `pass`, `partial` ou `fail`. La décision est calculée : deux PASS donnent `approved`, au moins un PARTIAL sans FAIL donne `needs_revision`, et tout FAIL donne `rejected`. Les commentaires factuels et visuels sont obligatoires et séparés.

La revue est sauvegardée dans `image_review.json` et liée par SHA-256 à l'image, aux métadonnées, à la source, au plan, aux prompts et à l'approbation factuelle. Toute modification ultérieure invalide la revue. Détails : [IMAGE_REVIEW_V0.1.md](IMAGE_REVIEW_V0.1.md).

## Limites connues

- la validation sémantique est heuristique et ne détecte qu'un sous-ensemble des contradictions possibles ;
- aucune vérification factuelle automatique n'est présentée comme acquise ;
- le lanceur unifié appelle encore le CLI de génération comme sous-processus ; il ne remplace pas l'orchestration source/planner en amont ;
- l'évaluation de la qualité visuelle reste une revue humaine et n'est pas automatisée ;
- le pipeline doit être exécuté sur un runtime GPU : la génération de tests utilise un faux planner et ne télécharge aucun modèle.
