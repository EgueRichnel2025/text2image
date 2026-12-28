# Independent holdout v0.1

Five external opportunities, separate from the 20 training sources.

- inputs/: the only file set that may be supplied to model inference.
- reviewer_reference/: expected facts, allowed content and forbidden claims; evaluator-only.
- archive/: original combined archive retained for provenance. Do not upload it to a model notebook because it contains both inputs and the reviewer reference.

After inspecting predictions, this holdout becomes a development set. A future final test must use fresh opportunities.
