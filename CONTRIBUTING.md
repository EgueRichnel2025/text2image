# Contribuer à Text2Image

## Principes
1. Préserver la provenance des fiches et des images.
2. Ne jamais mélanger les entrées du holdout et le corrigé évaluateur.
3. Distinguer les résultats mesurés, les décisions validées et les hypothèses.
4. Conserver les anciens checkpoints et datasets ; créer une nouvelle version plutôt que remplacer un artefact.
5. Préférer des commits petits et explicites à un gros commit indifférencié.

## Vérifications locales

~~~bash
make test
make validate
~~~

## Données
Tout nouveau dataset doit avoir un identifiant de version, un manifeste de provenance, une politique de split et un audit. Toute référence factuelle du holdout doit rester hors des entrées modèle.

## Modèles et poids
Ne pas committer les poids de modèles de base téléchargés. Les adaptateurs de ce projet peuvent être versionnés lorsqu'ils sont nécessaires à la reproduction, avec leur configuration, leur rapport et leur empreinte SHA256. Vérifier les limites de taille GitHub avant d'ajouter de nouveaux binaires.
