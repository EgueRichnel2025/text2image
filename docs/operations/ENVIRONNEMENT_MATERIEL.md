# Text2Image — Environnement matériel

**Machine inspectée :** richnel-HP-Laptop-15-dw4xxx  
**Date de vérification :** 27 décembre 2026

## Configuration relevée

| Ressource | Valeur |
|---|---|
| GPU NVIDIA | GeForce MX550 |
| VRAM dédiée | 2 Go |
| GPU intégré | Intel UHD Graphics |
| RAM installée | 14 Go |
| Stockage libre sur / | environ 191 Go |

## Conséquence pour le projet

Cette machine est adaptée au développement logiciel, à la préparation des données, à la gestion des expériences et à l'orchestration des notebooks. Elle n'est pas adaptée à l'entraînement ni à l'inférence locale de la plupart des grands modèles de génération d'images étudiés.

À titre de comparaison, Black Forest Labs documente 12 Go de VRAM et 32 Go de RAM pour l'entraînement de FLUX.2 Klein 4B. Notre machine est en dessous de ces recommandations.

## Stratégie matérielle proposée

- Développer et versionner le code sur le PC local.
- Exécuter les premières expériences dans un environnement GPU distant gratuit lorsque disponible (par exemple Kaggle ou Colab, selon les quotas et les ressources effectivement proposées).
- Garder les scripts compatibles avec une exécution locale ou distante.
- Éviter de télécharger les poids volumineux sur le PC avant d'avoir confirmé le modèle et l'environnement d'exécution.

## Précaution

L'offre de GPU gratuit, les quotas, les durées de session et les ressources disponibles changent. Ils devront être vérifiés au moment de chaque expérience. Aucun service payant ne sera présumé nécessaire sans décision explicite.
