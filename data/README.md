# Data inventory

## Existing Visual Planner data

- visual_planning_pairs_pilot_v0.2.1_candidate.json and its ZIP archive are the immutable source used for adapter v0.2.1 training.
- visual_planning_pairs_pilot_v0.2.2_candidate.json and its ZIP archive are a semantic-cleanup candidate. It has not been used for training.
- These are text-to-visual-plan examples, not image-caption examples. Do not pass them to an image-diffusion LoRA trainer.

## EventLink visual datasets

The project distinguishes two separate corpora. See docs/data/VISUAL_DATASETS_EVENTLINK_V0.2.md for the agreed policy.

- Dataset A — Visual Artworks: clean campaign artwork and image-caption data for image-diffusion LoRA. Schema: data/manifests/image_generator_dataset_v0.1.schema.json.
- Dataset B — Complete Posters: full promotional posters for layout research, Poster Composer benchmarking and only separately authorized layout-model training. Schema: data/manifests/poster_layout_reference_v0.1.schema.json.

The first candidate-screening report is docs/data/CANDIDATE_REVIEW_BATCH_001_2027-01-02.md; its machine-readable register is data/manifests/visual_dataset_candidates_batch_001_v0.1.json. Five LOC JPEG candidate renditions are stored outside Git in the private workspace; none is approved for training. Dataset B pending manifest records are in data/poster_layout/manifests/candidates_batch_001.jsonl.

## Image storage

Image binaries and permission evidence stay outside Git in the private workspace eventlink_visual_datasets/. Git stores policies, schemas and non-sensitive metadata only. No candidate is approved by default.

## Benchmark data

benchmark/ contains earlier visual briefs, prompt revisions, controlled visual test cases and independent holdouts. The holdout input and evaluator reference remain separated.
