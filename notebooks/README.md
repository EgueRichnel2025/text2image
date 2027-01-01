# Notebooks

- colab/training/: training history and v0.2.1 Colab notebook.
- colab/evaluation/: independent holdout inference (inputs only).
- colab/inference/: strict-prompt inference experiment.
- colab/generation/: EventLink opportunity poster generation with Z-Image-Turbo (Google Colab, v0.3, low-RAM profile: Unsloth 4-bit Diffusers checkpoint, one PyTorch runtime only, model-level CPU offload, RAM/VRAM/storage preflight).
- colab/validation/: Z-Image-Turbo visual validation.
- kaggle/training/v0_2_1/: saved Kaggle training notebook and its current richnelegue dataset/kernel metadata.
- kaggle/benchmark/, kaggle/generation/ and kaggle/validation/: benchmark, image-generation and opportunity-specific experiments.
- archive/: superseded notebook snapshots and legacy Kaggle metadata retained for traceability.

The metadata under kaggle/training/v0_2_1/ belongs to the current richnelegue account and v0.2.1 run. Legacy metadata for notebooks historically published under other owners is kept under archive/kaggle/legacy_metadata/ and must not be used as current deployment configuration. Update the owner and dataset source identifiers before publishing a future Kaggle kernel.

The independent holdout notebook uploads only the input JSON. Its reviewer reference is stored separately and must not be attached to the model notebook.
