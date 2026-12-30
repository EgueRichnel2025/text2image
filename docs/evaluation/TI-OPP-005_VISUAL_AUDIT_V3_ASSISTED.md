# TI-OPP-005 V3 — Revue visuelle assistée et porte de publication

Date de contrôle : 30 décembre 2026
Nature du contrôle : **inspection visuelle assistée par IA et vérifications locales déterministes**
Décision visuelle : **PASS pour le candidat expérimental, sous réserve d'une revue humaine**
Décision de publication : **BLOCKED — aucune approbation humaine/factuelle enregistrée**

## Périmètre et provenance

La revue porte sur le candidat V3 produit depuis le PNG brut de TI-OPP-005 V0.1, sans régénération de scène.

- Source PNG V0.1 : SHA-256 `855bef552b4295ba8147a3b142afae2b2fdb9ee44e2f5dfaa25fd117882c96b2`
- PNG brut réparé V3 : SHA-256 `9cf5be164ab3a112ba6b9fcfdd586df4b28a7ab515c9ae0eb73607abd8e22ddf`
- PNG signé V3 : SHA-256 `90b9247e4716516d25dec549c9fd3ab8dde5032477caac9f6219abaa9c221e97`
- Manifeste JSON : SHA-256 `ef43ab9573f3965b1c092b6ac036765357bef57bbe1ca09f7e738aad8735693f`
- Dimensions du PNG brut et signé : `1024 × 576` (16:9)
- Icône EventLink utilisée : SHA-256 `f2d9bb74629dc0465172e96f7f7af15d1765c3d911bd8f2d01fc8809362a3b21`

La validation locale confirme que les empreintes inscrites dans le manifeste correspondent aux deux PNG. La différence entre PNG brut et PNG signé est limitée à la boîte `x=949..1006, y=501..558`, correspondant à la signature en bas à droite.

## Grille de revue visuelle

| Critère | Résultat | Constat |
|---|---|---|
| Cinq personnes humaines | PASS | Les cinq personnes attendues restent visibles dans la scène. |
| Robot à l'extrême gauche | PASS | Aucun robot visible dans la zone précédemment occupée. |
| Visages et apparence des personnes | PASS | Les cinq régions faciales contrôlées ont zéro pixel modifié entre le PNG source et le PNG brut V3. |
| Composition générale | PASS | La table, le groupe, le cadrage et la hiérarchie visuelle sont préservés. |
| Format | PASS | 1024 × 576, soit 16:9. |
| Écran mural supérieur gauche | PASS | Interface abstraite composée de barres et de graphiques, sans texte identifiable. |
| Écran mural supérieur droit | PASS | Le contenu a été remplacé intégralement ; aucun fragment de l'ancienne interface ne reste visible dans la zone d'affichage. |
| Moniteur inférieur droit | PASS | Interface abstraite cohérente avec la palette retenue. |
| Écran de l'ordinateur portable | PASS | Pseudo-code remplacé par des formes de tableau de bord non textuelles. |
| Moniteur reconstruit à gauche | PASS AVEC RÉSERVE | Le contenu est lisible comme interface illustrative ; sa reconstruction est plus graphique que photographique et mérite un dernier regard humain à pleine résolution. |
| Signature EventLink | PASS | Icône officielle carrée orange en bas à droite ; le PNG brut reste séparé. |
| Cohérence des écrans | PASS | Palette commune bleu nuit, cyan, rose et touches jaunes. |

## Contrôles déterministes exécutés

- Vérification d'ouverture des PNG et des dimensions : PASS.
- Vérification SHA-256 du PNG brut, du PNG signé et du manifeste : PASS.
- Vérification de la zone modifiée par la signature : PASS.
- Différence pixel à pixel dans les cinq régions faciales contrôlées : `0` pixel modifié pour chacune.
- Tests spécifiques de la retouche CPU : 3 réussis.
- Suite complète du dépôt : 179 tests réussis.
- `python3 scripts/validate_project.py` : `PROJECT VALIDATION: OK`.

Ces contrôles ne remplacent pas une expertise humaine de la qualité graphique.

## Décision et limites de publication

Le candidat V3 **réussit la revue visuelle assistée** pour poursuivre l'évaluation. Il n'est pas déclaré prêt pour la production.

Le manifeste reste volontairement :

- `status = research_baseline_not_approved`
- `publication_ready = false`
- `human_visual_review = required_not_performed`
- `factual_review = required_not_performed`

L'illustration est un rendu générique de collaboration. Elle n'est pas reliée à une fiche d'opportunité factuellement approuvée dans le pipeline standard. La procédure officielle `record_image_review.py` exige une approbation factuelle préalable et une revue humaine séparée ; cette revue assistée ne doit donc pas être écrite comme un avis humain et ne doit pas produire `image_review.json`.

**Conclusion :** le candidat visuel V3 peut être conservé comme référence expérimentale. L'intégration en production EventLink reste bloquée jusqu'à la validation factuelle de la fiche cible et à la revue visuelle humaine finale.
