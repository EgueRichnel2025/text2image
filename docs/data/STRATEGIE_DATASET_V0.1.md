# Text2Image — Stratégie de données et d'évaluation (v0.1)

**Date : 27 décembre 2026**  
**Statut : stratégie de travail ; volumes définitifs non fixés.**

## 1. Ne pas confondre les corpus

Les 15 à 20 opportunités proposées au départ ne constituent pas un dataset de fine-tuning. Il s'agit d'un corpus pilote pour vérifier le pipeline et comparer une première fois les générateurs.

Text2Image doit séparer quatre ensembles :

### A. Corpus pilote / benchmark
Des fiches EventLink (titre, description, catégorie et champs disponibles) utilisées pour tester les modèles pré-entraînés dans des conditions comparables.

- Première taille proposée : 15 à 20 fiches diversifiées.
- Objectif : valider le pipeline, identifier les erreurs et préparer le benchmark élargi.
- Ce corpus n'est pas un corpus LoRA et ne doit pas servir à entraîner les modèles.

### B. Corpus d'évaluation final
Un ensemble distinct, plus large et représentatif des catégories EventLink, réservé à la comparaison finale.
Les fiches de test ne doivent pas être utilisées pour le développement des prompts ou l'adaptation des modèles après le gel du benchmark.

### C. Corpus de compréhension et de prompts
Des exemples reliant le texte source à :
- l'extraction des faits ;
- le brief visuel structuré ;
- le prompt final ;
- les contraintes et éléments à éviter.

Ce corpus sert à concevoir et évaluer le composant qui transforme le texte en représentation visuelle. Il est distinct des paires image-caption pour entraîner un générateur d'images.

### D. Corpus image-caption pour une éventuelle adaptation LoRA
Uniquement si la baseline révèle un besoin réel. Chaque exemple doit comporter une image et une description fidèle de son contenu, accompagnées de métadonnées de provenance et de droits.

Le volume ne doit pas être décidé arbitrairement. Quelques dizaines d'images peuvent parfois spécialiser un concept étroit ; ce chiffre ne permet pas de couvrir toutes les scènes d'EventLink. Si une adaptation est justifiée, nous étudierons un corpus de plusieurs centaines d'images de qualité comme point de départ, puis mesurerons le surapprentissage et la généralisation.

## 2. Ordre de travail

1. Construire le corpus pilote EventLink.
2. Comparer FLUX.2 Klein 4B et Z-Image-Turbo sans fine-tuning.
3. Évaluer les résultats et identifier les échecs récurrents.
4. Améliorer d'abord l'analyse, le brief, le prompt et les paramètres.
5. N'envisager LoRA que si un défaut systématique persiste.
6. Si LoRA devient nécessaire, construire un corpus image-caption lié à ce défaut précis.
7. Garder un jeu de validation et un jeu de test séparés de l'entraînement.

Le fine-tuning n'est pas une fin en soi ni une étape obligatoire.

## 3. Répartition des données

- **Train** : exemples utilisés pour l'adaptation.
- **Validation** : réglage et suivi des expérimentations.
- **Test** : évaluation finale, jamais utilisé pour apprendre ou choisir les paramètres au fil des essais.

Les doublons et quasi-doublons doivent être repérés. Des images provenant d'une même séance photo, d'un même événement ou d'une même source doivent rester dans la même partition pour limiter les fuites entre train et test.

## 4. Recherche d'images sur Internet

La recherche de références peut s'étendre au Web : sites d'organisateurs, universités, associations, photographes, banques d'images, bibliothèques ouvertes, pages personnelles de créateurs et autres sources autorisées.

**Une image accessible publiquement n'est pas automatiquement libre de réutilisation ou d'entraînement.**

Pour chaque image envisagée pour le dataset :
1. retrouver la page d'origine et le créateur ou titulaire des droits ;
2. identifier la licence réellement attachée au fichier ;
3. vérifier que l'usage envisagé autorise l'entraînement IA et l'exploitation commerciale ;
4. vérifier l'attribution, les restrictions de modification, de redistribution et les conditions supplémentaires ;
5. conserver une preuve de la licence ou de l'autorisation ;
6. exclure toute image dont la source, les droits ou les conditions restent ambigus.

Les licences Creative Commons doivent être examinées individuellement. Les licences NonCommercial ne conviennent pas à l'objectif d'EventLink. Les clauses NoDerivatives, ShareAlike et les conditions de collecte doivent être vérifiées au cas par cas. La question de l'application des licences au training IA varie selon le droit applicable : nous ne considérerons pas une simple mention « libre » comme une validation suffisante.

## 5. Règle spécifique Pinterest

Pinterest peut servir à repérer des thèmes, des compositions et des sources originales. Il ne doit pas devenir une source à scraper ou une banque d'images présumée libre.

Les conditions développeur Pinterest interdisent l'utilisation de Pinterest Data pour entraîner, fine-tuner ou améliorer des modèles IA/ML sans autorisation écrite préalable expresse, et interdisent l'accès automatisé non autorisé. Les conditions générales interdisent également le scraping et la collecte automatisée non autorisés.

En conséquence :
- ne pas scraper ni aspirer automatiquement Pinterest ;
- ne pas télécharger en masse les Pins pour créer le corpus ;
- remonter jusqu'à la page originale de l'auteur ou de l'organisateur ;
- utiliser l'image originale uniquement si sa licence ou une autorisation explicite couvre l'entraînement IA et l'usage commercial ;
- conserver la preuve d'autorisation et respecter également les conditions applicables à Pinterest.

Pinterest reste un outil de découverte visuelle, pas une autorisation de réutilisation des œuvres qu'il référence.

## 6. Sources d'images à privilégier

Par ordre de préférence :
1. images commandées ou produites par l'équipe avec autorisation écrite couvrant entraînement IA, adaptation et usage commercial ;
2. images fournies par des organisateurs, photographes ou participants avec autorisation écrite adaptée ;
3. images issues de collections ouvertes dont la licence et les conditions autorisent clairement l'usage prévu ;
4. images provenant de créateurs ou sites qui accordent explicitement ces droits ;
5. images générées synthétiquement à partir de modèles et licences compatibles, après contrôle qualité.

Ne pas intégrer les images uniquement parce qu'elles apparaissent dans un moteur de recherche ou sur un tableau Pinterest.

## 7. Manifeste de provenance et de licences

Chaque image doit être décrite dans un manifeste. Exemple de structure :

```json
{
  "image_id": "evtimg_000001",
  "filename": "evtimg_000001.jpg",
  "source_page": "https://source-originale.example/page",
  "creator": "Nom du créateur",
  "license_name": "Nom exact de la licence",
  "license_url": "https://source-originale.example/license",
  "commercial_use_allowed": true,
  "ai_training_allowed": true,
  "attribution_required": true,
  "attribution_text": "Texte d'attribution exigé",
  "permission_evidence": "permissions/evtimg_000001.txt",
  "category": "hackathon",
  "caption": "Description fidèle de la scène",
  "split": "train",
  "review_status": "approved"
}
```

Les champs `true` doivent être renseignés uniquement après vérification. Sinon, utiliser `needs_review` ou `rejected`, jamais supposer que les droits sont accordés.

## 8. Contrôle qualité

Exclure ou envoyer en revue :
- images floues, très compressées ou de très faible résolution ;
- doublons et quasi-doublons ;
- filigranes et logos tiers sans autorisation ;
- affiches avec faux textes, fausses dates ou informations inventées ;
- images hors sujet ou composées de scènes contradictoires ;
- images avec personnes identifiables si consentement, vie privée ou droit à l'image ne sont pas réglés ;
- contenu dont la source ou la licence n'est pas traçable.

Diversifier les catégories, les environnements, les actions, les types d'activités, les cadrages et les conditions lumineuses.

## 9. Évaluation des images — méthode validée

La méthode combine trois niveaux :

### 9.1 Correspondance texte-image
CLIP ou une métrique similaire estime la proximité sémantique entre la fiche/brief et l'image. Ce score est indicatif : il ne prouve pas à lui seul que tous les faits sont exacts.

### 9.2 Évaluation multimodale
Un modèle vision-langage examine la scène, les objets, les relations et les éventuelles contradictions entre la fiche, le brief et l'image.

### 9.3 Évaluation humaine
Une grille de notation commune vérifie :
- correspondance avec le sujet ;
- présence des éléments importants ;
- cohérence de la scène ;
- absence de contradiction ;
- absence de détails factuels inventés ;
- qualité et lisibilité visuelles ;
- adéquation au format paysage 16:9.

Conserver les remarques qualitatives et les exemples d'échec, pas seulement une note agrégée. Utiliser les mêmes fiches, prompts et conditions pour comparer les modèles.

## 10. Sources de référence

- Pinterest Developer Terms : https://developers.pinterest.com/terms/
- Pinterest Terms of Service : https://policy.pinterest.com/en/terms-of-service
- Pinterest Copyright Help : https://help.pinterest.com/en/article/copyright
- Creative Commons — guidance sur les licences et l'IA : https://creativecommons.org/cc-license-guidance/
- Creative Commons — utiliser des œuvres CC pour l'entraînement IA : https://creativecommons.org/using-cc-licensed-works-for-ai-training-2/

## 11. État

**Validé :**
- Évaluation combinant CLIP ou métrique similaire, évaluateur multimodal et grille humaine.
- Recherche d'images sur le Web, avec vérification des droits.
- Pinterest peut être exploré comme source d'inspiration et de découverte, dans le respect de ses conditions.

**À déterminer :**
- Nombre final de fiches dans le benchmark.
- Besoin réel et taille du corpus LoRA, si l'adaptation est justifiée.
- Sources exactes et licences retenues.
- Répartition train/validation/test.
- Grille de notation détaillée et seuils de qualité.
