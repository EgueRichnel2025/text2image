# Data inventory

## Existing Visual Planner data

- visual_planning_pairs_pilot_v0.2.1_candidate.json and its ZIP archive are the immutable source used for adapter v0.2.1 training.
- visual_planning_pairs_pilot_v0.2.2_candidate.json and its ZIP archive are a semantic-cleanup candidate. It has not been used for training.
- These are text-to-visual-plan examples, not image-caption examples. Do not pass them to an image-diffusion LoRA trainer.

## EventLink visual datasets

The project now distinguishes two separate corpora. See docs/data/VISUAL_DATASETS_EVENTLINK_V0.2.md for the agreed policy.
Free source candidates and their limitations are documented in docs/data/IMAGE_SOURCE_CANDIDATES_V0.1.md. These are discovery leads only; no image is approved without its own rights review.

### Dataset A — Visual Artworks
- Purpose: image-caption data for fine-tuning the image diffusion generator.
- Schema: data/manifests/image_generator_dataset_v0.1.schema.json
- Starter record: data/manifests/image_generator_dataset_v0.1.template.json
- Private workspace: data/image_generator/README.md

### Dataset B — Complete Posters
- Purpose: complete-poster references for layout analysis, Poster Composer benchmarking and, only with specific permission, possible future layout-model training.
- This corpus is never used as direct training data for the Dataset A diffusion LoRA.
- Schema: data/manifests/poster_layout_reference_v0.1.schema.json
- Starter record: data/manifests/poster_layout_reference_v0.1.template.json
- Private workspace: data/poster_layout/README.md

Image binaries and permission evidence stay outside Git in a private workspace. Git stores policies, schemas and non-sensitive metadata only. No source image is approved by default.

## Benchmark data
benchmark/ contains earlier visual briefs, prompt revisions, controlled visual test cases and independent holdouts. The holdout input and evaluator reference remain separated.
