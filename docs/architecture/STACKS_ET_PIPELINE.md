# Stacks et pipeline Text2Image

## 1. Séparation des responsabilités

### Data engineering
Source : fiche EventLink vérifiée. Le stockage source, les données de supervision et les benchmarks sont séparés dans data/. Les transformations de dataset sont reproductibles via scripts/data/.

### Visual planner
Base : Qwen/Qwen3-1.7B. Adaptation : QLoRA NF4 4-bit avec PEFT/LoRA. Son rôle n'est pas de dessiner l'image, mais de produire un brief structuré et des contraintes visuelles. L'adaptateur v0.2.1 est versionné dans models/visual_planner/v0.2.1/.

### Prompt engineering
Transforme le brief en un prompt détaillé en anglais pour le générateur. Cette étape doit conserver les faits confirmés, éviter les détails inventés et ne pas transformer une incertitude en fait.

### Image generation
Moteur retenu pour la baseline : Tongyi-MAI/Z-Image-Turbo. Les poids du modèle de base sont téléchargés au runtime ; ils ne sont pas commités dans le dépôt. Le script de génération exige un GPU CUDA et écrit les sorties dans un dossier généré ignoré par Git.

### Compositing
Des scripts Pillow/OpenCV réalisent un compositing déterministe quand une image doit contenir des éléments d'interface ou une mise en page précisément contrôlée. Les variantes existantes sont conservées comme expérimentations distinctes.

### Evaluation
Quatre niveaux doivent rester indépendants :
1. validité JSON et schéma ;
2. conformité des types et contraintes de rendu ;
3. fidélité aux faits de la fiche source ;
4. qualité visuelle et adéquation à la direction artistique.

Un bon résultat structurel ne signifie pas qu'une sortie est factuellement correcte.

## 2. Flux de données

~~~text
Fiche EventLink
     |
     v
Normalisation et construction d'une entrée planner
     |
     v
Qwen3-1.7B + adaptateur QLoRA
     |
     v
Sortie brute + brief structuré (JSON)
     |
     v
Validation structurelle
     |
     v
Revue factuelle humaine obligatoire
     |
     v
Prompt Z-Image-Turbo sauvegardé
     |
     v
CLI Z-Image-Turbo (GPU) — étape séparée
     |
     v
Compositing déterministe (si nécessaire)
     |
     v
Évaluation structurelle, factuelle et visuelle
~~~

## 3. État d'implémentation

| Composant | État |
|---|---|
| Données et scripts de préparation | Présents |
| Entraînement QLoRA v0.2.1 | Exécuté ; adaptateur sauvegardé |
| Contrat JSON du planner | Implémenté dans src/ |
| Validation sémantique déterministe | Implémentée ; erreurs bloquantes et avertissements tracés |
| Inférence du planner comme API de package | Implémentée ; CUDA requis |
| Ingestion et normalisation d'une fiche source | Implémentées dans pipeline/source.py |
| Orchestration source -> planner -> plan structurellement et sémantiquement contrôlé -> prompt | Implémentée et testée avec faux planner |
| Génération Z-Image-Turbo | CLI disponible et appelé par le lanceur post-approbation ; exécution GPU requise |
| Compositing déterministe du logo EventLink | Moteur Pillow et CLI ; actif officiel fourni explicitement ; PNG brut préservé et empreintes liées |
| Lanceur post-approbation | Préflight, génération, compositing, vérification d'empreintes et historique des tentatives ; arrêt avant revue humaine |
| Évaluation factuelle indépendante | Registres humains avant et après génération ; vérification effective à réaliser sur les rendus |
| Contrôle qualité visuel | Registre humain séparant fidélité factuelle et qualité visuelle ; aucune évaluation automatique des pixels |
| Orchestration complète | Source/planner et revue factuelle initiale restent séparés du lanceur de rendu post-approbation ; revue image obligatoire |

## 4. Règles non négociables
- L'adaptateur QLoRA ne génère pas les pixels.
- Z-Image-Turbo ne décide pas des faits de l'opportunité.
- Les entrées du modèle et les références évaluateur ne sont jamais mélangées.
- Le statut ready_for_factual_review atteste la conformité structurelle et l'absence d'erreur sémantique bloquante ; il ne signifie pas que les faits ou l'image ont été approuvés.
- La validation sémantique reste heuristique, limitée à des contradictions détectables par règles et ne remplace pas la revue factuelle humaine.
- Le style cible du pilote est « illustration éditoriale 3D semi-réaliste », sauf décision documentée contraire.
- Les images sont au format 16:9.
