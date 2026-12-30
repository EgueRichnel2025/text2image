# Revue visuelle du premier rendu Z-Image-Turbo — TI-OPP-005 V0.1

Date de revue : 30 décembre 2026  
Type : revue visuelle assistée, à confirmer par un évaluateur humain  
Statut global : **FAIL — référence expérimentale uniquement, non approuvée**

## Provenance et intégrité

- Archive locale : `text2image_eventlink_zimage_signature_v0_1.zip`
- SHA-256 ZIP : `e4fa6d5577e61c4a0bb4fd8745920773dd8618c423b3b85db45419799087937f`
- Modèle : `Tongyi-MAI/Z-Image-Turbo`
- Révision modèle : `f332072aa78be7aecdf3ee76d5c247082da564a6`
- Dépôt : `d570e179524af05fb6724986f93c3e164e3e0429`
- Seed : `20261232`
- Dimensions : `1024 × 576` (16:9)
- GPU : NVIDIA Tesla T4 ; pic VRAM rapporté : 13.396 GiB
- Durée génération rapportée : 207.964 s
- Prompt : `v0.3`, écrit manuellement dans `data/benchmark/prompts_pilot_v0.3.json`
- SHA-256 PNG brut : `855bef552b4295ba8147a3b142afae2b2fdb9ee44e2f5dfaa25fd117882c96b2`
- SHA-256 PNG signé : `003de9d5a39d7f033173033868e60f5c3e331a78f9eb9acec83b2f943cc6eab4`
- SHA-256 icône EventLink : `f2d9bb74629dc0465172e96f7f7af15d1765c3d911bd8f2d01fc8809362a3b21`

L'archive contient le PNG brut, le PNG signé et les métadonnées associées. Le test ZIP a réussi sans membre corrompu.

## Évaluation des critères

| Critère | Verdict | Observation |
|---|---|---|
| Style 3D éditorial semi-réaliste | PASS | Le rendu respecte la direction artistique retenue. |
| Format paysage 16:9 | PASS | Image en 1024 × 576. |
| Équipe réunie autour d'un ordinateur | PASS | Cinq personnes humaines sont regroupées autour du laptop. |
| Composition cohérente | PASS | Une scène unique de collaboration, lisible et hiérarchisée. |
| Lumière et palette | PASS | Éclairage doux, dominante bleu nuit/cyan et accents orange. |
| Signature EventLink | PASS | Icône officielle en bas à droite ; le PNG brut est conservé séparément. |
| Interfaces abstraites et non textuelles | PARTIAL | Certains éléments des écrans ressemblent à des lignes de pseudo-code ou à des libellés. |
| Aucun robot/personnage non humain | FAIL | Un petit personnage robotique est visible à l'extrême gauche, malgré son interdiction explicite dans le prompt. |
| Appui factuel de l'opportunité | NON ÉVALUÉ | Génération en mode recherche, sans validation factuelle humaine liée à un artefact approuvé. |

## Décision

Le défaut robotique contredit une contrainte explicite du prompt. Le rendu ne doit pas devenir un exemple PASS ni une référence de production. Il est conservé comme **cas de régression utile** : il montre que l'interdiction générale des robots n'a pas été respectée par ce tirage.

Le statut des métadonnées `research_baseline_not_approved`, `publication_ready=false` et `human_factual_review=required_not_performed` est cohérent avec cette décision.

## Essai correctif V0.2

Le notebook `notebooks/kaggle/generation/v0_2_0/Text2Image_EventLink_ZImage_Signature_V0_2.ipynb` applique un prompt manuel renforcé : exactement cinq personnages humains, aucun robot/androïde/mascotte/mannequin/autre personnage, aucun pseudo-code, aucune lettre ou aucun chiffre sur les écrans. Le seed est distinct (`20261233`) et le dossier de sortie est séparé pour préserver V0.1.

V0.2 évalue toujours le générateur uniquement. Son prompt a été modifié manuellement après observation de V0.1 ; il ne constitue pas une mesure de la qualité autonome du planificateur QLoRA ni une approbation factuelle.
