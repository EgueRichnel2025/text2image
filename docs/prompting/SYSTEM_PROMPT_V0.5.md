# Prompt système du visual planner — v0.5

## Objectif

`grounded_coherence_v0.5` conserve Qwen3-1.7B et l'adaptateur QLoRA v0.2.1. Il ne constitue pas un nouvel entraînement : seuls les messages système et les garde-fous de validation changent.

Cette version vise les défauts observés dans les résultats Kaggle v0.4.1 : transformation de ressortissants en résidents, ajout de relations humaines non annoncées, logos placés parmi les objets à dessiner, alternatives individuel/équipe conservées dans l'action, et termes d'éclairage placés dans la palette de couleurs.

## Règles de génération

- `factual_basis` ne contient que des faits présents dans la fiche source. Les inférences et informations générales sont exclues.
- Les catégories d'éligibilité ne sont pas interchangeables : ressortissant/citoyen n'est pas synonyme de résident.
- Aucun mentor, guide, coach, formateur, facilitateur ou autre rôle relationnel n'est ajouté sans appui explicite dans la source.
- La scène choisit un seul casting. Une limite maximale d'équipe est une règle d'éligibilité, pas le nombre de personnes à représenter.
- `must_include` ne contient que des éléments réellement visibles. Aucun logo, texte ou critère d'éligibilité abstrait n'y figure.
- `color_palette` contient uniquement couleurs et matériaux ; `mood_and_lighting` porte l'ambiance et l'éclairage.
- Le contrat JSON reste celui de v0.2 : trois clés racines exactes et objets/listes/chaînes aux types imposés.

## Contrôle et récupération

Le validateur vérifie notamment les signaux d'absence de termes sources dans `factual_basis`, les confusions nationalité/résidence, les rôles de guidance inventés, les logos positifs, les compositions alternatives et la séparation palette/éclairage.

Après une sortie JSON structurellement valide mais sémantiquement bloquée, le pipeline peut demander une seule correction au même modèle et au même adaptateur. La correction doit repasser le contrat JSON puis l'ensemble des contrôles sémantiques. Une correction encore invalide reste bloquée ; aucune sortie n'est acceptée en sautant une étape.

## Limites

Les contrôles de provenance utilisent des règles lexicales déterministes ; ils ne sont pas un modèle d'implication sémantique. Ils peuvent manquer une paraphrase ou signaler une formulation atypique. `ready_for_factual_review` signifie seulement que les contrôles automatiques configurés sont passés. Une personne doit toujours comparer le plan à la fiche source et aux preuves officielles avant de lancer la génération d'image.
