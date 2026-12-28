# Inférence du visual planner v0.2.1

## Pré-requis
- Python 3.10+.
- GPU NVIDIA CUDA compatible ; l'inférence QLoRA 4-bit ne s'exécute pas sur CPU dans cette implémentation.
- Dépendances : installer le groupe optionnel planner-training du pyproject.
- Base model Qwen/Qwen3-1.7B téléchargeable depuis Hugging Face.
- Adaptateur local models/visual_planner/v0.2.1/adapter/.

## Exemple Python

~~~python
from text2image.planner.inference import load_visual_planner

runtime = load_visual_planner(
    "models/visual_planner/v0.2.1/adapter",
)

plan = runtime.generate_plan(
    "Fiche EventLink vérifiée : ...",
    max_new_tokens=1200,
)
print(plan["visual_brief"])
print(plan["generation_prompt"])
~~~

generate_raw est disponible pour les évaluations qui doivent conserver une sortie brute même si elle est mal formée. generate_plan applique le contrat de schéma et lève une erreur si le résultat n'est pas conforme.

## Prompt et reproductibilité
Le prompt système original_v0.2 est centralisé dans text2image.planner.prompts.SYSTEM_PROMPT_V0_2. Il correspond au prompt de référence utilisé pendant l'expérience v0.2.1.

## Limites
La validation intégrée est structurelle uniquement. Elle ne prouve pas la fidélité aux faits de la fiche. Une revue factuelle doit comparer séparément la sortie au contenu source ; le corrigé du holdout ne doit pas être fourni au modèle.
