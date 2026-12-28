# Configurations

- models/: the model base, adapter path, quantization, LoRA and run metadata for the trained planner.
- generation/: image generator defaults and rendering parameters.
- pipeline/: EventLink-specific language, visual style, aspect ratio and factuality policy.

The JSON files are configuration references for reproducibility. Model weights live under models/visual_planner; downloaded base-model weights are not committed.
