# Expérience d’édition FLUX.2 Klein 4B — V0.1

Date : 28 décembre 2026

## Question

Peut-on améliorer uniquement le contenu du formulaire et du portail de la photo V0.4 par édition image-vers-image, sans dégrader le photoréalisme de la scène ?

## Référence figée

- Fichier : `outputs/pilot_v0.4/TI-OPP-001_raw_v0.4.png`
- Résolution : 1024 × 576
- SHA-256 : `26768e900f76f17e6bb0da1f4aa225764bc297f5460abfd8d4d868605d3aa59c`
- Copie ajoutée comme simple entrée de test au dataset Kaggle `text2image-eventlink-pilot/references/`.
- La source n’est jamais écrasée ; le résultat FLUX est sauvegardé séparément.

## Méthode

- Modèle : `black-forest-labs/FLUX.2-klein-4B` (Apache 2.0).
- Capacité pertinente : édition d’images avec une image de référence. La fiche annonce environ 13 Go de VRAM ; le notebook utilise l’offload séquentiel sur T4 16 Go et s’arrête si la mémoire disponible est insuffisante.
- Paramètres : 4 étapes distillées, guidance 1.0, seed 20261228.
- Cible : conserver la photographie, modifier uniquement les informations visibles du papier et de l’écran.
- Une seule image, pas de lot, pas d’entraînement.

## Critères d’acceptation

1. Le visage, les mains, la pose, les objets et l’éclairage restent visuellement cohérents avec la référence.
2. Le formulaire et l’écran sont visiblement plus plausibles et le texte est mieux structuré.
3. La photographie conserve son rendu éditorial naturel ; aucun changement général de composition.
4. Si ces critères échouent, la V0.4 brute reste la référence.

## Limite connue

FLUX.2 Klein 4B est un modèle généraliste d’édition et n’est pas la variante FLUX.2 Flex explicitement spécialisée dans la typographie. L’expérience permet donc de mesurer s’il suffit à notre cas ; aucune amélioration du texte n’est présumée.


## Correctif réseau et chargement — V0.2

La première session Kaggle a échoué avant le téléchargement des poids : `huggingface.co` ne se résolvait pas (DNS `Temporary failure in name resolution`) et aucun snapshot n'était en cache. Il ne s'agit ni d'un problème de référence image ni d'un OOM. Le kernel Kaggle publie `enable_internet=true`; le notebook vérifie désormais le DNS et l'API Hugging Face avant tout téléchargement. En cas d'échec, le message demande explicitement d'activer Internet dans Settings puis de redémarrer la session Draft. Le chargement utilise `Flux2KleinPipeline`, `dtype=...` (sans l'avertissement de dépréciation `torch_dtype`) et `enable_model_cpu_offload()` comme dans l'exemple Diffusers de la model card.
