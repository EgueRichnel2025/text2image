# Migration de l'ancien projet vers le dépôt Git

Le dépôt a été reconstruit à partir de /home/richnel/Text2Image. Le dossier source a été laissé intact.

## Conservé
- Documents techniques, décisions, études et rapports.
- Données sources, datasets historiques et candidate v0.2.1.
- Entrées du holdout et corrigé évaluateur séparés.
- Notebooks Colab/Kaggle utiles et expériences historiques sélectionnées.
- Scripts de préparation, génération et compositing.
- Adaptateur QLoRA v0.2.1, tokenizer, configuration, historique et rapport.
- Images de comparaison et sorties visuelles représentatives.

## Non dupliqué ou exclu
- Copies identiques des mêmes notebooks et datasets dans plusieurs dossiers Kaggle.
- __pycache__, fichiers pyc, checkpoints IPython et sorties temporaires.
- Le fichier Kaggle adapter_model.safetensors.kaggle-partial de 15 MiB : téléchargement incomplet, non utilisable.
- Archives ZIP dupliquant le contenu décompressé de l'adaptateur.
- Logs temporaires de conversion nbconvert.
- Le script historique kaggle/publish_to_kaggle.sh : il désigne un ancien compte Kaggle et un ancien emplacement local ; ne pas le réutiliser.
- Métadonnées Kaggle de déploiements historiques sous d'autres propriétaires : les notebooks sont archivés, mais leur configuration de publication ne doit pas être réutilisée sans adaptation.

Le modèle de base Qwen3-1.7B et les poids Z-Image-Turbo ne sont pas copiés dans le dépôt ; seuls l'adaptateur et les configurations utiles sont présents.
