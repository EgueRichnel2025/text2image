# Revue visuelle — Z-Image-Turbo sur Hugging Face

Date : 28 décembre 2026
Source : démonstration officielle Hugging Face Tongyi-MAI/Z-Image-Turbo.
Opportunité de test : TI-OPP-005 — Continental Youth AI Challenge 2026–2027.

## Images archivées

| Version | Fichier | Dimensions | Verdict |
|---|---|---:|---|
| V1 | outputs/visual_validation_huggingface/TI-OPP-005_hf_v1_photorealistic.png | 1280 × 720 | PARTIAL — image cohérente, mais rendu photographique au lieu de l'illustration 3D demandée. |
| V2 | outputs/visual_validation_huggingface/TI-OPP-005_hf_v2_stylized_3d.png | 1280 × 720 | PASS visuel — personnages 3D stylisés, scène unique, collaboration lisible, visualisation IA abstraite, aucun texte/logo factuel gênant. |

## Décision

La V2 valide que Z-Image-Turbo peut respecter la direction artistique 3D lorsqu'elle est explicitement décrite dans le prompt. Elle est retenue comme référence visuelle provisoire pour le style 3D éditorial de Text2Image.

## Limite essentielle

Les deux images ont été générées à partir de prompts rédigés/ajustés manuellement sur Hugging Face. Elles valident le rendu du générateur dans ces conditions, mais ne valident pas la fidélité du planificateur QLoRA, qui doit encore fournir de manière fiable un brief et un prompt équivalents sans correction humaine.

Les paramètres et empreintes des images sont consignés dans outputs/visual_validation_huggingface/visual_review_metadata.json.
