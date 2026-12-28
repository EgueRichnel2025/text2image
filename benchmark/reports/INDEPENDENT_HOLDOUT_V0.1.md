# Text2Image — Jeu indépendant d'évaluation v0.1

Date : 28 décembre 2026
Statut : HOLDOUT EXPLORATOIRE — réservé à l'évaluation, jamais à l'entraînement.

## Sources incluses

| ID | Opportunité | Type |
|---|---|---|
| TI-HOLDOUT-001 | KU Leuven Scholarship for Africa 2027–2028 | Bourse de master |
| TI-HOLDOUT-002 | AIMS AI for Science Master's Programme 2027–2028 | Master spécialisé et bourse |
| TI-HOLDOUT-003 | ARUA Early Career Research Fellowship 2027 | Fellowship de recherche |
| TI-HOLDOUT-004 | ACSPR Research & Innovation Fellowship 2027 | Fellowship de recherche |
| TI-HOLDOUT-005 | Mauritius-Africa Scholarship Scheme 2027 | Bourse gouvernementale |

Ces cinq sources sont absentes des vingt fiches d'entraînement v0.2.1.

## Séparation des fichiers

- independent_holdout_inputs_v0.1.json : seules les fiches envoyées au modèle.
- independent_holdout_reference_v0.1.json : faits confirmés, distinctions critiques, choix visuels autorisés et interdits ; évaluateur humain uniquement.
- independent_holdout_v0.1.zip : paquet complet.

Ne jamais transmettre le fichier de référence au modèle.

## Protocole

1. Geler le prompt système original v0.2, le schéma JSON et les paramètres de génération.
2. Charger uniquement le fichier d'entrées et générer une sortie par fiche.
3. Sauvegarder les sorties brutes sans correction manuelle.
4. Vérifier le JSON et le schéma automatiquement.
5. Ouvrir ensuite le fichier de référence et noter séparément la fidélité factuelle, la cohérence de scène et l'adéquation au style 3D.
6. Conserver les sorties, verdicts, commentaires et paramètres.

## Limites

- Cinq cas suffisent pour un premier contrôle exploratoire, pas pour une estimation robuste de la performance en production.
- ACSPR ne précise ni rémunération ni lieu de présence ; ces éléments doivent rester inconnus.
- L'appel mauricien impose une nomination nationale ; les modalités locales doivent être revalidées par pays avant publication.
- Les appels peuvent évoluer ; les sources doivent être revérifiées avant usage public.

Une fois les résultats utilisés pour corriger le modèle ou le prompt, ce jeu devient un jeu de développement. Un test final ultérieur devra contenir de nouvelles sources jamais consultées.
