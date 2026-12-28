# Text2Image v0.2.1 — candidate dataset audit

Date: 28 décembre 2026  
Statut: CANDIDAT — revue humaine obligatoire avant tout entraînement.

## Provenance
Cette version est dérivée de l'archive v0.2. L'archive et le JSON v0.2 originaux ne sont pas modifiés. Les 20 fiches sources et les 40 identifiants d'exemples sont conservés.

## Modifications incluses
- Uniformisation des 40 cibles vers le style « illustration éditoriale 3D semi-réaliste ».
- TI-OPP-001-V1/V2 : représentation d'une candidature en ligne, sans formulaire papier inventé.
- TI-OPP-005-V1/V2 : retrait des prototypes et des cas d'usage IA non confirmés ; scène recentrée sur la proposition et la discussion d'idées.
- TI-OPP-007-V1/V2 : représentation d'une proposition conceptuelle, sans prototype ni procédé énergétique précis.
- TI-OPP-003-V1/V2 : remplacement du prototype implicite par un concept entrepreneurial lié au développement durable.
- TI-OPP-004-V1/V2 : retrait du prototype et du jury non confirmés ; représentation d'une idée ou d'une jeune entreprise.
- TI-OPP-007-V1/V2 : représentation d'une proposition conceptuelle, sans prototype ni procédé énergétique précis.
- TI-OPP-008-V1/V2 : retrait de la maquette de satellite et des projets spécifiques attribués aux stagiaires.
- TI-OPP-012-V1/V2 : scène recentrée sur la préparation d'un article avant acceptation, sans conférence déjà acquise.
- TI-OPP-013-V2 : harmonisation des acteurs et objets avec la scène de démonstration participative.
- TI-OPP-015-V1/V2 : produit existant présenté comme produit, sans le qualifier de prototype.
- TI-OPP-016-V2 : cohérence entre scène de foyer, acteurs, objets et éléments obligatoires.
- TI-OPP-017-V1/V2 : retrait du prototype générique non nécessaire ; distinction entre pitch et répétition du pitch.
- TI-OPP-019-V1/V2 : préparation du pitch deck sans maquette technique ou équipement spatial inventé.
- TI-OPP-018-V1/V2 : technologie d'assistance conservée à un niveau générique, sans dispositif précis inventé.
- TI-OPP-020-V1/V2 : produit commercialisé explicite ; retrait du prototype ; distinction entre toutes les candidatures et le pitch réservé aux six finalistes.
- Contrôle final de cohérence des champs : retrait des mentions résiduelles de jury/prototype dans les compositions, correction du sujet principal et alignement des acteurs, objets et scènes pour les exemples concernés.
- TI-OPP-009-V2 : mention explicite du coéquipier à distance dans les acteurs et objets.
- TI-OPP-010-V1 : traduction de la scène en français pour respecter la langue du brief.
- TI-OPP-011-V2 : retrait du mentor des acteurs obligatoires dans la variante individuelle à distance.
- TI-OPP-014-V2 : acteurs corrigés pour une scène montrant deux contributeurs.
- TI-OPP-017-V2 : environnement de répétition du pitch distingué d'une scène de finale.
- TI-OPP-019-V1/V2 : sujet principal et composition alignés sur la préparation du pitch deck.

## Contrôles automatiques réalisés
- 40 exemples présents et identifiants uniques.
- Schéma JSON cible inchangé : clés supérieures, brief et contraintes de rendu conformes.
- Types de champs vérifiés.
- Ratio 16:9 présent pour tous les exemples.
- Un seul vocabulaire de style 3D éditorial appliqué aux briefs.
- Prompts de génération contrôlés pour exclure les termes de photographie.

## Limites et validation restante
Cette version est une proposition de correction, pas une validation humaine finale. Les 40 exemples doivent être relus avec leurs fiches sources, notamment les choix de décor et la distinction entre faits confirmés et décisions artistiques. Les faits des opportunités doivent être revalidés à la source avant publication ou candidature.

Le jeu de test TI-OPP-005/TI-OPP-020 a déjà servi au développement des prompts ; il ne constitue plus un test indépendant. Un nouveau jeu de test fondé sur des fiches jamais vues est nécessaire.

Aucun entraînement n'a été lancé avec cette version. L'adaptateur v0.2 reste inchangé.
