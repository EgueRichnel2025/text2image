## Unreleased — EventLink event-specific campaign posters v0.3

- Replace the dense information-sheet poster with a sparse, full-bleed 16:9 campaign composition: title, organizer, at most two short facts, optional source-linked CTA and the official EventLink app-icon signature.
- Mirror the seven canonical EventLink category colors and pass the resolved category/color into both planner input and Z-Image-Turbo artwork prompts.
- Remove the global category palettes and the fixed hackathon-only visual recipe; the artistic medium, subject concept, supporting palette and lighting are now chosen for each opportunity.
- Reserve an event-specific typesetting area, keep the generated artwork text/logo-free, and keep long descriptions, eligibility and detailed facts on the EventLink opportunity page.
- Add category-color, prompt, minimal-copy, full-bleed-rendering and provenance regression tests.

## Unreleased — semantic recovery v0.7

- Add `grounded_coherence_v0.7` with an explicit immutable JSON type contract and a dedicated strict repair prompt.
- Make semantic repair iterative (maximum two passes) and feed the latest candidate plus exact structural/semantic failures into the next pass.
- Add conservative JSON recovery for objects missing only final closing delimiters and lossless `color_palette` list-to-string normalization; all candidates still pass structural and semantic validation.
- Add Kaggle v0.10 inference notebook to re-evaluate the three previously blocked development records without retraining or holdout access.

## Unreleased

- Fix Kaggle v0.9 dependency constraints: Transformers 5.27.1 requires `huggingface-hub>=2.4.0,<3.0`; Pillow is constrained to `>=10.0.1,<13.0`.

# Changelog

## Unreleased
- Renforce le prompt de réparation v0.6 : anglais exclusif pour `generation_prompt`, interfaces abstraites illisibles, logos uniquement dans les exclusions, identité non inférée et JSON strict sans Markdown.
- Applique la récupération JSON déterministe aux sorties de réparation sémantique ; les objets extraits repassent intégralement les validations structurelle et sémantique, et les réponses brutes restent archivées.
- Documente la politique de récupération des réponses réparées, y compris le refus de deviner les JSON tronqués.
- Ajoute les trois échecs de l'évaluation Kaggle v0.8 comme régressions et couvre les réparations JSON entourées de Markdown.
- Ajout du notebook Kaggle v0.8 pour évaluer `grounded_coherence_v0.6` sur trois fiches de développement, avec adaptateur v0.2.1 inchangé, aucun entraînement et aucun accès au holdout.
- Ajout du prompt actif `grounded_coherence_v0.6` : état de candidature/bourse explicite, séparation citoyenneté-résidence-pays d'études, interdiction du texte lisible dans les documents et données, et choix de scène ancré dans l'activité centrale.
- Renforcement du validateur sémantique : extraction sûre de la fiche JSON intégrée dans `model_input`, distinction entre pays hôte et identité du public cible, détection d'un bénéficiaire de bourse non confirmé et détection des documents/données demandés lisibles.
- Validation de l’icône carrée orange EventLink comme signature officielle des illustrations : actif versionné avec provenance SHA-256, usage par défaut sans `--logo`, format réduit (8,5 % × 10 %) et métadonnées distinguant l’icône d’application d’un futur wordmark.
- Ajout d’une galerie HTML de cinq références visuelles historiques, avec provenance, limites, SHA-256 et feuille CSV de revue humaine protégée contre l’écrasement.
- Ajout d’un lanceur post-approbation qui enchaîne génération Z-Image-Turbo, compositing du logo officiel, vérification des empreintes et attente explicite d’une revue humaine.
- Ajout d’un compositing déterministe de l’actif officiel EventLink sur les rendus approuvés : image brute préservée, PNG final séparé et empreintes SHA-256, avec revue humaine ciblant le rendu final.
- Ajout d’une revue humaine post-génération, avec évaluations factuelle et visuelle séparées, décision dérivée et empreintes SHA-256 liant l’avis au rendu exact.
- Ajout de `grounded_coherence_v0.5` : ancrage strict des faits, fidélité des critères d'éligibilité, rôles non inventés, casting unique, logos interdits dans les éléments positifs et séparation stricte couleurs/éclairage.
- Renforcement du validateur sémantique : détection des faits `factual_basis` sans recouvrement lexical avec la source, confusion ressortissant/résident, relation de guidance inventée, logo dans les objets et alternatives de casting dans l'action ; une violation de palette bloque maintenant l'export.
- Ajout d'une tentative bornée de correction sémantique ; une réponse corrigée doit repasser à la fois le contrat JSON et le validateur sémantique avant tout export.
- Ajout du notebook Kaggle v0.7 et de son archive distincte, en inférence uniquement avec l'adaptateur v0.2.1 inchangé.
- Ajout de `grounded_coherence_v0.4.1` avec squelette JSON complet et forme objet explicite pour `rendering_constraints`.
- Ajout de deux tentatives bornées de réparation JSON sur le même modèle/adaptateur ; chaque sortie est archivée et revalidée, sans contourner les contrôles sémantiques ou factuels.
- Ajout du notebook Kaggle v0.6 dédié au test du prompt v0.4.1, sans entraînement ni accès au holdout.
- Ajout du prompt système `grounded_coherence_v0.3` pour renforcer l'ancrage démographique, la cohérence du nombre de personnes, la politique de logos et la séparation palette/lumière.
- Renforcement des instructions de fidélité transmises avec chaque fiche source.
- Nouveau notebook Kaggle v0.2 avec traçage du prompt système et archive de résultats vérifiée en fin d'exécution.
- Correction du manifeste : l'étape de validation structurelle est marquée `passed` avant la validation sémantique.
- Ajout d'une revue factuelle explicite, liée par SHA-256 aux artefacts ; le mode de génération de production refuse les plans non approuvés ou modifiés.
- Préparation d'un dataset candidat v0.2.2 corrigé sur les 40 cibles ; l'ancien v0.2.1 et son adaptateur restent inchangés.
- Ajout du prompt système schema-first v0.3.1 et de son notebook T4 comparatif après le run v0.3 qui avait échoué au contrat JSON.
- Retour au prompt d'entraînement `original_v0.2` pour la baseline v0.4 après les échecs structurels des prompts v0.3/v0.3.1 ; les validateurs sémantiques restent actifs.

## 0.3.0 — restructuration du dépôt
- Centralisation du code, des données, des notebooks, de la documentation et des artefacts v0.2.1.
- Séparation explicite du visual planner, du prompt engineering, du moteur d’image et de l’évaluation.
- Ajout des contrats JSON et des tests de cohérence.
- Conservation des résultats d’entraînement QLoRA v0.2.1.

## 0.2.1 — candidate dataset et entraînement
- 20 fiches sources et 40 cibles supervisées.
- Adaptateur Qwen3-1.7B QLoRA NF4 entraîné sur Kaggle.
- Meilleure perte de validation : 1.345904678106308.

## [Unreleased] - v0.6 offline reliability

- Add conservative deterministic recovery for wrapped or fragmented planner JSON output.
- Reject conflicting duplicate root sections instead of selecting an arbitrary variant.
- Add an offline audit command for saved Kaggle raw and repair responses; no model or GPU is loaded.
- Preserve mandatory human factual review after structural and semantic checks.

## [Unreleased] - v0.6.1 semantic guardrails

- Detect country and demonym claims in visible plan fields when the source record does not name that country.
- Detect generated logos in positive actor/object fields even when policy wording lists logos later in a longer no-text rule.
- Add source-bound, locally validated plan candidates for the two blocked Kaggle v0.5 cases; they remain pending human factual review.
- Document the v0.6.1 offline semantic review procedure and the finite scope of country/demonym rules.
