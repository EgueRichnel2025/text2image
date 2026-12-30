# Exécution Kaggle Z-Image-Turbo + signature EventLink — v0.1

## Objet

Notebook GPU Kaggle T4 pour produire un premier rendu 16:9 avec `Tongyi-MAI/Z-Image-Turbo`, puis ajouter l'icône carrée orange EventLink par compositing déterministe.

## Mode et limites

Le cas `TI-OPP-005` utilise le prompt de recherche du benchmark `prompts_pilot_v0.3.json`. Le notebook passe explicitement `--research-mode` : il ne prétend pas être lié à une revue factuelle humaine. Le résultat est `research_baseline_not_approved` et `publication_ready=false`. Il ne faut pas publier cette image comme illustration validée d'une opportunité sans rattacher un artefact approuvé, puis effectuer les revues factuelle et visuelle.

## Ressources

- GPU configuré : NVIDIA Tesla T4, minimum 14 GiB vérifié au démarrage.
- Dépôt reproductible : commit `d570e179524af05fb6724986f93c3e164e3e0429` (référence du workflow v0.1). Le notebook réutilise un dépôt Git présent dans `/kaggle/working/text2image`, récupère ce commit s’il diffère et refuse de supprimer un dossier préexistant qui n’est pas un dépôt Git. Cette révision inclut également le lien de téléchargement direct du ZIP (PR #14).
- Modèle : `Tongyi-MAI/Z-Image-Turbo`, révision Hugging Face résolue et épinglée au runtime.
- Dimensions : 1024×576, 9 étapes, guidance 0.0 via le générateur versionné.
- Signature : `application_icon_signature`, source `EventLink/assets/images/EventLink_app_icon.png`, position bas droite, max 8,5 % × 10 %, marge 3 %.
- Le PNG brut est conservé ; le PNG marqué est produit à part.

## Utilisation

Pousser le dossier `notebooks/kaggle/generation/v0_1_0` avec `kaggle kernels push -p ...`, puis activer/réutiliser l'accélérateur GPU défini dans `kernel-metadata.json`. L'archive ZIP dans `/kaggle/working` contient les rendus et leurs métadonnées.

## Récupération du ZIP

À la fin de l'exécution, la dernière cellule vérifie l'intégrité du ZIP, affiche son contenu et produit un lien `Archive ZIP` directement cliquable dans la sortie du notebook. Ce lien permet de télécharger l'archive depuis la session Kaggle sans passer par le panneau latéral `Output`. Le ZIP reste aussi enregistré sous `/kaggle/working/text2image_eventlink_zimage_signature_v0_1.zip`.
