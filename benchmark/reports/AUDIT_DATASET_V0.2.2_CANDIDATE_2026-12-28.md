# Audit sémantique du dataset candidat v0.2.2

Date : 28 décembre 2026
Mise à jour de la composition : 30 décembre 2026.
Statut : CANDIDAT — revue humaine obligatoire avant entraînement.

## Provenance

- Source : `visual_planning_pairs_pilot_v0.2.1_candidate.json` (SHA-256 `748b2ac8d12e764df5f1a564556a5372dc53b6b8902ff0e01cf5184c1f3e57ad`).
- 20 fiches sources et 40 exemples conservés ; mêmes identifiants et variantes.
- L'adaptateur v0.2.1 est inchangé ; aucun entraînement n'a été lancé.

## Corrections ciblées

- TI-OPP-002-V1 : suppression de la caractérisation d'une femme non justifiée par la source ; scène décrite de manière neutre.
- TI-OPP-001-V2, TI-OPP-002-V1, TI-OPP-011-V1, TI-OPP-015-V2, TI-OPP-016-V1/V2, TI-OPP-017-V1/V2 et TI-OPP-020-V2 : retrait des mentions de lumière de `color_palette`, transfert et harmonisation dans `mood_and_lighting`.
- TI-OPP-019-V1 : suppression de la répétition de l'expression « space sector » dans le prompt anglais.
- TI-OPP-018-V1 : choix explicite d'une équipe de trois collaborateurs et d'un utilisateur adulte ; suppression de l'alternative individuel/équipe.

## Résultats du validateur

- Exemples analysés : 40.
- Exemples avec des avertissements/erreurs restants : 0.
- Nombre d'issues par code : `{}`.

Aucune erreur ou avertissement détecté par les règles sémantiques actuelles.

## Limites

Un résultat sans issue signifie uniquement que les règles déterministes actuelles n'ont pas identifié de problème. Il ne prouve pas la fidélité factuelle, la qualité artistique ni la robustesse générale. Toutes les 40 cibles doivent être relues par rapport aux fiches sources avant entraînement.

La comparaison avec le run GPU v0.3 reste nécessaire pour mesurer le comportement réel du modèle. Toute nouvelle adaptation nécessite une décision séparée et un run T4/Colab ; l'adaptateur v0.2.1 ne sera pas écrasé.
