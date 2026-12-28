# Compositing déterministe V1 — TI-OPP-001

Date : 28 décembre 2026

## Objectif

Conserver la photographie de fond générée par Z-Image-Turbo, mais ne plus demander au générateur d'inventer les éléments qui exigent une typographie exacte. Pour l'image pilote de candidature à une bourse, le formulaire papier et l'interface du portable sont dessinés par code, puis projetés en perspective sur les deux surfaces.

## Fichiers

- `scripts/scholarship_compositor.py` : implémentation PIL + OpenCV.
- `kaggle/dataset/text2image-pilot/scholarship_compositor.py` : copie chargée comme entrée du notebook Kaggle.
- `TI-OPP-001.png` : photographie brute conservée sans modification.
- `TI-OPP-001_composited.png` : version finale après remplacement du formulaire et de l'écran.

## Traitement

1. Créer une page de formulaire structurée (informations du candidat, parcours académique, documents requis, déclaration).
2. Créer une interface de portail de candidature (progression, étapes, champs, prochaine action).
3. Projeter chaque rendu sur son quadrilatère de la photographie par transformation perspective.
4. Préserver les mains et le stylo visibles au premier plan à partir des pixels de la photographie brute.
5. Sauvegarder le résultat final séparément, sans écraser l'image générée.

## Périmètre et limites

Les quadrilatères sont calibrés sur la composition précise V0.4 de `TI-OPP-001` en 1024 × 576. Ce calibrage ne doit pas être appliqué automatiquement à une autre image : chaque nouvelle scène doit avoir ses propres surfaces détectées/calibrées et ses propres éléments documentaires cohérents avec l'opportunité. Le texte du document est un gabarit visuel générique, pas un formulaire officiel d'un organisme réel. Aucun logo EventLink ni logo institutionnel n'est incrusté ici.

## Validation

Le module a été exécuté sur le PNG V0.4 téléchargé : la page de candidature et le portail sont remplacés par des rendus contrôlés, tandis que la scène, le personnage, les mains et les livres restent issus de la génération originale. Le lot de 20 reste désactivé tant que le rendu final n'est pas validé.

## Correctif de portabilité des polices — V1.1

Kaggle ne garantit pas la présence de Lato ni des polices DejaVu dans les chemins système. Le chargeur cherche désormais Matplotlib DejaVu, tente les chemins système, puis utilise la police intégrée à Pillow en dernier recours. La génération brute déjà enregistrée doit être réutilisée : `generate_one(selected_entry)` détecte le PNG existant et passe directement au compositing.


## Décision de revue visuelle — 28 décembre 2026

Le premier compositing V1.0/V1.1 n'est pas retenu comme sortie par défaut. Malgré une typographie exacte, la projection et la restauration des mains restent visibles comme un collage et dégradent le réalisme par rapport à la photographie brute V0.4. La référence de production/test redevient donc le PNG brut. Le code est conservé à titre expérimental, sous un commutateur désactivé par défaut (`RUN_COMPOSITOR_EXPERIMENT = False`) et écrit exclusivement dans `experiments/deterministic_compositor_v1/`. Aucun PNG brut n'est écrasé.
