# Exécution GPU Kaggle — Text2Image v0.2.0

## Résultat de la version 2

Le notebook privé `richnelegue/text2image-visual-planner-gpu-inference-v0-1`, version 2, a terminé avec l'état `COMPLETE` le 28 décembre 2026. Il a exécuté le commit `29f91e25ba351ded8bdc6ceb7bc9c1e986f7754d` sur une Tesla T4.

Le modèle `Qwen/Qwen3-1.7B` et l'adaptateur QLoRA v0.2.1 ont été chargés. Aucun entraînement n'a été effectué et le holdout indépendant n'a pas été chargé.

| Fiche | Résultat | Durée | Erreurs sémantiques | Avertissements |
|---|---|---:|---:|---:|
| TI-OPP-001 | `blocked_semantic_validation` | 77.30 s | 2 | 1 |
| TI-OPP-004 | `blocked_semantic_validation` | 71.75 s | 1 | 2 |
| TI-OPP-009 | `ready_for_factual_review` | 77.49 s | 0 | 1 |

Les motifs détaillés et les recommandations figurent dans `outputs/kaggle/inference-v0_2/REVIEW_GPU_SEMANTIC_V0.2.0.md`. Les sorties brutes, plans candidats, rapports sémantiques et manifestes sont conservés dans `outputs/kaggle/inference-v0_2/version-2/text2image_gpu_smoke_v0_1/`.

## Interprétation

- TI-OPP-001 est bloquée pour attribution d'un genre absent de la source et exigence d'un logo BID incompatible avec la politique d'images sans logos ; le prompt contient aussi une répétition.
- TI-OPP-004 est bloquée pour désaccord entre le nombre de personnes du brief et du prompt ; deux avertissements relèvent de la description de la lumière.
- TI-OPP-009 passe avec un avertissement non bloquant sur le classement de la lumière dans la palette. Le statut exige encore une revue factuelle humaine.

Aucune génération Z-Image n'a été exécutée. Aucune des trois sorties n'est automatiquement validée factuellement.

## Correction du manifeste après ce run

L'exécution v2 a révélé que `structural_validation` restait à `running` dans les manifestes des fiches ensuite bloquées par la validation sémantique. Le code met désormais `structural_validation` à `passed` dès que le contrat structurel est valide, avant d'exécuter le contrôle sémantique. Un test de régression vérifie ce comportement.
