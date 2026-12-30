# Compositing du logo officiel EventLink — v0.1

## Objectif

Après la génération de la scène, ajouter l'actif officiel du logo EventLink dans un coin inférieur sans demander au modèle d'image de le reproduire.

Le composant :

- accepte explicitement un fichier logo fourni par le projet ;
- conserve les proportions et les pixels de l'actif, en appliquant uniquement un redimensionnement proportionnel et une composition alpha ;
- propose les coins bas gauche et bas droite ;
- conserve l'image générée originale et écrit une image finale distincte ;
- lie le PNG final, le PNG original, les métadonnées et l'actif logo au manifeste par SHA-256 ;
- refuse de recomposer un dossier déjà composé au lieu d'écraser sa sortie.

Il ne crée aucun logo, texte de marque, fond, badge ou approximation.

## Actif obligatoire

Le dépôt Text2Image ne contient pas encore de fichier logo officiel. Le composant n'intègre donc aucun actif de substitution. Fournir le véritable logo EventLink depuis le projet de marque, idéalement en PNG avec transparence. Le chemin est passé explicitement à la commande.

L'icône d'application EventLink n'est pas présumée équivalente au logo destiné aux images d'opportunités. Ne l'utiliser que si elle est confirmée comme actif officiel adapté à cet usage.

## Utilisation

Le dossier doit correspondre à une image générée depuis un artefact pipeline dont la revue factuelle est approuvée :

```bash
python scripts/pipeline/composite_eventlink_logo.py \
  --artifact-dir outputs/pipeline/TI-OPP-001/<RUN_ID> \
  --logo /chemin/vers/le/logo-officiel.png \
  --position bottom-right
```

Options :

| Paramètre | Défaut | Rôle |
|---|---:|---|
| `--position` | `bottom-right` | Coin inférieur gauche ou droit |
| `--max-width-ratio` | `0.16` | Largeur maximale du logo, relative à l'image |
| `--max-height-ratio` | `0.14` | Hauteur maximale du logo, relative à l'image |
| `--margin-ratio` | `0.035` | Marge relative au petit côté de l'image |
| `--opacity` | `1.0` | Opacité appliquée au canal alpha |

Ces valeurs sont des valeurs initiales techniques, pas une décision finale de direction artistique. Le logo garde son ratio d'origine ; les zones transparentes externes sont retirées avant le calcul de taille. L'image source doit être au format paysage 16:9.

Exemple avec un logo plus discret :

```bash
python scripts/pipeline/composite_eventlink_logo.py \
  --artifact-dir outputs/pipeline/TI-OPP-001/<RUN_ID> \
  --logo /chemin/vers/le/logo-officiel.png \
  --position bottom-left \
  --max-width-ratio 0.12 \
  --max-height-ratio 0.10 \
  --margin-ratio 0.04
```

## Fichiers produits

Pour une génération `images/TI-OPP-001.png`, la commande crée :

- `images/TI-OPP-001_eventlink.png` : image finale marquée ;
- `images/TI-OPP-001_eventlink.json` : métadonnées du rendu final, empreinte de l'actif logo et paramètres de composition.

L'image brute reste intacte. Le manifeste contient un bloc `image_composition` et une étape `stages.image_composition=completed`. Les empreintes de la source brute, de ses métadonnées et du logo sont conservées. Une seconde exécution sur le même artefact est refusée.

La revue humaine post-génération cible automatiquement cette image finale lorsqu'un bloc `image_composition` valide existe. Sans compositing, elle continue de cibler l'image brute générée.

## Validation et limites

- Le code valide les empreintes avant composition ; il refuse une source ou des métadonnées modifiées.
- Il ne peut pas prouver que le fichier fourni est réellement le logo officiel. Cette responsabilité reste liée à la provenance de l'actif fourni.
- Les valeurs de coin, de taille et de marge sont configurables et doivent être confirmées sur plusieurs fonds clairs et sombres.
- Aucun fond de contraste automatique n'est ajouté dans cette version ; la lisibilité doit être inspectée avec le véritable logo sur les rendus pilotes.
- Ce composant ne lance pas le générateur et n'a besoin d'aucun GPU.
