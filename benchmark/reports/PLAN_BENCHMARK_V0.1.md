# Text2Image — Plan du benchmark initial (v0.1)

**Date : 27 décembre 2026**  
**Statut : corpus pilote, briefs et prompts préparés ; notebook Kaggle en préparation. Aucune génération complète exécutée.**

## 1. Objectif

Comparer FLUX.2 Klein 4B et Z-Image-Turbo sur des fiches EventLink afin de déterminer lequel représente le mieux une opportunité à partir d'un brief et d'un prompt structurés.

Le benchmark mesure la génération pré-entraînée. Il ne porte pas encore sur un modèle LoRA.

## 2. Corpus pilote

Le corpus pilote v0.1 a été constitué avec 20 fiches EventLink datées du 27 décembre 2026. Les références et les statuts de candidature sont conservés dans `data/benchmark/opportunities_pilot_v0.1.json` et son index Markdown. La couverture comprend :
- bourses ;
- formations ;
- hackathons ;
- stages et opportunités professionnelles ;
- conférences et événements.

Le lot pilote couvre plusieurs catégories et niveaux de précision. Les opportunités sont des exemples de développement : un corpus final de test distinct restera nécessaire avant toute validation robuste.

Chaque fiche doit contenir au minimum un titre, une description, une catégorie et une référence de source ou un identifiant EventLink. Les informations manquantes doivent rester absentes.

## 3. Geler la préparation des prompts

Une paire de prompts par fiche a été créée dans `data/benchmark/prompts_pilot_v0.1.json` et contrôlée techniquement. Les briefs communs sont dans `data/benchmark/briefs_pilot_v0.1.json`. La relecture éditoriale finale et le gel des prompts restent à effectuer avant le premier run.

Pour une comparaison équitable :
1. analyser chaque fiche une seule fois ;
2. produire un brief visuel structuré qui ne modifie pas les faits ;
3. rédiger un prompt adapté aux capacités de chaque modèle à partir de ce même brief ;
4. conserver les deux prompts et la justification des différences.

Les prompts peuvent différer dans leur formulation technique, mais ils doivent représenter la même scène et ne pas ajouter d'informations factuelles.

## 4. Conditions de génération

Pour chaque fiche :
- générer avec les deux modèles ;
- utiliser le format paysage 16:9 ;
- utiliser une résolution commune prise en charge par les deux pipelines ;
- conserver les paramètres, versions, graine et temps d'inférence ;
- ne pas ajouter de logo pendant l'évaluation des générateurs ;
- appliquer le même composant de composition du logo seulement après l'évaluation de l'image brute.

Une première passe peut utiliser une graine fixe par fiche pour comparer les modèles. Ensuite, quelques graines additionnelles peuvent mesurer la stabilité. Les variantes restent internes au benchmark : EventLink produira une seule image automatique dans son parcours normal.

## 5. Grille d'évaluation humaine

Noter chaque critère de 1 à 5, avec une définition commune :
1 = très faible / problème majeur ; 3 = acceptable mais imparfait ; 5 = très bon.

| Critère | Question d'évaluation |
|---|---|
| Fidélité au sujet | Comprend-on immédiatement le type d'opportunité ? |
| Éléments importants | Les acteurs, objets et activités essentiels du brief sont-ils présents ? |
| Cohérence de la scène | Les éléments forment-ils une situation crédible et logique ? |
| Non-contradiction | L'image évite-t-elle de contredire les informations de la fiche ? |
| Absence d'invention factuelle | Évite-t-elle les logos, lieux, dates, montants, marques ou identités inventés ? |
| Qualité visuelle | L'image est-elle nette, cohérente, lisible et suffisamment aboutie ? |
| Cadrage 16:9 | La composition fonctionne-t-elle en format paysage ? |

En plus des notes, enregistrer les problèmes précis et un verdict global : acceptable / à régénérer / échec.

## 6. Évaluation automatique

### CLIP ou métrique similaire
Calculer une proximité texte-image comme indicateur de correspondance sémantique. Utiliser exactement le même modèle d'encodage et la même procédure pour les deux générateurs, si techniquement possible.

Le score CLIP ne doit pas être interprété comme une preuve de factualité ou de respect de tous les détails.

### Évaluateur multimodal
Présenter au modèle vision-langage la fiche source, le brief et l'image. Lui demander un rapport structuré :
- sujet représenté ;
- éléments attendus présents/absents ;
- contradictions ;
- détails factuels non justifiés par la fiche ;
- lisibilité et composition.

L'évaluateur ne doit pas recevoir le nom du générateur pendant la comparaison lorsque cela est possible, afin de limiter les biais.

## 7. Rapport de comparaison

Pour chaque modèle, produire :
- notes par critère ;
- score CLIP ou similaire ;
- résultats de l'évaluateur multimodal ;
- temps moyen d'inférence ;
- mémoire maximale utilisée ;
- taux d'images acceptables ;
- taux de régénération nécessaire ;
- exemples représentatifs de réussite et d'échec.

Le choix du modèle ne sera pas fondé sur une métrique unique. La fidélité, la qualité, les contraintes matérielles et la licence doivent être considérées ensemble.

## 8. Contrôle des licences

Avant le benchmark, noter la version exacte du checkpoint, l'URL de sa fiche, la licence, la date de vérification et les obligations à respecter. Le même contrôle sera refait avant une mise en production.

## 9. Résultat attendu

Le benchmark doit permettre de répondre à ces questions :
- Quel modèle suit le mieux le brief visuel EventLink ?
- Quel modèle produit le moins de scènes contradictoires ou d'éléments inventés ?
- Quel modèle offre le meilleur compromis qualité / temps / mémoire ?
- Les défauts observés viennent-ils de la compréhension du texte, du prompt, du générateur ou de ses paramètres ?
- Y a-t-il une raison mesurée de lancer LoRA, ou une amélioration des prompts suffit-elle ?

## 10. Artefacts prévus

- `data/benchmark/opportunities_pilot_v0.1.json` : fiches du corpus pilote.
- `data/benchmark/briefs_pilot_v0.1.json` : briefs visuels structurés.
- `data/benchmark/prompts_pilot_v0.1.json` : 40 prompts appariés, 20 par modèle.
- `benchmark/PROMPTING_METHOD_V0.1.md` : méthode de construction et paramètres de départ.
- `benchmark/runs/` : métadonnées et résultats de chaque exécution.
- `benchmark/human_reviews.csv` : grille de notation humaine.
- `benchmark/report.md` : synthèse de comparaison.

Le corpus final d'évaluation sera conservé séparément du corpus pilote de développement et de tout éventuel corpus d'entraînement.
