# Scripts

- data/: reproducible builders for the v0.2.1 training candidate and independent holdout.
- notebooks/: source generators for Colab training and independent holdout notebooks.
- pipeline/plan_opportunity.py: run the Qwen visual planner for one EventLink opportunity and persist source, raw output, validated plan and Z-Image prompt artifacts.
- pipeline/record_factual_review.py: record a human approval/rejection bound to source, plan and prompt SHA-256 fingerprints.
- generation/: command-line Z-Image-Turbo image generation; production pipeline runs use `--approved-artifact-dir` and require a valid factual-review record.
- validate_project.py: local integrity check for the candidate dataset, model report, SafeTensors adapter and holdout separation.

All repository-side scripts resolve the project root relative to their own file path. They do not depend on the previous /home/richnel/Text2Image location.

The planner pipeline and Z-Image-Turbo generation both require a supported CUDA GPU for real model inference. Unit tests use a fake planner and do not download weights.

- notebooks/create_kaggle_inference_notebook_v0_1.py: deterministically generate the private Kaggle GPU smoke-test notebook and metadata.

For the production route, do not use the research `--opportunity-id` / `--all` generation mode. First run the planner, review its source-grounded artifacts, record the decision with `pipeline/record_factual_review.py`, then generate from the approved artifact directory.
