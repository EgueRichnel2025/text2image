# Évaluation du planificateur visuel — v0.2

Date : 28 décembre 2026
Modèle : Qwen/Qwen3-1.7B adapté par QLoRA NF4 4 bits
Entraînement : Google Colab
Dossier Drive conservé : `Text2Image/training_runs/text2image_visual_planner_qwen3_1_7b_v0_2`

## 1. Résultat technique

| Indicateur | Modèle initial | Après QLoRA v0.2 |
|---|---:|---:|
| Taux de sorties conformes au schéma | 0 % | 100 % |
| Exemples évalués | 4 | 4 |
| Fiches sources indépendantes | 2 | 2 |
| Meilleure perte de validation après entraînement | — | 1.3311263 |

Le taux de conformité vérifie la validité JSON, les clés et types attendus, la présence d'un prompt suffisamment long et le format 16:9. Il ne mesure pas la fidélité aux faits, la pertinence de la scène ni l'absence d'invention.

Les quatre exemples représentent deux variantes chacune de seulement deux fiches sources (TI-OPP-005 et TI-OPP-020). Ils ne constituent donc pas quatre observations indépendantes. La perte de validation est une mesure d'apprentissage, pas une mesure directe de qualité sémantique.

## 2. Revue qualitative des sorties

### TI-OPP-005 — Continental Youth AI Challenge 2026–2027

**Faits source :** le concours invite les jeunes innovateurs à proposer une solution d'IA répondant à un défi africain. Les thèmes affichés couvrent plusieurs domaines. L'inscription est annoncée comme gratuite.

**Points observés dans les sorties adaptées :**
- Les équipes de jeunes et la conception d'une solution d'IA sont cohérentes avec la fiche.
- Le modèle transforme parfois la solution en « prototype tangible » ou en prototype d'apprentissage automatique. La fiche ne précise ni produit, ni appareil, ni méthode particulière. Ces éléments doivent rester des abstractions visuelles, pas être décrits comme des faits sur le concours.
- La formulation « solution d'IA libre » confond potentiellement la gratuité de l'inscription avec une éventuelle licence libre / open source de la solution. La fiche ne confirme pas que les solutions doivent être open source.
- Le laboratoire ou coworking est un choix de mise en scène, pas un lieu confirmé par la fiche. Il faut le garder générique et ne pas le présenter comme le lieu réel du concours.

**Point de qualité des références :** le brief supervisé v0.2 propose déjà un « prototype d'IA » et un « laboratoire numérique ou espace de coworking ». Il a donc pu apprendre au modèle à concrétiser excessivement la scène. Les exemples de référence doivent mieux distinguer les faits sources des accessoires illustratifs.

### TI-OPP-020 — AfricaTech Prize 2027

**Faits source :** les startups candidates doivent être basées en Afrique et commercialiser un produit sur au moins un marché africain, avec une traction démontrable. Six finalistes seront invités à Paris pour pitcher devant un jury d'investisseurs et de décideurs. Plusieurs secteurs sont possibles, mais aucun secteur n'est attribué à une startup particulière.

**Points observés dans les sorties adaptées :**
- La startup africaine, la solution technologique générique et le pitch sont cohérents avec la fiche.
- Le terme « prototype » est imprécis : la fiche parle d'un produit déjà commercialisé. Préférer « produit technologique commercialisé, non spécifié ».
- La mention d'un jury d'investisseurs est bien présente dans la source pour les six finalistes. La sortie V2 qui indique qu'aucun investisseur n'est présenté comme jury est donc trop restrictive.
- Ne pas montrer ou suggérer que toutes les candidatures sont déjà finalistes. Le pitch à Paris concerne les six finalistes.
- L'ajout d'un « technicien » dans la sortie V1 n'est pas étayé par la fiche et n'est pas nécessaire à l'image.

**Point de qualité des références :** le brief supervisé v0.2 autorise « prototype ou produit technologique » et une scène de salon d'innovation. Cette formulation est moins précise que le fait source d'un produit commercialisé et contribue à l'ambiguïté.

## 3. Conclusion

Le run v0.2 démontre une forte amélioration de la conformité structurelle. Il ne démontre pas encore que le planificateur produit systématiquement des scènes fidèles et factuellement prudentes.

**Statut : expérimental — non validé pour une intégration autonome en production.** L'adaptateur v0.2 et son rapport doivent être conservés sans écrasement.

## 4. Suite recommandée

1. Conserver les artefacts d'entraînement v0.2 comme référence immuable.
2. Réviser les consignes d'annotation et les cibles supervisées : distinguer explicitement faits confirmés, abstractions visuelles acceptables et détails interdits.
3. Corriger les ambiguïtés des briefs et prompts, notamment la « solution libre » pour TI-OPP-005 et le « prototype » pour TI-OPP-020.
4. Ajouter un contrôle de fidélité factuelle indépendant du contrôle JSON : comparaison source/brief/prompt, contradictions et éléments non étayés, avec revue humaine.
5. Constituer un jeu de test plus large avec davantage de fiches sources indépendantes. Les deux fiches actuelles sont insuffisantes pour conclure sur la généralisation.
6. Après cette revue, effectuer un seul test de génération avec Z-Image-Turbo à partir d'un prompt vérifié manuellement. Ce test évaluera le rendu du générateur, pas à lui seul l'autonomie du planificateur.

Aucun nouvel entraînement ni fine-tuning du générateur d'images n'est justifié par les seules métriques actuelles.

## 5. Verdict détaillé sur les quatre sorties adaptées

| Exemple | Verdict | Motif principal |
|---|---|---|
| TI-OPP-005-V1 | PARTIAL | L'équipe qui conçoit une solution d'IA est cohérente ; le prototype et le décor de laboratoire sont des extrapolations qui doivent rester explicitement illustratives. |
| TI-OPP-005-V2 | FAIL | La sortie parle d'une « solution d'IA libre », alors que la source confirme seulement la gratuité de l'inscription ; elle spécifie aussi un prototype d'apprentissage automatique sans preuve. |
| TI-OPP-020-V1 | PARTIAL | Le pitch devant des investisseurs est confirmé pour les six finalistes ; la sortie remplace toutefois le produit commercialisé par un prototype et ajoute un technicien non mentionné. |
| TI-OPP-020-V2 | PARTIAL | Le produit générique et la startup sont cohérents, mais l'incertitude affirme à tort qu'aucun investisseur n'est présenté comme jury alors que la fiche le dit explicitement. |

**Bilan strict : 0/4 PASS complets, 3 PARTIAL, 1 FAIL.** Revue qualitative de deux fiches sources seulement ; ce n'est pas une estimation statistique de la généralisation.

## 6. Revue des anciennes sorties Z-Image-Turbo disponibles localement

Ces images proviennent d'itérations antérieures et ne sont pas des générations à partir des prompts corrigés du présent contrôle :
- outputs/pilot_v0.4/TI-OPP-001_raw_v0.4.png : composition photographique crédible et sujet clair, mais faux caractères et fausses rubriques visibles sur la feuille et l'écran.
- outputs/pilot_v0.4/TI-OPP-001_final_v2.5.png : la composition post-traitée ajoute des titres et champs visuellement lisibles, mais ces informations ne sont pas garanties par la source ; ne pas publier cette sortie.
- outputs/pilot_v0.4/TI-OPP-009_review/TI-OPP-009.png : image en mosaïque 3 × 3, contraire à la règle d'une scène unique et cohérente.

**Bilan visuel antérieur :** qualité esthétique parfois bonne, mais fidélité typographique et respect de la composition insuffisants sur ces exemples. Ces anciennes images ne valident ni ne condamnent le prompt vérifié de TI-OPP-005.

## 7. Prochaine validation Z-Image-Turbo

Le notebook colab/Text2Image_ZImage_Visual_Validation_V0_1.ipynb a été préparé pour générer une seule image TI-OPP-005 à partir d'un prompt relu manuellement. La sortie sera conservée séparément dans Google Drive. Il faudra exécuter ce notebook sur un GPU Colab de classe 16 Go et examiner l'image produite avant de conclure sur la qualité actuelle du générateur.


## 8. Revue complémentaire du générateur via Hugging Face

Deux images TI-OPP-005 générées dans la démonstration officielle Z-Image-Turbo ont été récupérées et archivées :
- V1 : rendu photoréaliste, visuellement cohérent mais ne respectant pas le style 3D visé.
- V2 : rendu 3D stylisé, scène de collaboration lisible, visualisation IA abstraite, sans texte ni logo inventé gênant.

Verdict du générateur : PASS visuel provisoire pour la direction 3D avec prompt explicite. La V2 devient une référence visuelle interne.

Cette validation ne concerne pas le planificateur QLoRA : les prompts ont été écrits et ajustés manuellement. Il faut encore vérifier que le planificateur peut produire un prompt de cette qualité et de cette fidélité à partir d'une fiche source.
