# Baseline GPU training-matched — Text2Image v0.4

## Motivation

The system prompts `grounded_coherence_v0.3` and `grounded_coherence_v0.3.1` caused structural regressions on the trained QLoRA adapter. Version 0.3 made `factual_basis`/`color_palette` the wrong JSON types and occasionally generated French prompts. Version 0.3.1 produced malformed schema layouts (`rendering_constraints` as a list, `aspect_ratio` at the root), missing required fields, and truncated JSON on all three test opportunities.

Version 0.4 restores `original_v0.2`, the prompt version used with the v0.2.1 adapter and the version that produced structurally valid plans in the earlier semantic-validation run. The planner-input builder is also restored to its proven v0.2 wording. The current semantic validator remains enabled to block unsupported gender attributes, logo conflicts, composition contradictions, lighting issues, French generation prompts, and readable-text conflicts.

## Configuration

- Notebook: `notebooks/kaggle/inference/v0_4_0/` (private Kaggle kernel `habiregue/text2image-visual-planner-gpu-inference-v0-4`).
- GPU: NVIDIA Tesla T4.
- Base model: `Qwen/Qwen3-1.7B`.
- Adapter: existing QLoRA v0.2.1 (immutable; no training).
- Prompt version: `original_v0.2`.
- Development opportunities: TI-OPP-001, TI-OPP-004, TI-OPP-009.
- Holdout: not loaded.
- Automatic archive: `/kaggle/working/text2image_gpu_training_matched_v0_2_artifacts.zip`.

## Reproduction

```bash
python3 scripts/notebooks/create_kaggle_inference_notebook_v0_4.py
kaggle kernels push -p notebooks/kaggle/inference/v0_4_0
```

Use the exact version number returned by Kaggle to inspect status, logs and output files. The notebook records the active system-prompt version and SHA-256.

## Success criteria

1. All three outputs pass the structural JSON contract.
2. Semantic validation runs and preserves detailed blocking issues/warnings.
3. The final ZIP contains raw outputs, candidates, manifests and `run_summary.json`; ZIP integrity passes.
4. No image is generated or published automatically. Every accepted plan still requires a human factual review and approval record.

This three-example development check is a regression baseline, not an independent evaluation. The five-example holdout remains isolated for a later, separately versioned evaluation.
