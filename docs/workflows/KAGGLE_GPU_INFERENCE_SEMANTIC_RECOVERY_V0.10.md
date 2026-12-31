# Inférence GPU Kaggle — récupération sémantique v0.10

## Objectif

Valider sur Tesla T4 le pipeline de planification après les échecs réels du run v0.9. Le prompt actif devient `grounded_coherence_v0.7`. Qwen3-1.7B et l'adaptateur QLoRA v0.2.1 restent inchangés. Aucun entraînement, aucune génération d'image et aucun accès au holdout.

## Changements mis à l'épreuve

- Contrat du prompt v0.7 : types JSON champ par champ, `color_palette` exclusivement chaîne, `generation_prompt` exclusivement anglais, aucune demande de texte lisible et aucun logo dans les éléments positifs.
- Réparation sémantique bornée à deux passes ciblées. Chaque nouvelle réponse remplace le candidat courant et reçoit les erreurs sémantiques et structurelles exactes de la passe précédente.
- Récupération JSON prudente : extraction d'un objet complet à clés racines exactes ; fermeture des seuls délimiteurs finaux manquants si le préfixe parse ensuite sans autre modification ; refus des chaînes non terminées, valeurs manquantes, virgules inventées et fragments ambigus.
- Normalisation sans perte d'une liste non vide de chaînes dans `visual_brief.color_palette` vers la chaîne requise, en joignant les éléments par virgule. Aucun autre type incorrect n'est automatiquement converti.
- Conservation des sorties brutes, réponses de réparation, versions normalisées, erreurs par tentative et résumé. Aucun candidat ne passe sans validation structurelle puis sémantique.

## Fiches évaluées

- `TI-OPP-001` — bourse ;
- `TI-OPP-004` — concours d'innovation ;
- `TI-OPP-009` — hackathon.

Ces trois fiches sont des cas de développement déjà évalués, pas un holdout indépendant. Un statut `ready_for_factual_review` reste soumis à une revue humaine contre la source avant toute génération d'image.

## Dépendances

- `transformers==5.27.1` ;
- `huggingface-hub>=2.4.0,<3.0` ;
- `pillow>=10.0.1,<13.0` ;
- `peft==0.22.0`, `accelerate==1.16.0`, `bitsandbytes==0.51.0`.

Les contraintes Hub et Pillow respectent les métadonnées des paquets et l'environnement Kaggle. PyTorch/CUDA fourni par Kaggle n'est pas réinstallé.

## Reproduction

Après fusion du code :

```bash
python3 scripts/notebooks/create_kaggle_inference_notebook_v0_10.py
kaggle kernels push -p notebooks/kaggle/inference/v0_10_0 --no-run
```

Le kernel reste privé, GPU Tesla T4, Internet activé. Le lancement clone `main` ; attendre la fusion du code avant d'exécuter le notebook.

## Archive

`/kaggle/working/text2image_semantic_recovery_v0_10_artifacts.zip` contient les 3 fiches, leurs tentatives de réparation, les normalisations et les validations. Son intégrité est contrôlée avant la fin.
