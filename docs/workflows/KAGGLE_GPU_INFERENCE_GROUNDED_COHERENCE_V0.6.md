# Inférence GPU Kaggle — prompt `grounded_coherence_v0.6`

## Objectif

Comparer le prompt système `grounded_coherence_v0.6` avec le même modèle Qwen3-1.7B et le même adaptateur QLoRA v0.2.1. Cette expérience est exclusivement d'inférence : aucun entraînement, aucune génération d'image et aucun chargement du holdout.

## Lot de développement

Le notebook rejoue trois fiches déjà utilisées dans les expériences précédentes :

- `TI-OPP-001` — bourse BID ;
- `TI-OPP-004` — Youth Innovation Challenge ;
- `TI-OPP-009` — AI Solution Makers Hackathon.

Le run enregistre le commit Git cloné, la version et l'empreinte SHA-256 du prompt actif, les sorties brutes, les rapports sémantiques, les éventuelles réparations, les artefacts par opportunité et une archive ZIP vérifiée. Chaque run crée un dossier de sortie neuf.

## Reproduction

Après fusion de la PR qui contient le notebook et le prompt v0.6 :

```bash
python3 scripts/notebooks/create_kaggle_inference_notebook_v0_8.py
kaggle kernels push -p notebooks/kaggle/inference/v0_8_0 --no-run
```

Le kernel est privé et configuré pour un Tesla T4 avec Internet activé. Lancer ensuite le notebook depuis Kaggle. Il clone `main` au démarrage : il faut donc attendre que le code v0.6 soit présent dans `main` avant de lancer le kernel.

## Fiabilité des réparations sémantiques

Depuis le correctif postérieur au premier run v0.8, la réparation sémantique utilise la même récupération JSON déterministe que la sortie initiale. Une réponse entourée de Markdown ou de texte périphérique peut être extraite uniquement si elle contient un objet complet respectant déjà le contrat JSON. La réponse brute reste conservée et la version normalisée est archivée séparément.

Toute sortie extraite repasse obligatoirement la validation structurelle puis l'intégralité des contrôles sémantiques. Une sortie tronquée, incomplète ou encore contraire aux règles reste bloquée ; aucune accolade, valeur, personne, interface, marque ou information manquante n'est devinée. Les réparations v0.6 rappellent explicitement que `generation_prompt` doit être exclusivement en anglais, que les interfaces doivent rester abstraites et illisibles, et que les logos ne peuvent jamais être demandés comme éléments positifs à dessiner.

## Critères d'analyse

- conformité structurelle JSON ;
- erreurs et avertissements sémantiques ;
- fidélité des personnes, des critères d'éligibilité et de l'état réel des bourses ;
- absence de texte lisible dans les documents, données et interfaces ;
- adéquation de la scène à l'activité centrale et diversité des compositions ;
- maintien des 40 cibles v0.2.2 sous les règles sémantiques actuelles.

Un statut `ready_for_factual_review` n'est pas une certification factuelle. Une revue humaine contre chaque fiche source reste obligatoire. Les résultats de ce lot de développement ne constituent pas une évaluation indépendante.
