# Python package

- planner/: visual-planner output schema, versioned system prompt, and CUDA/QLoRA inference wrapper.
- generation/: reserved package boundary for the Z-Image-Turbo integration; the existing runnable CLI lives in scripts/generation/.
- composition/: deterministic image compositing and versioned historical implementations.
- evaluation/: reserved package boundary for factual/visual evaluation components.
- pipeline/: implemented first orchestration slice for source ingestion, planner inference, structural validation and prompt artifacts.

The pipeline does not claim factual approval or image generation. Factual review remains pending, and Z-Image-Turbo is currently invoked through its separate CLI after review.
