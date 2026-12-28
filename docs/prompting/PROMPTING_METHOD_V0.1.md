# Text2Image — Méthode de préparation des prompts (v0.1)

**Date : 27 décembre 2026**  
**Statut : prompts du pilote rédigés ; à geler avant les premières générations.**

## 1. Fichiers sources

- `data/benchmark/opportunities_pilot_v0.1.json` : 20 fiches EventLink.
- `data/benchmark/briefs_pilot_v0.1.json` : 20 briefs visuels structurés.
- `data/benchmark/prompts_pilot_v0.1.json` : deux prompts par fiche, soit 40 prompts.

Chaque prompt est associé à l'identifiant stable de sa fiche source. Le brief commun reste la référence sémantique ; les formulations adaptées aux modèles ne doivent pas changer la scène, les acteurs, l'action ni les contraintes.

## 2. Pourquoi deux formulations

### FLUX.2 Klein 4B

Le prompt est stocké comme un objet structuré (sujet, action, environnement, composition, style, lumière, couleurs, priorité visuelle et contraintes), puis sera sérialisé en chaîne JSON avant l'inférence. Black Forest Labs présente les prompts structurés comme une méthode de contrôle adaptée aux workflows de production. La fiche du modèle signale aussi que Klein ne dispose pas d'un mécanisme d'upsampling automatique du prompt : la description doit donc être suffisamment précise.

Réglages de départ documentés :
- `num_inference_steps = 4`
- `guidance_scale = 1.0`
- aucun prompt négatif.

### Z-Image-Turbo

Le prompt est une description naturelle détaillée, dans un ordre lisible : sujet, action, environnement, composition, style, lumière, palette et contraintes. Les mainteneurs recommandent des prompts longs et détaillés. Ils précisent que Z-Image-Turbo est distillé et ne s'appuie pas sur des prompts négatifs pendant l'inférence ; le notebook ne doit donc pas transmettre de champ `negative_prompt`.

Réglages de départ de l'exemple officiel :
- `num_inference_steps = 9` (la model card précise que cela correspond à 8 passages DiT effectifs)
- `guidance_scale = 0.0`
- aucun prompt négatif.

## 3. Variables communes

| Variable | Valeur pilote |
|---|---|
| Langue des prompts | Anglais |
| Dimensions demandées | 1024 × 576 |
| Ratio | 16:9 |
| Nombre d'images | 1 par modèle et par opportunité |
| Logo EventLink | Désactivé pendant l'évaluation |
| Texte intégré | Non demandé ; écrans et documents non lisibles |
| Graine | Même graine par opportunité pour les deux modèles |
| Ordre d'exécution | Un modèle à la fois |

La résolution 1024 × 576 est une configuration de départ commune, pas une garantie que les deux modèles la traiteront de manière optimale. Le premier notebook doit vérifier la forme réelle des sorties et signaler toute erreur avant le benchmark complet.

## 4. Règles de fidélité

- N'ajouter ni nom d'établissement, ni marque, ni sponsor, ni personne identifiable non fournis par la fiche.
- Ne pas inventer de montant, de date, de lieu précis, de prix ou de résultat.
- Préférer des environnements génériques lorsque la fiche ne donne pas de lieu identifiable.
- Ne pas faire apparaître de logo dans l'image générée ; le logo EventLink sera composé après évaluation.
- Les contraintes formulées dans le prompt doivent être visuelles et ne doivent pas injecter de faits nouveaux.
- Un brief peut choisir une mise en scène plausible, mais ce choix artistique ne doit pas être présenté comme un fait de l'opportunité.

## 5. Limites connues

- Les prompts sont une première version éditoriale, pas une preuve de qualité des modèles.
- La même graine ne produit pas des échantillons directement équivalents entre architectures ; elle améliore seulement la reproductibilité de chaque cas.
- Le format 16:9, la mémoire, le temps d'inférence et la compatibilité de précision devront être contrôlés sur le GPU réellement attribué par Kaggle.
- Les modèles seront évalués sur les images brutes, sans logo.
- Les prompts doivent être gelés avant le premier run complet. Toute modification ultérieure doit être versionnée.

## 6. Sources techniques officielles

- FLUX.2 Text to Image : https://docs.us.bfl.ai/flux_2/flux2_text_to_image
- FLUX.2 Klein 4B model card : https://huggingface.co/black-forest-labs/FLUX.2-klein-4B
- Z-Image-Turbo model card : https://huggingface.co/Tongyi-MAI/Z-Image-Turbo
- Z-Image-Turbo prompting guidance : https://huggingface.co/Tongyi-MAI/Z-Image-Turbo/discussions/8
- Kaggle Notebooks : https://www.kaggle.com/docs/notebooks



## 7. Modèle retenu après étude documentaire

Z-Image-Turbo est désormais le générateur par défaut de la baseline (voir docs/SELECTION_MODELE_V0.1.md). Les prompts FLUX restent conservés dans le corpus pilote comme archive de comparaison, mais ne sont plus nécessaires au pipeline actif.


## 8. Révision ciblée V0.2 — TI-OPP-001

Le prompt Z-Image-Turbo de TI-OPP-001 a été révisé après inspection de la première image. Le modèle avait généré un faux en-tête et des marques graphiques sur la feuille tenue par l'étudiant.

La version V0.2 :
- remplace les documents de candidature génériques par des feuilles de papier blanches, entièrement vierges ;
- interdit explicitement les en-têtes, logos, sceaux, icônes, lignes, cases, signatures, tampons, QR codes, filigranes, lettres et chiffres ;
- oriente les surfaces hors de l'axe de prise de vue et légèrement hors du plan de netteté ;
- conserve le même sujet, le même lieu générique, la même action et le même cadrage ;
- garde l'écran de l'ordinateur tourné à l'écart ou neutre, sans interface visible.

Le nouveau fichier data/benchmark/prompts_pilot_v0.2.json conserve les 20 identifiants ; seul le prompt Z-Image de TI-OPP-001 change. La V1 est conservée pour permettre la comparaison. Le rendu V2 est enregistré dans un dossier séparé et ne remplace pas l'image précédente.


## 9. Révision ciblée V0.3 — TI-OPP-001 — 28 décembre 2026

La revue de l’image V0.2 a confirmé deux artefacts : des lignes pseudo-imprimées sur la feuille et des marques sur l’écran du portable. V0.3 modifie uniquement le prompt Z-Image-Turbo de TI-OPP-001 :

- le verso totalement vierge de la feuille est la seule face visible par la caméra ; la face imprimée éventuelle est tournée vers l’étudiant et cachée ;
- les feuilles supplémentaires sont face cachée dans une chemise fermée ;
- le portable est entièrement fermé, sans écran visible ;
- les livres n’exposent aucun dos avec titre ;
- les surfaces et objets restent génériques et sans marque ;
- les versions V0.1 et V0.2 et leurs images ne sont pas remplacées.

Cette stratégie réduit les surfaces sur lesquelles le modèle peut inventer du pseudo-texte, sans garantir à elle seule son absence. Seul TI-OPP-001 est à régénérer pour la revue V0.3 ; le lot de 20 reste interdit avant validation humaine.
