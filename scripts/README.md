# Scripts

- data/: reproducible builders for the v0.2.1 training candidate and independent holdout.
- notebooks/: source generators for Colab training and independent holdout notebooks.
- generation/: command-line Z-Image-Turbo image generation.
- validate_project.py: local integrity check for the candidate dataset, model report, SafeTensors adapter and holdout separation.

All repository-side scripts resolve the project root relative to their own file path. They do not depend on the previous /home/richnel/Text2Image location.

The generation CLI requires a supported CUDA GPU. The planner inference package is in src/text2image/planner/inference.py.
