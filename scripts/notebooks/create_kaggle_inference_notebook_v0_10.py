#!/usr/bin/env python3
"""Generate the semantic-recovery GPU notebook using system prompt v0.7."""
from __future__ import annotations
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "notebooks/kaggle/inference/v0_10_0"
NOTEBOOK_NAME = "Text2Image_Visual_Planner_Inference_Kaggle_V0_10.ipynb"

def md(text):
    return {"cell_type": "markdown", "metadata": {}, "source": text.splitlines(keepends=True)}

def py(text):
    return {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": text.splitlines(keepends=True)}

cells = [
md("""# Text2Image — évaluation GPU de la récupération sémantique v0.10

Objectif : exécuter le véritable adaptateur QLoRA v0.2.1 sur un GPU Kaggle T4, à travers le pipeline Python du dépôt.

Cette expérience teste `grounded_coherence_v0.7` avec Qwen3-1.7B et l'adaptateur QLoRA v0.2.1 inchangé. Le pipeline dispose de deux passes de réparation sémantique ciblées, chacune suivie de la validation structurelle complète et de tous les contrôles sémantiques. Il récupère uniquement les objets JSON dont le contenu est conservé : fermeture de délimiteurs finaux manquants si le préfixe est autrement un JSON valide, puis normalisation sans perte d'une palette fournie comme liste de chaînes vers la chaîne exigée par le contrat. Toute autre erreur de type reste bloquante. Les sorties brutes, réparations, normalisations et rapports sont archivés. Aucun entraînement ni accès au holdout.

Pour chaque opportunité, le notebook conserve la fiche source, l'entrée du planner, la sortie brute, le candidat JSON, le rapport de validation sémantique, le plan accepté éventuel, le prompt anglais et le manifeste d'exécution. Il crée automatiquement une archive ZIP vérifiée à la fin du run.

Ce run est une expérience d'inférence avec un prompt système modifié et un adaptateur inchangé ; il ne prouve pas que le nouvel appariement est supérieur. La comparaison porte sur trois fiches de développement, pas sur le holdout. La validation sémantique reste déterministe et partielle : elle bloque les incohérences et certains signaux de faits non ancrés, mais ne constitue pas une preuve de vérité ni une revue factuelle humaine.
"""),
md("## 1. Préparer le dépôt et vérifier le runtime Kaggle"),
py("""import json
import hashlib
import subprocess
import sys
import time
import platform
from pathlib import Path
from datetime import datetime, timezone
from zipfile import ZipFile, ZIP_DEFLATED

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
# Transformers 5.27.1 exige huggingface-hub >=2.4.0,<3.0.
# Pillow >=10.0.1 satisfait Transformers (vision) et <13 évite le conflit Gradio.
subprocess.run(
    [
        sys.executable, "-m", "pip", "install", "--quiet",
        "transformers==5.27.1",
        "huggingface-hub>=2.4.0,<3.0",
        "pillow>=10.0.1,<13.0",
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
from text2image.planner.prompts import ACTIVE_SYSTEM_PROMPT, ACTIVE_SYSTEM_PROMPT_VERSION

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
OUTPUT_ROOT = Path("/kaggle/working/text2image_semantic_recovery_v0_10")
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
            max_new_tokens=1600,
            max_repair_attempts=2,
            max_semantic_repair_attempts=2,
            run_id=f"kaggle-semantic-recovery-v0-7-{opportunity_id.lower()}",
        )
        row = {
            "opportunity_id": opportunity_id,
            "status": result.manifest["status"],
            "artifact_dir": str(result.artifact_dir),
            "elapsed_seconds": round(time.perf_counter() - started, 2),
            "generation_prompt_characters": len(result.visual_plan["generation_prompt"]),
            "factual_review_required": True,
            "semantic_recovery": result.manifest.get("semantic_recovery"),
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
    "experiment": "visual_planner_semantic_recovery_v0.10",
    "planner_system_prompt_version": ACTIVE_SYSTEM_PROMPT_VERSION,
    "planner_system_prompt_sha256": hashlib.sha256(ACTIVE_SYSTEM_PROMPT.encode("utf-8")).hexdigest(),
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
    "max_semantic_repair_attempts": 2,
    "opportunities": run_results,
}
summary_path = OUTPUT_ROOT / "run_summary.json"
summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\\n", encoding="utf-8")
print("\\nSummary:", summary_path)
print(json.dumps(summary, ensure_ascii=False, indent=2))
"""),
md("""## 6. Résultats de l’évaluation sémantique v0.10

Le résumé, les dossiers d'artefacts et l'archive automatique sont publiés dans les sorties du notebook Kaggle.

À examiner :
- la conformité des trois plans au contrat JSON d'origine ;
- les erreurs sémantiques et les éventuelles corrections automatiques ;
- la cohérence de la composition, des rôles et de l'éclairage ;
- les faits ajoutés sans preuve et les incertitudes omises ;
- le prompt anglais obtenu.

Un statut `ready_for_factual_review` signifie seulement que le contrat structurel et les règles sémantiques configurées sont passés. Les règles sémantiques restent partielles et heuristiques : ce statut ne certifie pas la vérité des faits et n'autorise aucune génération d'image sans revue factuelle humaine.
"""),
py("""# Libérer la VRAM après sauvegarde des résultats.
del planner
import gc
gc.collect()
torch.cuda.empty_cache()
print("Semantic recovery v0.10 evaluation finished. Outputs:", OUTPUT_ROOT)
"""),
py("""# Créer automatiquement une archive vérifiée pour récupération depuis Kaggle.
summary_path = OUTPUT_ROOT / "run_summary.json"
if not summary_path.is_file():
    raise FileNotFoundError(summary_path)
run_summary = json.loads(summary_path.read_text(encoding="utf-8"))

file_manifest = []
for path in sorted(p for p in OUTPUT_ROOT.rglob("*") if p.is_file()):
    file_manifest.append({
        "path": str(path.relative_to(OUTPUT_ROOT)),
        "size_bytes": path.stat().st_size,
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
    })
recovery_manifest = {
    "project": "Text2Image",
    "experiment": run_summary.get("experiment"),
    "repository_commit": run_summary.get("repository_commit"),
    "planner_system_prompt_version": run_summary.get("planner_system_prompt_version"),
    "created_at_utc": datetime.now(timezone.utc).isoformat(),
    "files": file_manifest,
}
(OUTPUT_ROOT / "recovery_manifest.json").write_text(
    json.dumps(recovery_manifest, ensure_ascii=False, indent=2) + "\\n",
    encoding="utf-8",
)

ARCHIVE_PATH = Path("/kaggle/working/text2image_semantic_recovery_v0_10_artifacts.zip")
ARCHIVE_PATH.unlink(missing_ok=True)
with ZipFile(ARCHIVE_PATH, "w", ZIP_DEFLATED, compresslevel=6) as archive:
    for path in sorted(p for p in OUTPUT_ROOT.rglob("*") if p.is_file()):
        archive.write(path, arcname=Path(OUTPUT_ROOT.name) / path.relative_to(OUTPUT_ROOT))
with ZipFile(ARCHIVE_PATH) as archive:
    corrupted = archive.testzip()
    archive_files = archive.namelist()
if corrupted:
    raise RuntimeError(f"Archive integrity error: {corrupted}")
print("TEXT2IMAGE SEMANTIC RECOVERY ARCHIVE READY")
print("ARCHIVE:", ARCHIVE_PATH)
print("SIZE_MB:", round(ARCHIVE_PATH.stat().st_size / 1024**2, 3))
print("FILES:", len(archive_files))
print("SHA256:", hashlib.sha256(ARCHIVE_PATH.read_bytes()).hexdigest())
print("INTEGRITY: OK")
print("OPPORTUNITIES:", [(x.get("opportunity_id"), x.get("status")) for x in run_summary.get("opportunities", [])])
"""),
]

# Stable cell IDs avoid Kaggle/nbformat warnings and future validation errors.
for cell_index, cell in enumerate(cells):
    cell["id"] = f"text2image-v010-{cell_index:02d}"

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
    "id": "habiregue/text2image-visual-planner-semantic-recovery-v0-10",
    "title": "Text2Image Visual Planner Semantic Recovery V0-10",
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
