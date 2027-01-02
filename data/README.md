# Data inventory

## Canonical sources
benchmark/opportunities_pilot_v0.1.json contains the source opportunity records used by the pilot. The Markdown rendering and opportunity template sit alongside it.

## Training data

- `visual_planning_pairs_pilot_v0.2.1_candidate.json` and its ZIP archive are the immutable source used for adapter v0.2.1 training.
- `visual_planning_pairs_pilot_v0.2.2_candidate.json` and its ZIP archive are a semantic-cleanup candidate derived from v0.2.1. It preserves the same 40 example IDs but corrects unsupported gendering, palette/light separation, and one repeated phrase.
- `benchmark/reports/AUDIT_DATASET_V0.2.2_CANDIDATE_2026-12-28.md` records the changes and limits.

Do not overwrite historical data or adapters. v0.2.2 has not been used for training; a human annotation review and a separate training decision remain required.

## Image generator dataset

The image-generation training corpus is a **separate dataset** from the Visual Planner's text-to-brief pairs. Its curation policy is in `docs/data/IMAGE_GENERATOR_DATASET_V0.1.md`; the manifest schema and starter record are in `data/manifests/image_generator_dataset_v0.1.schema.json` and `data/manifests/image_generator_dataset_v0.1.template.json`.

No approved image-caption training corpus exists yet. Existing files in `data/training/` belong to the Visual Planner and must not be passed to an image-diffusion LoRA trainer. The image generator dataset is maintained outside Git for source-image rights and storage control; Git stores only the schema, policy and audit-ready metadata.

## Benchmark data
benchmark/ contains earlier visual briefs and prompt revisions, controlled visual test cases and the independent holdout. The holdout input and reviewer reference are deliberately stored in separate subdirectories.

## Holdout leakage rule
Only files under benchmark/holdout/v0.1/inputs/ may be supplied to the model. Files under reviewer_reference/ are evaluator-only and must remain inaccessible to training/inference notebooks until raw predictions have been saved.
