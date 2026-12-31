# EventLink Opportunity Poster — composition v0.1

## Objectif

Créer une affiche promotionnelle 16:9 qui présente une opportunité elle-même, et non une scène générique qui illustre sa catégorie. Le système n'impose aucun objet ou personnage : l'artwork dépendra de l'opportunité et pourra être abstrait, photographique, typographique ou illustratif.

## Architecture de la première tranche

1. La fiche source fournit les seuls faits utilisables.
2. `build_poster_copy()` extrait les champs textuels autorisés.
3. `build_poster_artwork_prompt()` prépare un brief text-free pour le moteur d’image, sans imposer de personnes, d’ordinateur ou d’objet cliché.
4. Le moteur de composition dessine le titre, la description et les cartes d’information avec Pillow et de vraies polices.
5. Un visuel sans texte peut être injecté dans le panneau artistique via `artwork_path` / `--artwork`.
6. Si un sidecar Z-Image accompagne le visuel, ses empreintes, son opportunity ID et son prompt sont vérifiés avant composition. Un sidecar existant mais incohérent bloque le rendu. Un visuel externe sans sidecar est explicitement marqué non vérifié.
7. Un sidecar JSON conserve les valeurs exactes du texte affiché et les empreintes SHA-256 de la fiche source, du prompt artistique, du visuel, de l’icône officielle et du poster.

Le modèle d'image ne doit jamais dessiner de texte informatif, de date, de logo ou de faux détail d'inscription. Les informations sont superposées ensuite par le compositeur déterministe.

## Politique factuelle

- Champs permanents : `title`, `category`, `organizer`, `description` et `opportunity_id`.
- Champs optionnels sélectionnés explicitement : `theme`, `objectives`, `domains`, `topics`, `target_audience`, `eligibility`, `duration`, `format`, `location`, `start_date`, `deadline`, `benefits`, `rewards`, `prize`, `amount`, `application_method`, `application_url`.
- Les valeurs optionnelles absentes ou nulles sont omises. Elles ne sont jamais remplacées par un texte supposé.
- Les listes ne sont admises que si elles contiennent des chaînes ; les objets et nombres sont refusés jusqu'à la définition d'un adaptateur de données explicite.
- Les dates sont transformées uniquement si elles correspondent exactement au format ISO `YYYY-MM-DD` et sont des dates calendaires valides. Sinon, le rendu échoue.
- Si une description annonce plusieurs dates de session distinctes, la carte unique `start_date` est omise afin de ne pas présenter une session comme la seule date de l’événement ; les sessions restent visibles dans la description complète et l’omission est tracée.
- `notes`, `collection_date`, `application_status`, `source`, `source_reference` et les sorties du planner ne deviennent pas automatiquement du texte promotionnel.
- La description est affichée en entier. Un titre ou une information de carte qui ne tient pas dans la zone lisible bloque le rendu. Aucune troncature silencieuse des conditions ou de l'éligibilité n'est autorisée.

## Aperçu et publication

Le CLI `scripts/composition/render_opportunity_poster.py` produit un aperçu seulement. Chaque image et son sidecar portent le statut `preview_not_approved` ; les empreintes lient l'image aux données d'entrée. Le rendu ne vaut pas validation de la fiche source et ne doit pas être publié automatiquement. Les sorties existantes sont protégées ; `--overwrite` est requis pour les remplacer.

La publication EventLink devra rester conditionnée à :

- une approbation factuelle humaine de la fiche et des textes affichés ;
- une vérification visuelle de lisibilité, contraste, qualité de l'artwork et absence de contenu non sourcé ;
- la vérification des empreintes des entrées approuvées et des fichiers finaux.

## Commande

```bash
PYTHONPATH=src python scripts/composition/render_opportunity_poster.py \
  --source-json data/benchmark/opportunities_pilot_v0.1.json \
  --opportunity-id TI-OPP-009 \
  --output outputs/posters/TI-OPP-009.png
```

Pour générer un fond sans texte à partir du prompt dont l’empreinte est liée au sidecar du poster :

```bash
python scripts/generation/generate_poster_artwork_zimage.py \
  --poster-metadata outputs/posters/TI-OPP-009.json \
  --prompt-file outputs/posters/TI-OPP-009.artwork_prompt.txt \
  --output outputs/artwork/TI-OPP-009.png
```

Puis composer l’affiche avec ce fond :

```bash
PYTHONPATH=src python scripts/composition/render_opportunity_poster.py \
  --source-json data/benchmark/opportunities_pilot_v0.1.json \
  --opportunity-id TI-OPP-009 \
  --artwork outputs/artwork/TI-OPP-009.png \
  --output outputs/posters/TI-OPP-009.png \
  --overwrite
```

## Limites de v0.1

- Le prototype peut produire le brief artistique puis lancer Z-Image-Turbo dans un mode preview distinct. La génération GPU n’a pas été exécutée pendant cette tranche ; le CLI s’appuie sur les mêmes fonctions de chargement que la baseline existante. Les tests du CLI utilisent une pipeline GPU simulée.
- Le choix avancé de la direction artistique par catégorie et la génération de variantes restent à intégrer.
- Les faits optionnels ne sont pas encore extraits automatiquement de la description libre. Pour enrichir les affiches sans perte, il faut ajouter un extracteur avec provenance au niveau de chaque fait, puis une approbation factuelle. Le planner seul ne doit pas transformer une supposition en donnée affichable.
- L'intégration au pipeline de production approuvé sera réalisée séparément afin de ne pas court-circuiter les contrôles déjà existants.
