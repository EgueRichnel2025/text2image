# Corpus pilote EventLink

Le corpus pilote contient 15 à 20 fiches réelles au départ. Ce volume sert à tester le pipeline et à comparer les premiers générateurs ; ce n'est pas un dataset de fine-tuning.

Pour chaque fiche :
1. copier `opportunity_template.json` et attribuer un identifiant unique ;
2. conserver le titre et la description d'origine ;
3. indiquer la catégorie et la référence à la source ;
4. laisser les champs inconnus à `null` ;
5. ne pas ajouter de faits qui ne figurent pas dans la fiche.

Ne pas mélanger ces fiches avec les futures images d'entraînement. Un corpus de test final distinct sera créé après le pilote.


## Collecte pilote — 27 décembre 2026

Un premier lot de **20 opportunités** a été collecté à partir de pages officielles d’organisateurs et d’institutions :

- `opportunities_pilot_v0.1.json` : données structurées, URL sources, public cible, dates et statut de candidature.
- `opportunities_pilot_v0.1.md` : index lisible et précautions de collecte.

Les fiches sont conservées en français pour préparer le pipeline EventLink. Le champ `source_reference` pointe vers la page d’origine. Les statuts signalent notamment les appels déjà ouverts, les inscriptions continues et ceux dont la fenêtre doit encore ouvrir.

Attention : la présence dans le corpus de benchmark ne signifie pas qu’une opportunité est éligible pour chaque utilisateur. Les restrictions de pays, d’âge, de statut étudiant, de type d’organisation ou de présence physique sont indiquées dans `notes`. Revalider chaque appel avant publication.

Cette collecte est terminée. Les briefs visuels et les prompts appariés ont maintenant été préparés ; aucune image d’entraînement n’a été collectée.


## Préparation des briefs visuels — 27 décembre 2026

Le fichier `briefs_pilot_v0.1.json` contient un premier brief structuré pour chacune des 20 opportunités. Chaque brief sépare le sujet et la scène proposés, les éléments à inclure, les éléments à éviter, les faits réellement soutenus par la fiche et les incertitudes à ne pas combler.

Validation technique effectuée : JSON valide, 20 entrées, 20 identifiants uniques et aucun champ obligatoire manquant. Ces briefs constituent une première proposition éditoriale à relire avant de figer les prompts des deux modèles. Ils ne sont pas encore des prompts finaux et aucune génération d'image n'a été exécutée.


## Prompts du pilote — 27 décembre 2026

Le fichier `prompts_pilot_v0.1.json` contient 40 prompts : un prompt FLUX.2 Klein 4B et un prompt Z-Image-Turbo pour chacune des 20 opportunités. Ils dérivent du même brief, conservent le même sujet et la même scène, et utilisent des formulations adaptées aux recommandations officielles de chaque famille de modèles. Le protocole est décrit dans `benchmark/PROMPTING_METHOD_V0.1.md`.

Validation technique : JSON valide, 20 identifiants alignés avec les briefs, 40 prompts non vides. Paramètres de départ : FLUX.2 Klein (4 étapes, guidance 1.0), Z-Image-Turbo (9 étapes demandées, guidance 0.0), résolution commune demandée 1024 × 576, graine identique au sein de chaque paire. Aucun logo ni prompt négatif. La résolution et la mémoire seront testées sur le GPU Kaggle réel avant le run complet.


## Révision ciblée V0.3 — 28 décembre 2026

`prompts_pilot_v0.3.json` conserve les 20 opportunités et les prompts FLUX. Seul le prompt Z-Image-Turbo de TI-OPP-001 est modifié pour ne plus exposer de face de document imprimée ni d’écran : verso vierge face caméra, pages face cachée, chemise et ordinateur fermés. V0.1 et V0.2 sont conservés.


## Révision ciblée V0.4 — 28 décembre 2026

`prompts_pilot_v0.4.json` restaure explicitement les indices visuels de candidature : formulaire structuré avec rubriques et cases, lettre de motivation à mise en page conventionnelle, étudiant avec stylo en train de compléter le dossier et portail de candidature visible sur l’ordinateur. L’objectif n’est plus de cacher les documents pour éviter le pseudo-texte, mais de faire comprendre immédiatement la préparation d’une candidature à une bourse. Les sorties V0.1 à V0.3 sont préservées ; le test reste limité à `TI-OPP-001`.
\n\n## Compositing déterministe V1.0 — 28 décembre 2026\n\nLe module `scholarship_compositor.py` remplace, pour `TI-OPP-001`, la surface du formulaire et celle de l’écran par des mises en page contrôlées et cohérentes. Les quadrilatères de projection sont calibrés sur la composition V0.4 de cette opportunité ; les mains et le stylo sont conservés depuis la photographie d’origine. Le PNG généré brut reste intact ; le PNG final porte le suffixe `_composited`. Ce calibrage ne doit pas être réutilisé aveuglément sur les 19 autres scènes : chaque nouvelle surface exige une géométrie adaptée à son image.\n

## Audit et révision v0.2 — 28 décembre 2026

Les 20 fiches source v0.1 sont conservées sans modification. Les briefs revus sont dans briefs_pilot_v0.2.json et les prompts Z-Image-Turbo dans prompts_pilot_v0.5.json (deux propositions par fiche). Le rapport de corrections se trouve dans benchmark/AUDIT_DATASET_V0.2.md.

Le dataset de planification dans data/training/visual_planning_pairs_pilot_v0.2.json contient 40 exemples conditionnés par une consigne de variation interne. Le split doit être groupé par opportunity_id : 16 fiches train, 2 validation et 2 test (32/4/4 exemples). Les variantes synthétiques d'une même fiche ne sont jamais réparties dans plusieurs partitions.
