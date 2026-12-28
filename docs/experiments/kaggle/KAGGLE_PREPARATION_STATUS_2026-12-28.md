# État de préparation Kaggle — Text2Image v0.2.1
Date : 28 décembre 2026

## Compte et quota
- Compte Kaggle CLI authentifié : richnelegue (OAuth).
- CLI utilisée : Kaggle CLI 2.2.6.
- Quota observé : GPU 0.00 h utilisées / 30.00 h disponibles ; TPU 0.00 h / 20.00 h.
- Rafraîchissement de quota affiché : 2 janvier 2027 à 00:00 UTC.

## Dataset privé
- Slug : richnelegue/text2image-visual-planner-pilot-v021.
- Kaggle a confirmé le dataset en état ready et privé.
- L'archive candidate originale a le SHA256 e85b88423be279d057e8ebb56346566900966cced500423b71cd59128b9b1bf9.
- Kaggle a décompressé l'archive lors de l'ingestion ; le notebook lit directement les deux JSON dans /kaggle/input/.
- SHA256 de opportunities_pilot_v0.1.json : 66838228fb8f4677329fd8c57844a7b4d592e0fd47ac48e253e7fcdf89d85b58.
- SHA256 de visual_planning_pairs_pilot_v0.2.1_candidate.json : 748b2ac8d12e764df5f1a564556a5372dc53b6b8902ff0e01cf5184c1f3e57ad.

## Notebook Kaggle
- URL : https://www.kaggle.com/code/richnelegue/text2image-visual-planner-training-v0-2-1
- Visibilité : privé.
- Paramètres récupérés depuis Kaggle : GPU activé, Internet activé, TPU désactivé, machine shape NvidiaTeslaT4 (T4 × 2).
- Version 3 soumise avec exécution GPU le 28 décembre 2026.
- Dernier statut observé : KernelWorkerStatus.QUEUED.
- Aucun log d'entraînement ni artefact de run disponibles au moment de cette vérification.
- Quota GPU encore à 0.00 h utilisées lors de la dernière mesure : aucun entraînement GPU n'a donc été effectué.

## Corrections apportées avant exécution
- Correction de la variable de découpage validation : n_test_groups → n_internal_dev_groups.
- Adaptation de l'entrée Kaggle : lecture directe des fichiers JSON montés et vérification de leurs SHA256.
- Conservation du modèle Qwen/Qwen3-1.7B, du prompt système original v0.2, de QLoRA NF4 4-bit et des paramètres d'entraînement.
- Holdout indépendant non attaché et non référencé dans le code d'entraînement.
- Notebook Colab original v0.2 inchangé ; seul le notebook de travail v0.2.1 a reçu le correctif de variable.
- Le petit notebook GPU temporaire créé pour tester l'accélérateur a été supprimé après avoir occupé une des deux sessions GPU autorisées.

## Fichiers locaux
- Kaggle notebook : kaggle/v0_2_1_training/Text2Image_Visual_Planner_Training_Kaggle_V0_2_1.ipynb
- Copie pour upload : /home/richnel/Text2Image_UPLOADS/Text2Image_Visual_Planner_Training_Kaggle_V0_2_1.ipynb
- Dataset upload source : kaggle/v0_2_1_dataset/text2image_visual_planner_pilot_v0.2.1_candidate.zip
- Copie Colab corrigée : colab/Text2Image_Visual_Planner_Training_Colab_V0_2_1.ipynb

Important : QUEUED n'est pas une preuve d'attribution GPU. Ne pas annoncer l'entraînement comme commencé ou terminé avant un statut RUNNING suivi de logs GPU et d'un rapport de sortie.

## Vérification après Quick Save — Version 4 (mise à jour 28 décembre 2026, 19:40 WAT)
- L'utilisateur a choisi Quick Save et « Save output for this version when creating a Quick Save », puis a cliqué sur Save.
- Authentification CLI rétablie explicitement pour les appels API avec le jeton d'accès OAuth généré localement (aucune valeur de jeton enregistrée).
- Kaggle renvoie KernelWorkerStatus.COMPLETE pour richnelegue/text2image-visual-planner-training-v0-2-1/4.
- Dernière exécution déclarée : lundi 28 décembre 2026, 18:46:31 UTC.
- Quota actuel : GPU 2.94 h utilisées / 27.06 h restantes ; TPU 0 h / 20 h.
- Vérification de la liste des fichiers de la version 4 : seul __notebook_source__.ipynb est publié dans la liste.
- La commande de récupération a téléchargé le notebook source (export de 35.9 KB) et un log de conversion HTML de 801 octets, mais pas les fichiers d'adaptateur/rapport.
- Le fichier de sorties console partagé par l'utilisateur montre toutefois que le run a atteint la dernière cellule et que le contrôle d'existence des cinq artefacts requis a affiché VALIDATION TECHNIQUE : OK. Cela prouve leur présence dans /kaggle/working à la fin du run, mais la récupération persistante des fichiers via l'API n'est pas encore confirmée.
- Ne pas relancer Save & Run All ni l'entraînement. Prochaine vérification utilisateur : ouvrir la Version 4 dans l'interface Kaggle et inspecter l'onglet Output / les fichiers sauvegardés. Si l'adaptateur et les rapports sont présents, les télécharger ; sinon, déterminer une méthode de récupération sans relancer les 8 époques.

## Récupération complète des sorties — version 3 (28 décembre 2026, 20:43 WAT)
- Différence déterminante : le run GPU et les artefacts sauvegardés se trouvent dans la version 3, tandis que la version 4 Quick Save ne publie que __notebook_source__.ipynb.
- Version 3 confirmée KernelWorkerStatus.COMPLETE.
- kaggle kernels files sur la version 3 a listé les artefacts, notamment adapter_model.safetensors, adapter_config.json, tokenizer files, run_config.json, training_history.json, training_report.json et le ZIP.
- Téléchargement des sorties de version 3 effectué sur le PC Richnel.
- Copie de référence préservée dans /home/richnel/Text2Image/training_runs/text2image_visual_planner_qwen3_1_7b_v0_2_1/.
- Fichiers présents : adaptateur (adapter_model.safetensors, 34,916,720 octets), config adaptateur, tokenizer.json (11,422,650 octets), tokenizer_config, chat_template, report (29,820 octets), history (1,394 octets), run_config (581 octets), archive ZIP (34,438,410 octets).
- Test ZIP réussi (ZipFile.testzip() == None); le ZIP contient bien adapter_model.safetensors de 34,916,720 octets.
- JSON des rapports/configurations parsés avec succès.
- Structure Safetensors validée sans chargement du modèle : en-tête JSON valide, 392 tenseurs, toutes les plages d'octets valides.
- Rapport confirme Qwen/Qwen3-1.7B, dataset v0.2.1-candidate, 8 époques, meilleure validation 1.345904678106308, conformité format diagnostique 4/4 vs baseline 0/4.
- SHA256 adapter_model.safetensors : ec963852844912c5abaee00598f2a2236b0c3d001daca59802280fa7ec8129ca.
- SHA256 ZIP adaptateur : ce171b9acae642b16c44b8abde80becbbb87013c9cce0fe7ede334b99b7892b5.
- Aucun nouvel entraînement n'est nécessaire pour récupérer ces résultats. Version 4 peut rester comme version de notebook/documentation ; pour voir les artefacts dans Kaggle, consulter Version 3 > Output.
