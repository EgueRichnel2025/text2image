# Python package

- planner/: visual-planner output schema, versioned system prompt, and CUDA/QLoRA inference wrapper.
- generation/: reserved package boundary for image-generation integration; CLI currently lives in scripts/generation/.
- composition/: deterministic image compositing and versioned historical implementations.
- evaluation/: reserved package boundary for factual/visual evaluation components.
- pipeline/: reserved boundary for end-to-end orchestration.

Only the planner contract and inference runtime are currently implemented as reusable package services. The empty component packages are intentional boundaries, not claims of completed orchestration.
