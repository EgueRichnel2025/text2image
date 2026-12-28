# Python package

- planner/: visual-planner output schema, versioned system prompt, and CUDA/QLoRA inference wrapper.
- generation/: reserved package boundary for the Z-Image-Turbo integration; the existing runnable CLI lives in scripts/generation/.
- composition/: deterministic image compositing and versioned historical implementations.
- evaluation/: reserved package boundary for factual/visual evaluation components.
- pipeline/: source ingestion, planner inference, structural/semantic validation, prompt artifacts, and hash-bound factual-review approval records.

The planner never approves its own facts. A reviewer can record an approval or rejection; approval is bound to SHA-256 fingerprints of the source, visual plan and generation prompts. The production Z-Image-Turbo CLI verifies this record before generation and updates the pipeline manifest after a successful render.
