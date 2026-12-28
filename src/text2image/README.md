# Python package

- planner/: visual-planner output schema, versioned system prompt, and CUDA/QLoRA inference wrapper.
- generation/: reserved package boundary for the Z-Image-Turbo integration; the existing runnable CLI lives in scripts/generation/.
- composition/: deterministic image compositing and versioned historical implementations.
- evaluation/: reserved package boundary for factual/visual evaluation components.
- pipeline/: source ingestion, planner inference, structural/semantic validation, prompt artifacts, and hash-bound factual-review approval records.

The planner never approves its own facts. A reviewer can record an approval or rejection; approval is bound to SHA-256 fingerprints of the source, visual plan and generation prompts. The production Z-Image-Turbo CLI verifies this record before generation and updates the pipeline manifest after a successful render.


The active visual-planner system prompt is `original_v0.2`, matching the adapter v0.2.1 training contract. Experimental prompts v0.3 and v0.3.1 remain in the registry for reproducibility but are not active following structural regressions on T4.


The active visual-planner system prompt is `original_v0.2`, matching the adapter v0.2.1 training contract. Experimental prompts v0.3 and v0.3.1 remain registered for reproducibility but are not active following structural regressions on T4.
