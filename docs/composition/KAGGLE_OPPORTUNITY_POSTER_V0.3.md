# Kaggle GPU run — EventLink opportunity poster v0.3

## Objective

Run one complete `TI-OPP-009` poster-preview pipeline on a Kaggle Tesla T4:

1. Clone Text2Image at the exact inference-fix commit `078ce117cdead6ff9f55d49fef279b8bc0b3fc4f` (based on the merged poster compositor and Kaggle scratch-cache fix).
2. Load the pilot source record and compose a layout-only preview to bind the source, artwork prompt and official application icon.
3. Generate one text-free 1024×576 background with `Tongyi-MAI/Z-Image-Turbo`.
4. Validate the generated-artwork sidecar and compose the final 1600×900 poster with exact source copy and the verified EventLink application-icon signature.
5. Validate file hashes and dimensions, then create a ZIP archive for review.

The QLoRA planner is not invoked. No training or weight modification takes place.

## Kaggle kernel

- Slug: `habiregue/text2image-eventlink-opportunity-poster-v0-3`
- Notebook: `notebooks/kaggle/generation/v0_3_0/Text2Image_EventLink_Opportunity_Poster_Kaggle_V0_3.ipynb`
- Metadata: `notebooks/kaggle/generation/v0_3_0/kernel-metadata.json`
- GPU: Tesla T4; minimum detected VRAM: 14 GiB
- Precision on T4: BF16 only after a real CUDA probe (matmul, LayerNorm and scaled-dot-product attention) returns finite values; FP32 fallback when the BF16 kernel probe fails. FP16 is disabled for this baseline because Z-Image can overflow and produce all-black outputs on Turing/Volta devices.
- Inference memory strategy: sequential, layer-level CPU offload; slower than model-level offload but avoids keeping the full transformer on the 14.56 GiB GPU
- Output sanity gate: reject a generated PNG with near-zero channel range/variance before writing the image sidecar; compositor independently rejects degenerate or black source artwork
- Typography: run `scripts/environment/ensure_poster_fonts.py` before model download; detect system/fontconfig/Matplotlib fonts, otherwise install `fonts-lato` and `fonts-dejavu-core`, then verify regular, bold, italic and bold-italic variants. Never fall back to Pillow's tiny bitmap font.
- Internet: enabled (GitHub, Diffusers, Hugging Face model)
- Model revision: resolved once through Hugging Face and recorded in every run artifact
- Model weights/cache: `/kaggle/tmp/text2image_v0_3/huggingface` (ephemeral scratch, not the 20 GiB persistent `/kaggle/working` area)
- Preflight: checks at least 36 GiB scratch space for the ~32.9 GB model download and at least 2 GiB persistent working space for the repository and final artifacts
- CUDA allocator: `expandable_segments:True` (configured before importing PyTorch)
- Seed: `20261239`

## Numerical and visual rejection gates

The earlier T4 run in the downloaded ZIP produced a fully black 1024×576 PNG (all three channel extrema were `(0, 0)`, standard deviation `0.0`). This was traced to our FP16 choice: the official Z-Image issue tracker documents FP16 overflow/NaN latents on Turing/Volta GPUs. The corrected runner therefore uses BF16 when PyTorch reports it available, otherwise FP32; it never silently chooses FP16.

A generated image must pass a non-degenerate RGB range/variance check before its sidecar is written. The poster compositor repeats the check, so black or flat external artwork cannot enter the final poster. The notebook now runs a font preflight before model download and before the layout preview. It searches system, fontconfig and Matplotlib font directories; if no complete family is available, it installs Lato and DejaVu Sans from the OS package repositories and rechecks all four styles. The compositor records the actual font file and prohibits Pillow's bitmap fallback.


## Publish and execute

From the repository root:

```bash
kaggle kernels push -p notebooks/kaggle/generation/v0_3_0 --no-run
kaggle kernels push -p notebooks/kaggle/generation/v0_3_0
```

The first command publishes without starting a GPU job; the second launches the run.

## Expected output

Kaggle writes `/kaggle/working/text2image_eventlink_opportunity_poster_v0_3.zip`, containing:

- layout-only poster preview PNG, metadata sidecar and `.artwork_prompt.txt`;
- raw Z-Image-Turbo artwork PNG and sidecar;
- final EventLink poster PNG and sidecar;
- `run_metadata.json` recording model, commit, GPU, source, prompt, artwork, poster and brand hashes.

Download the archive with:

```bash
kaggle kernels output \\
  habiregue/text2image-eventlink-opportunity-poster-v0-3 \\
  -p ~/Téléchargements/text2image-poster-v0_3 --force
```

## Review gate

The output remains `preview_not_approved` and `publication_allowed=false`. A successful GPU run does not approve the source facts or the visual. Review the artwork for relevance, invented physical details, pseudo-text, composition and crop; review the full poster copy and legibility; then separately verify the underlying opportunity facts. Do not publish directly from this notebook.
