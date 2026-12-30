# Signature visuelle EventLink — icône d'application v0.2

## Décision de marque

Le 30 décembre 2026, l'icône carrée orange officielle de l'application EventLink a été approuvée pour servir de signature sur les illustrations d'opportunités. Il s'agit de l'icône d'application, pas d'un logo horizontal ni d'un wordmark.

L'actif source est `EventLink/assets/images/EventLink_app_icon.png`. Sa copie versionnée est `assets/branding/EventLink_app_icon.png`. Le fichier est copié sans modification ; l'empreinte SHA-256 et la provenance sont enregistrées dans `assets/branding/EventLink_app_icon.provenance.json`.

## Règles d'utilisation

- L'illustration est d'abord générée sans logo ni texte de marque.
- L'icône est ajoutée ensuite par compositing déterministe, en bas à droite par défaut.
- L'icône reste carrée, sans déformation et sans recadrage ; sa couleur orange fait partie de l'identité officielle.
- Le format initial est volontairement discret : largeur maximale 8,5 % de l'image, hauteur maximale 10 %, marge 3 % du petit côté.
- Le PNG brut n'est jamais écrasé. Un PNG final distinct et ses métadonnées sont créés.
- La revue humaine de l'image finale reste obligatoire.

## Utilisation

Le lanceur utilise automatiquement l'icône approuvée :

```bash
python scripts/pipeline/run_approved_visual_pipeline.py \
  --artifact-dir outputs/pipeline/TI-OPP-001/<RUN_ID> \
  --preflight-only
```

Pour lancer réellement la génération (GPU requis), retirer `--preflight-only`.

Le lanceur de compositing seul utilise aussi cet actif par défaut :

```bash
python scripts/pipeline/composite_eventlink_logo.py \
  --artifact-dir outputs/pipeline/TI-OPP-001/<RUN_ID>
```

Un autre actif ne peut être utilisé qu'en fournissant explicitement `--logo /chemin/vers/actif.png`.

## Métadonnées et traçabilité

Les métadonnées de l'image finale et le manifeste enregistrent :

- `brand_asset_type=application_icon_signature` ;
- `brand_asset_source=EventLink/assets/images/EventLink_app_icon.png` ;
- `brand_usage=illustration_signature` ;
- l'empreinte SHA-256 de l'actif, de l'image brute et de l'image finale ;
- le coin, la taille, la marge et l'opacité utilisés.

La valeur `application_icon_signature` distingue explicitement cette icône d'un futur logo horizontal. Si un wordmark officiel est ajouté plus tard, il pourra être introduit comme nouvel actif sans requalifier rétroactivement l'icône actuelle.

## Validation et limites

Le pipeline vérifie la présence et la lisibilité du fichier, compare les empreintes et vérifie que le rendu final conserve les métadonnées de marque attendues. Il ne décide pas automatiquement si l'icône reste assez visible sur chaque fond : la validation visuelle humaine est obligatoire.
