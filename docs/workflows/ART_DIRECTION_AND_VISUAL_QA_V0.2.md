# Direction artistique et revue visuelle EventLink — v0.2

## Les trois rôles

Text2Image sépare maintenant trois responsabilités afin de ne pas confondre génération et qualité :

1. **Direction artistique** : le planificateur v0.9 identifie l'activité centrale, choisit un concept héro, un cadrage, un médium, une hiérarchie et une zone de respiration pour le titre. Il conserve la couleur officielle de catégorie sans imposer un style universel.
2. **Conception graphique** : le générateur d'image produit uniquement le fond illustré. Le renderer compose ensuite les informations vérifiées et la signature EventLink séparément.
3. **Contrôle qualité** : un humain inspecte l'image réellement produite. Le PNG valide, ses dimensions et son empreinte ne prouvent pas sa qualité artistique.

## Checklist obligatoire

Une revue ne peut être approuvée que si les dix critères suivants sont explicitement confirmés :

- sujet héro spécifique à l'opportunité ;
- scène unique et cohérente ;
- hiérarchie visuelle claire ;
- zone calme intégrée pour la typographie ;
- couleur EventLink de catégorie reconnaissable ;
- absence de texte, pseudo-texte, lettres, chiffres, logo généré et filigrane ;
- absence de panneaux, interfaces, collages et objets porteurs de texte ;
- lisibilité et non-troncature du titre et des textes courts sur l'affiche composée (ou absence de texte ajouté sur le fond brut) ;
- signature de l'icône EventLink discrète et correctement placée, lorsqu'elle est composée ;
- finition professionnelle sans défaut majeur, répétition ou surcharge.

Un contrôle manquant ou non booléen bloque l'enregistrement. Un seul critère à `false` interdit l'approbation et produit `needs_revision`. Une note `fail` factuelle ou visuelle produit `rejected`. Seuls deux ratings `pass` accompagnés de dix contrôles `true` donnent `approved`.

Ce contrôle est une **revue humaine obligatoire**. Le dépôt n'intègre pas encore de juge de vision automatique fiable pour détecter les pseudo-textes, la surcharge ou la pertinence esthétique. La grille ne doit pas être présentée comme une détection par IA.

## Revue d'une image du pipeline

Créer une copie du modèle :

```bash
cp docs/templates/eventlink_visual_quality_checklist.json /tmp/eventlink-visual-checks.json
```

Ouvrir le JSON et remplacer chaque valeur par `true` uniquement après avoir réellement examiné l'image. Laisser `false` pour tout critère non satisfait.

Puis enregistrer la revue :

```bash
python scripts/pipeline/record_image_review.py \
  --artifact-dir outputs/pipeline/TI-OPP-001/<RUN_ID> \
  --reviewer "Nom ou rôle du relecteur" \
  --factual-fidelity pass \
  --factual-notes "Aucun fait non étayé n'est visible." \
  --visual-quality pass \
  --visual-notes "Le sujet, la composition et la finition ont été inspectés." \
  --visual-checks-json /tmp/eventlink-visual-checks.json
```

La décision est liée par empreintes à la source, au plan, au prompt, aux métadonnées, à l'image et à l'approbation factuelle. Une modification ultérieure invalide la revue.

## Notebook Colab des affiches d'opportunités

Le notebook `notebooks/colab/generation/Text2Image_EventLink_Opportunity_Poster_Colab_V0_3.ipynb` applique neuf critères avant d'appeler le renderer final. Tout refus ou réponse différente de `YES` bloque la composition. Il enregistre le relecteur, l'heure, les réponses et l'empreinte SHA-256 dans un fichier de revue dédié, même lorsque l'image est refusée. Un résultat refusé est empaqueté avec son prompt et ses métadonnées puis copié dans Google Drive ; chaque nouvelle tentative dispose d'une graine distincte, dérivée de l'identifiant de run. La copie de réussite est également reprise dans `run_metadata.json`.

Important : l'accord porte uniquement sur le **fond généré** et autorise sa composition. Le poster final demeure `preview_not_approved`, `publication_allowed=false`, et nécessite encore sa propre revue visuelle et factuelle avant toute publication.

## Limite technique assumée

Les prompts réduisent le risque de texte et de composition générique ; ils ne peuvent pas garantir le comportement de Z-Image-Turbo. La génération peut encore produire un défaut. La garantie disponible est procédurale : un fond non conforme ne passe pas le verrou humain du notebook, et une image non conforme ne peut pas recevoir `approved` dans le registre de revue du pipeline.
