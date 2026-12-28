#!/usr/bin/env python3
"""Generate the Kaggle GPU smoke-test notebook for the v0.2.1 visual planner."""
from __future__ import annotations
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "notebooks/kaggle/inference/v0_1_0"
NOTEBOOK_NAME = "Text2Image_Visual_Planner_Inference_Kaggle_V0_1.ipynb"

def md(text):
    return {"cell_type": "markdown", "metadata": {}, "source": text.splitlines(keepends=True)}

def py(text):
    return {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": text.splitlines(keepends=True)}

cells = [
md("""# Text2Image — inférence GPU du visual planner v0.2.1

Objectif : exécuter le véritable adaptateur QLoRA v0.2.1 sur un GPU Kaggle T4, à travers le pipeline Python du dépôt.

Ce smoke test utilise trois fiches du jeu de développement (TI-OPP-001, TI-OPP-004 et TI-OPP-009). Il ne touche pas au holdout indépendant et ne réalise aucun entraînement.

Pour chaque opportunité, le notebook conserve la fiche source, l'entrée du planner, la sortie brute, le brief JSON validé, le prompt anglais et le manifeste d'exécution. Une erreur de structure est conservée et ne sera pas réparée silencieusement.

La validation structurelle n'est pas une validation factuelle. Les briefs doivent être relus avant toute génération d'image.
"""),
md("## 1. Préparer le dépôt et vérifier le runtime Kaggle"),
py("""import json
import subprocess
import sys
import time
import platform
from pathlib import Path
from datetime import datetime, timezone

import torch

print("Python:", sys.version)
print("Platform:", platform.platform())
print("PyTorch:", torch.__version__)
if not torch.cuda.is_available():
    raise RuntimeError("Ce notebook exige un GPU NVIDIA. Active l'accélérateur GPU Kaggle.")

gpu = torch.cuda.get_device_properties(0)
gpu_name = gpu.name
gpu_vram_gib = gpu.total_memory / (1024 ** 3)
compute_capability = torch.cuda.get_device_capability(0)
print("GPU:", gpu_name)
print(f"VRAM: {gpu_vram_gib:.2f} GiB")
print("Compute capability:", compute_capability)
if gpu_vram_gib < 8:
    raise RuntimeError(f"VRAM insuffisante : {gpu_vram_gib:.2f} GiB ; minimum requis 8 GiB.")
if compute_capability < (6, 0):
    raise RuntimeError(f"GPU non pris en charge par bitsandbytes 4-bit : {compute_capability}.")

REPO_DIR = Path("/kaggle/working/text2image")
if REPO_DIR.exists():
    raise FileExistsError(f"Le dossier existe déjà : {REPO_DIR}")
subprocess.run(
    ["git", "clone", "--depth", "1", "https://github.com/EgueRichnel2025/text2image.git", str(REPO_DIR)],
    check=True,
)
sys.path.insert(0, str(REPO_DIR / "src"))
print("Repository:", REPO_DIR)
print("Commit:", subprocess.check_output(["git", "-C", str(REPO_DIR), "rev-parse", "HEAD"], text=True).strip())
"""),
md("## 2. Installer les dépendances d'inférence — versions de l'entraînement"),
py("""# PyTorch CUDA est fourni par l'image Kaggle. On ne le réinstalle pas.
subprocess.run(
    [
        sys.executable, "-m", "pip", "install", "--quiet",
        "transformers==5.27.1",
        "peft==0.22.0",
        "accelerate==1.16.0",
        "bitsandbytes==0.51.0",
        "safetensors>=0.8.0",
    ],
    check=True,
)
import transformers
from importlib.metadata import version as package_version
print("Transformers:", transformers.__version__)
print("PEFT:", package_version("peft"))
print("Accelerate:", package_version("accelerate"))
print("bitsandbytes:", package_version("bitsandbytes"))
"""),
md("## 3. Charger les composants Text2Image"),
py("""from text2image.pipeline import load_opportunity_record, plan_opportunity, PipelineExecutionError
from text2image.planner.inference import load_visual_planner

DATASET_PATH = REPO_DIR / "data/benchmark/opportunities_pilot_v0.1.json"
ADAPTER_DIR = REPO_DIR / "models/visual_planner/v0.2.1/adapter"
TRAINING_REPORT_PATH = REPO_DIR / "models/visual_planner/v0.2.1/training_report.json"

for required in (DATASET_PATH, ADAPTER_DIR / "adapter_config.json", ADAPTER_DIR / "adapter_model.safetensors", TRAINING_REPORT_PATH):
    if not required.is_file() or required.stat().st_size == 0:
        raise FileNotFoundError(required)

training_report = json.loads(TRAINING_REPORT_PATH.read_text(encoding="utf-8"))
print("Dataset version:", training_report.get("dataset", {}).get("dataset_version"))
print("Adapter:", ADAPTER_DIR)
print("Adapter size MiB:", round((ADAPTER_DIR / "adapter_model.safetensors").stat().st_size / 1024**2, 2))
"""),
md("## 4. Charger Qwen3-1.7B et l'adaptateur QLoRA v0.2.1"),
py("""compute_dtype = torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
planner = load_visual_planner(
    ADAPTER_DIR,
    model_id="Qwen/Qwen3-1.7B",
    device_map="auto",
    require_cuda=True,
)
print("Planner loaded:", planner.model_id)
print("Device:", planner.device)
print("Dtype:", planner.compute_dtype)
print("Adapter path:", planner.adapter_dir)
"""),
md("""## 5. Exécuter trois fiches du jeu de développement

Fiches choisies pour couvrir trois types de contenus : bourse (001), concours d'innovation (004) et hackathon (009).

Aucune donnée du holdout n'est chargée. Chaque exécution utilise un dossier neuf. Les erreurs du modèle sont sauvegardées dans leurs artefacts afin de faciliter l'analyse.
"""),
py("""OPPORTUNITY_IDS = ["TI-OPP-001", "TI-OPP-004", "TI-OPP-009"]
OUTPUT_ROOT = Path("/kaggle/working/text2image_gpu_smoke_v0_1")
OUTPUT_ROOT.mkdir(parents=True, exist_ok=False)

run_results = []
for opportunity_id in OPPORTUNITY_IDS:
    source = load_opportunity_record(DATASET_PATH, opportunity_id)
    print(f"\\n===== {opportunity_id}: {source['title']} =====")
    started = time.perf_counter()
    try:
        result = plan_opportunity(
            source,
            planner,
            output_dir=OUTPUT_ROOT / "pipeline",
            max_new_tokens=1200,
            run_id=f"kaggle-smoke-{opportunity_id.lower()}",
        )
        row = {
            "opportunity_id": opportunity_id,
            "status": result.manifest["status"],
            "artifact_dir": str(result.artifact_dir),
            "elapsed_seconds": round(time.perf_counter() - started, 2),
            "generation_prompt_characters": len(result.visual_plan["generation_prompt"]),
            "factual_review_required": True,
        }
        print("Status:", row["status"])
        print("Prompt characters:", row["generation_prompt_characters"])
        print("Artifacts:", row["artifact_dir"])
    except PipelineExecutionError as exc:
        row = {
            "opportunity_id": opportunity_id,
            "status": "blocked",
            "error": str(exc),
            "artifact_dir": str(exc.artifact_dir),
            "elapsed_seconds": round(time.perf_counter() - started, 2),
        }
        print("BLOCKED:", exc)
    except Exception as exc:
        row = {
            "opportunity_id": opportunity_id,
            "status": "runtime_error",
            "error_type": type(exc).__name__,
            "error": str(exc),
            "elapsed_seconds": round(time.perf_counter() - started, 2),
        }
        print("RUNTIME ERROR:", type(exc).__name__, str(exc))
    run_results.append(row)

summary = {
    "project": "Text2Image",
    "experiment": "visual_planner_gpu_smoke_v0.1",
    "created_at_utc": datetime.now(timezone.utc).isoformat(),
    "repository_commit": subprocess.check_output(["git", "-C", str(REPO_DIR), "rev-parse", "HEAD"], text=True).strip(),
    "base_model": "Qwen/Qwen3-1.7B",
    "adapter_version": "0.2.1",
    "gpu": gpu_name,
    "gpu_vram_gib": round(gpu_vram_gib, 3),
    "torch_version": torch.__version__,
    "transformers_version": transformers.__version__,
    "training_performed": False,
    "holdout_loaded": False,
    "opportunities": run_results,
}
summary_path = OUTPUT_ROOT / "run_summary.json"
summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\\n", encoding="utf-8")
print("\\nSummary:", summary_path)
print(json.dumps(summary, ensure_ascii=False, indent=2))
"""),
md("""## 6. Résultat du smoke test

Le fichier run_summary.json et les dossiers d'artefacts seront disponibles dans les sorties du notebook Kaggle.

À examiner :
- le chargement du modèle sur le GPU ;
- les erreurs JSON éventuelles ;
- la pertinence de la scène et de la composition ;
- les faits ajoutés sans preuve et les incertitudes omises ;
- le prompt anglais obtenu.

Un statut ready_for_factual_review signifie uniquement que le schéma JSON est respecté. Il ne donne pas l'autorisation de générer ou publier l'image sans revue factuelle.
"""),
py("""# Libérer la VRAM après sauvegarde des résultats.
del planner
import gc
gc.collect()
torch.cuda.empty_cache()
print("Inference smoke test finished. Outputs:", OUTPUT_ROOT)
"""),
]

notebook = {
    "cells": cells,
    "metadata": {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python"},
    },
    "nbformat": 4,
    "nbformat_minor": 5,
}
OUT_DIR.mkdir(parents=True, exist_ok=True)
out_path = OUT_DIR / NOTEBOOK_NAME
if out_path.exists():
    raise FileExistsError(out_path)
out_path.write_text(json.dumps(notebook, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

metadata = {
    "id": "richnelegue/text2image-visual-planner-gpu-inference-v0-1",
    "title": "Text2Image Visual Planner GPU Inference v0.1",
    "code_file": NOTEBOOK_NAME,
    "language": "python",
    "kernel_type": "notebook",
    "is_private": "true",
    "enable_gpu": "true",
    "enable_tpu": "false",
    "enable_internet": "true",
    "machine_shape": "NvidiaTeslaT4",
    "dataset_sources": [],
    "competition_sources": [],
    "kernel_sources": [],
    "model_sources": [],
}
metadata_path = OUT_DIR / "kernel-metadata.json"
metadata_path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

loaded = json.loads(out_path.read_text(encoding="utf-8"))
for index, cell in enumerate(loaded["cells"]):
    if cell["cell_type"] == "code":
        compile("".join(cell["source"]), f"{NOTEBOOK_NAME}:cell{index}", "exec")
print(f"Created {out_path}")
print(f"Created {metadata_path}")
print(f"Cells: {len(cells)}; code cells: {sum(c['cell_type'] == 'code' for c in cells)}")
