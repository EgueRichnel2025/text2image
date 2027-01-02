# Dataset B — Complete Posters

Complete promotional posters for design research, layout annotation, Poster Composer benchmarking and (only where specifically permitted) possible future layout-model training.

- Keep the entire poster intact, including its original typography and marks, only when the applicable rights allow the selected use.
- Annotate layout principles, visual hierarchy, reading order, spacing, colour and typography characteristics. Do not copy a third party's poster text, logo or brand into EventLink outputs.
- An approval for internal visual reference or layout analysis does not imply permission for AI training.
- This dataset must never be passed to the image diffusion LoRA trainer used for Dataset A.
- Store original poster files and permission evidence outside Git. This folder contains instructions only.

Policy: docs/data/VISUAL_DATASETS_EVENTLINK_V0.2.md
Schema: data/manifests/poster_layout_reference_v0.1.schema.json
Template: data/manifests/poster_layout_reference_v0.1.template.json

First candidate batch: pending records are stored in manifests/candidates_batch_001.jsonl. Five image renditions are in the private workspace only; this repository does not contain the binary assets. All remain pending rights review.
