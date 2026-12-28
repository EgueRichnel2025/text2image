# Visual planner adapter — v0.2.1

## Provenance
- Base model: Qwen/Qwen3-1.7B.
- Method: QLoRA NF4 4-bit + PEFT LoRA.
- Training dataset: 0.2.1-candidate, 20 source opportunities and 40 supervised examples.
- Training device: Kaggle Tesla T4.
- Eight epochs completed.
- Best validation loss: 1.345904678106308, reached at epoch 7.
- The adapter is the best validation checkpoint, not the epoch-8 final weights.

## Contents
adapter/ contains the PEFT adapter, tokenizer and chat template. The base model is not included and must be downloaded separately. Use the matching run_config.json and inspect training_report.json before reproducing inference.

## Limitations
The internal format diagnostic was 4/4 after adaptation versus 0/4 for baseline, but it has only four examples and reuses TI-OPP-005/TI-OPP-020, which were involved in prompt development. This is not an independent factual-accuracy evaluation and does not demonstrate generalization. Run the five-source holdout workflow with inputs only; do not expose reviewer references to the model.
