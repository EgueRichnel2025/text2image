# Kaggle inference notebooks

## GPU smoke test v0.1

Location: `v0_1_0/`

Kernel URL: https://www.kaggle.com/code/richnelegue/text2image-visual-planner-gpu-inference-v0-1

The notebook runs the repository's first executable planning pipeline on three development records (scholarship, innovation challenge, hackathon), using the Qwen3-1.7B base model and the v0.2.1 QLoRA adapter.

- Accelerator: NVIDIA Tesla T4.
- Internet: enabled to clone the public repository and download Qwen3.
- Training: disabled; this is inference only.
- Holdout: not loaded.
- Output: raw generation, validated plan, prompt file and manifests under `/kaggle/working/text2image_gpu_smoke_v0_1/`.

The notebook is private. Do not change its visibility without reviewing the adapter and dataset publication policy.

### Submit and inspect

From the repository root:

```bash
kaggle kernels push -p notebooks/kaggle/inference/v0_1_0
kaggle kernels status richnelegue/text2image-visual-planner-gpu-inference-v0-1
kaggle kernels output richnelegue/text2image-visual-planner-gpu-inference-v0-1 -p outputs/kaggle/inference-v0_1 --force
```

The generator is `scripts/notebooks/create_kaggle_inference_notebook_v0_1.py`. It regenerates the notebook and metadata deterministically and refuses to overwrite existing generated files.
