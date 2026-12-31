#!/usr/bin/env python3
"""Create the pinned Kaggle GPU notebook for EventLink opportunity posters."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
NOTEBOOK_DIR = ROOT / "notebooks/kaggle/generation/v0_3_0"
NOTEBOOK_NAME = "Text2Image_EventLink_Opportunity_Poster_Kaggle_V0_3.ipynb"
EXPECTED_COMMIT = "078ce117cdead6ff9f55d49fef279b8bc0b3fc4f"


def markdown(source: str) -> dict:
    return {
        "cell_type": "markdown",
        "metadata": {},
        "source": source.splitlines(keepends=True),
    }


def code(source: str) -> dict:
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": source.splitlines(keepends=True),
    }


def notebook() -> dict:
    cells = [
        markdown(
            """# Text2Image — EventLink Opportunity Poster V0.3

**Objectif :** produire une véritable affiche promotionnelle EventLink 16:9 à partir d'une fiche source, avec un fond photoréaliste Z-Image-Turbo sans texte, puis composer le texte exact et l'icône carrée officielle par Pillow.

**Fiche de développement :** `TI-OPP-009` (hackathon). Cette exécution est une prévisualisation de recherche ; elle ne valide ni les faits de la fiche ni la qualité finale et n'autorise aucune publication.

**Modèle :** `Tongyi-MAI/Z-Image-Turbo`, sans entraînement, sans changement de poids, 1024×576, 9 étapes du pipeline (8 forwards DiT), guidance 0.0. La T4 doit d'abord passer un test CUDA réel BF16 (matmul, LayerNorm et attention) ; si l'émulation ne passe pas, le script choisit FP32. FP16 est interdit sur cette architecture pour cette baseline. Le déchargement séquentiel limite la VRAM. Toute image noire ou quasi uniforme est rejetée avant composition. L'adaptateur QLoRA n'est pas utilisé.
"""
        ),
        code(
            f"""import gc
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

# Must be configured before the first CUDA allocator initialization.
os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")
import torch

print("Python:", sys.version)
print("PyTorch:", torch.__version__)
if not torch.cuda.is_available():
    raise RuntimeError("Un GPU CUDA est obligatoire pour Z-Image-Turbo.")

gpu = torch.cuda.get_device_properties(0)
gpu_name = gpu.name
gpu_vram_gib = gpu.total_memory / (1024 ** 3)
print("GPU:", gpu_name)
print(f"VRAM: {{gpu_vram_gib:.2f}} GiB")
if gpu_vram_gib < 14.0:
    raise RuntimeError(f"GPU insuffisant : {{gpu_vram_gib:.2f}} GiB ; 14 GiB minimum requis.")

# Kaggle limite /kaggle/working à 20 GiB persistants. Z-Image-Turbo pèse
# environ 32.9 GB : ses poids et caches doivent rester sur le scratch éphémère.
SCRATCH_ROOT = Path("/kaggle/tmp/text2image_v0_3")
SCRATCH_ROOT.mkdir(parents=True, exist_ok=True)
HF_CACHE_ROOT = SCRATCH_ROOT / "huggingface"
HF_HUB_CACHE = HF_CACHE_ROOT / "hub"
HF_XET_CACHE = HF_CACHE_ROOT / "xet"
HF_ASSETS_CACHE = HF_CACHE_ROOT / "assets"
for cache_dir in (HF_HUB_CACHE, HF_XET_CACHE, HF_ASSETS_CACHE):
    cache_dir.mkdir(parents=True, exist_ok=True)
os.environ["HF_HOME"] = str(HF_CACHE_ROOT)
os.environ["HF_HUB_CACHE"] = str(HF_HUB_CACHE)
os.environ["HUGGINGFACE_HUB_CACHE"] = str(HF_HUB_CACHE)
os.environ["HF_XET_CACHE"] = str(HF_XET_CACHE)
os.environ["HF_ASSETS_CACHE"] = str(HF_ASSETS_CACHE)
os.environ["TRANSFORMERS_CACHE"] = str(HF_HUB_CACHE)
os.environ["XDG_CACHE_HOME"] = str(SCRATCH_ROOT / "xdg-cache")
os.environ["TMPDIR"] = str(SCRATCH_ROOT / "tmp")
Path(os.environ["XDG_CACHE_HOME"]).mkdir(parents=True, exist_ok=True)
Path(os.environ["TMPDIR"]).mkdir(parents=True, exist_ok=True)
os.environ["PIP_NO_CACHE_DIR"] = "1"

scratch_free_gib = shutil.disk_usage(SCRATCH_ROOT).free / (1024 ** 3)
working_free_gib = shutil.disk_usage("/kaggle/working").free / (1024 ** 3)
print(f"Espace scratch /kaggle/tmp : {{scratch_free_gib:.2f}} GiB")
print(f"Espace persistant /kaggle/working : {{working_free_gib:.2f}} GiB")
if scratch_free_gib < 36.0:
    raise RuntimeError(
        f"Scratch Kaggle insuffisant : {{scratch_free_gib:.2f}} GiB libres ; "
        "36 GiB minimum requis pour les poids Z-Image-Turbo et la marge de téléchargement."
    )
if working_free_gib < 2.0:
    raise RuntimeError(
        f"Espace persistant Kaggle insuffisant : {{working_free_gib:.2f}} GiB libres ; "
        "2 GiB minimum requis pour le dépôt, les aperçus et l'archive finale."
    )
print("Cache du modèle Hugging Face :", os.environ["HF_HUB_CACHE"])

REPO_DIR = Path("/kaggle/working/text2image")
REPO_URL = "https://github.com/EgueRichnel2025/text2image.git"
EXPECTED_COMMIT = "{EXPECTED_COMMIT}"
if not REPO_DIR.exists():
    subprocess.run(["git", "clone", "--no-checkout", REPO_URL, str(REPO_DIR)], check=True)
elif not (REPO_DIR / ".git").is_dir():
    raise RuntimeError(f"{{REPO_DIR}} existe sans dépôt Git ; aucun fichier ne sera supprimé.")

current_commit = subprocess.check_output(
    ["git", "-C", str(REPO_DIR), "rev-parse", "HEAD"], text=True
).strip()
if current_commit != EXPECTED_COMMIT:
    subprocess.run(
        ["git", "-C", str(REPO_DIR), "fetch", "--depth", "1", "origin", EXPECTED_COMMIT],
        check=True,
    )
    subprocess.run(
        ["git", "-C", str(REPO_DIR), "checkout", "--detach", "FETCH_HEAD"],
        check=True,
    )
repo_commit = subprocess.check_output(
    ["git", "-C", str(REPO_DIR), "rev-parse", "HEAD"], text=True
).strip()
if repo_commit != EXPECTED_COMMIT:
    raise RuntimeError(f"Commit dépôt inattendu : {{repo_commit}}")
print("Text2Image repository commit:", repo_commit)

# Kaggle images may contain no system fonts. Validate/install all four scalable
# Unicode styles before model downloads or any poster composition is attempted.
font_preflight = subprocess.run(
    [sys.executable, str(REPO_DIR / "scripts/environment/ensure_poster_fonts.py")],
    cwd=REPO_DIR,
    check=True,
    capture_output=True,
    text=True,
)
print(font_preflight.stdout)
sys.path.insert(0, str(REPO_DIR / "src"))
"""
        ),
        markdown(
            """## 1. Dépendances et révision du modèle

On conserve le PyTorch CUDA fourni par Kaggle. Avant de télécharger les poids, le générateur vérifie les vraies opérations CUDA BF16 (multiplication matricielle, LayerNorm et scaled-dot-product attention), et pas seulement la création d'un tenseur BF16. BF16 n'est retenu que si ces opérations s'exécutent et restent finies ; sinon le script utilise FP32. FP16 est proscrit pour Z-Image sur cette T4, car il peut provoquer des latents NaN et des images entièrement noires. Le déchargement séquentiel garde seulement les couches nécessaires sur le GPU. L'image doit franchir des contrôles de pixels avant composition. Une révision Hugging Face exacte est épinglée au run.
"""
        ),
        code(
            """# Ne pas réinstaller torch : l'image Kaggle fournit la version CUDA.
subprocess.run(
    [
        sys.executable, "-m", "pip", "install", "--quiet",
        "git+https://github.com/huggingface/diffusers",
        "transformers", "accelerate", "safetensors", "sentencepiece", "huggingface_hub",
    ],
    check=True,
)
import diffusers
import transformers
import accelerate
from huggingface_hub import model_info

MODEL_ID = "Tongyi-MAI/Z-Image-Turbo"
MODEL_REVISION = model_info(MODEL_ID).sha
print("diffusers:", diffusers.__version__)
print("transformers:", transformers.__version__)
print("accelerate:", accelerate.__version__)
print("Pinned model revision:", MODEL_REVISION)
"""
        ),
        markdown(
            """## 2. Charger la fiche et préparer le gabarit de composition

Le gabarit sert à lier le prompt artistique à la fiche et au moteur de composition. Toutes les informations structurées et la description source restent visibles dans le sidecar. La date de début unique est volontairement omise car la description mentionne deux sessions distinctes.
"""
        ),
        code(
            """from PIL import Image, ImageStat
from text2image.composition.opportunity_poster import render_opportunity_poster

OPPORTUNITY_ID = "TI-OPP-009"
SOURCE_FILE = REPO_DIR / "data/benchmark/opportunities_pilot_v0.1.json"
records = json.loads(SOURCE_FILE.read_text(encoding="utf-8"))
selected = [record for record in records if record.get("opportunity_id") == OPPORTUNITY_ID]
if len(selected) != 1:
    raise RuntimeError(f"Une seule fiche {OPPORTUNITY_ID} était attendue ; obtenu : {len(selected)}")
source_record = selected[0]

RUN_ROOT = Path("/kaggle/working/text2image_eventlink_opportunity_poster_v0_3")
if RUN_ROOT.exists():
    raise FileExistsError(f"{{RUN_ROOT}} existe déjà. Aucun résultat ne sera remplacé.")
PREVIEW_DIR = RUN_ROOT / "layout_preview"
ARTWORK_DIR = RUN_ROOT / "artwork"
POSTER_DIR = RUN_ROOT / "final_poster"
for directory in (PREVIEW_DIR, ARTWORK_DIR, POSTER_DIR):
    directory.mkdir(parents=True, exist_ok=False)

preview_path = PREVIEW_DIR / f"{{OPPORTUNITY_ID}}_layout_preview.png"
preview_metadata = render_opportunity_poster(
    source_record,
    preview_path,
    preview_only=True,
    overwrite=False,
)
preview_metadata_path = preview_path.with_suffix(".json")
prompt_path = preview_path.with_suffix(".artwork_prompt.txt")
if preview_metadata["status"] != "preview_not_approved":
    raise RuntimeError("Le gabarit doit rester non approuvé.")
source_record_sha256 = preview_metadata.get("source_record_sha256")
if not isinstance(source_record_sha256, str) or len(source_record_sha256) != 64:
    raise RuntimeError("Empreinte source invalide.")
print("Opportunity:", OPPORTUNITY_ID)
print("Preview:", preview_path)
print("Artwork prompt:", prompt_path)
print("Prompt SHA256:", preview_metadata["artwork_prompt_sha256"])
print("Omitted structured fields:", preview_metadata["omitted_source_fields"])
"""
        ),
        markdown(
            """## 3. Générer le fond sans texte avec Z-Image-Turbo

Le modèle ne reçoit aucune consigne de dessiner un poster, un logo, une date ou une typographie. Il produit uniquement une image de fond. Le texte final sera superposé par Pillow après génération.
"""
        ),
        code(
            """artwork_path = ARTWORK_DIR / f"{{OPPORTUNITY_ID}}_artwork.png"
command = [
    sys.executable,
    str(REPO_DIR / "scripts/generation/generate_poster_artwork_zimage.py"),
    "--poster-metadata", str(preview_metadata_path),
    "--prompt-file", str(prompt_path),
    "--output", str(artwork_path),
    "--width", "1024",
    "--height", "576",
    "--seed", "20261239",
    "--revision", MODEL_REVISION,
]
print("RUN:", " ".join(command))
started = time.perf_counter()
subprocess.run(command, cwd=REPO_DIR, check=True)
print(f"Z-Image-Turbo wall time: {{time.perf_counter() - started:.1f}} seconds")
artwork_metadata_path = artwork_path.with_suffix(".json")
if not artwork_path.is_file() or not artwork_metadata_path.is_file():
    raise FileNotFoundError("L'image Z-Image ou son sidecar manque.")
artwork_metadata = json.loads(artwork_metadata_path.read_text(encoding="utf-8"))
artwork_sha256 = hashlib.sha256(artwork_path.read_bytes()).hexdigest()
if artwork_sha256 != artwork_metadata.get("output_sha256"):
    raise RuntimeError("L'empreinte de l'image générée ne correspond pas au sidecar.")
if artwork_metadata.get("model_revision") != MODEL_REVISION:
    raise RuntimeError("La révision Z-Image exécutée ne correspond pas à la révision épinglée.")
print("Artwork SHA256:", artwork_sha256)
print("Generation:", {{key: artwork_metadata.get(key) for key in ["model_id", "model_revision", "seed", "width", "height", "num_inference_steps", "dtype", "cpu_offload_mode", "image_quality_gate", "gpu_name", "peak_gpu_memory_gib", "elapsed_seconds"]}})
"""
        ),
        markdown(
            """## 4. Composer l'affiche finale

Le compositeur relit la fiche source, vérifie le sidecar du visuel (ID de l'opportunité, hash source, hash du prompt, hash PNG), ajoute les textes avec des polices réelles et appose la véritable icône carrée EventLink comme signature. Toute discordance arrête la composition.
"""
        ),
        code(
            """final_poster_path = POSTER_DIR / f"{{OPPORTUNITY_ID}}_eventlink_poster.png"
final_metadata = render_opportunity_poster(
    source_record,
    final_poster_path,
    preview_only=True,
    artwork_path=artwork_path,
    overwrite=False,
)
final_metadata_path = final_poster_path.with_suffix(".json")
if not final_metadata["artwork_provenance_verified"]:
    raise RuntimeError("La provenance de l'image de fond n'a pas été vérifiée.")
if final_metadata["source_record_sha256"] != preview_metadata["source_record_sha256"]:
    raise RuntimeError("Le poster final ne correspond pas à la fiche initiale.")
if final_metadata["artwork_prompt_sha256"] != preview_metadata["artwork_prompt_sha256"]:
    raise RuntimeError("Le prompt artistique a changé entre le gabarit et le poster final.")
if final_metadata["brand_asset"]["sha256"] != preview_metadata["brand_asset"]["sha256"]:
    raise RuntimeError("La signature EventLink utilisée a changé.")
if final_metadata["status"] != "preview_not_approved":
    raise RuntimeError("Le poster final doit rester un aperçu non approuvé.")
print("Final poster:", final_poster_path)
print("Final poster SHA256:", final_metadata["output_sha256"])
print("Artwork provenance verified:", final_metadata["artwork_provenance_verified"])
"""
        ),
        markdown(
            """## 5. Contrôles, archive et revue visuelle

Les contrôles ci-dessous vérifient les dimensions, les empreintes, la cohérence des métadonnées, l'absence de remplacement d'artefacts et la présence des fichiers. Ils ne remplacent pas une inspection humaine : il faut regarder si le visuel est pertinent, s'il contient du pseudo-texte ou un détail inventé, et si le texte reste lisible.
"""
        ),
        code(
            """def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

with Image.open(artwork_path) as artwork_image:
    artwork_image.load()
    if artwork_image.size != (1024, 576):
        raise RuntimeError(f"Dimensions artwork inattendues : {{artwork_image.size}}")
    artwork_rgb = artwork_image.convert("RGB")
    artwork_ranges = [high - low for low, high in artwork_rgb.getextrema()]
    artwork_stddev = ImageStat.Stat(artwork_rgb).stddev
    if max(artwork_ranges, default=0) < 8 or sum(artwork_stddev) / 3 < 2.0:
        raise RuntimeError(
            f"Le fond généré est noir ou quasi uniforme : ranges={{artwork_ranges}}, "
            f"stddev={{artwork_stddev}}"
        )
with Image.open(final_poster_path) as poster_image:
    poster_image.load()
    if poster_image.size != (1600, 900):
        raise RuntimeError(f"Dimensions poster inattendues : {{poster_image.size}}")

poster_sidecar = json.loads(final_metadata_path.read_text(encoding="utf-8"))
if poster_sidecar["output_sha256"] != sha256_file(final_poster_path):
    raise RuntimeError("SHA256 du poster invalide.")
if poster_sidecar["artwork_sha256"] != sha256_file(artwork_path):
    raise RuntimeError("Le poster final ne référence pas le PNG artwork exact.")
if poster_sidecar["brand_asset"]["sha256"] != "f2d9bb74629dc0465172e96f7f7af15d1765c3d911bd8f2d01fc8809362a3b21":
    raise RuntimeError("L'empreinte de l'icône carrée EventLink n'est pas celle de l'asset approuvé.")
if poster_sidecar["title_truncated"] or poster_sidecar["description_truncated_with_ellipsis"]:
    raise RuntimeError("Le titre ou la description a été tronqué.")
if poster_sidecar["detail_values_truncated_with_ellipsis"]:
    raise RuntimeError("Un détail factuel a été tronqué.")
font_path = Path(poster_sidecar["typography"]["font_file"])
if not font_path.is_file() or poster_sidecar["typography"]["bitmap_fallback_allowed"]:
    raise RuntimeError("La police scalable Unicode du poster est absente ou non conforme.")
if poster_sidecar["typography"]["unicode_glyph_validation"] != "passed":
    raise RuntimeError("Le contrôle des glyphes Unicode n'a pas été validé.")

run_record = {{
    "schema_version": "1.0",
    "status": "preview_not_approved",
    "publication_allowed": False,
    "human_visual_review": "required_not_performed",
    "human_factual_review": "required_not_performed",
    "opportunity_id": OPPORTUNITY_ID,
    "repository_commit": repo_commit,
    "model_id": artwork_metadata["model_id"],
    "model_revision": MODEL_REVISION,
    "cpu_offload_mode": artwork_metadata["cpu_offload_mode"],
    "dtype": artwork_metadata["dtype"],
    "image_quality_gate": artwork_metadata["image_quality_gate"],
    "artwork_channel_ranges": artwork_ranges,
    "artwork_channel_stddev": [round(value, 3) for value in artwork_stddev],
    "typography": poster_sidecar["typography"],
    "seed": artwork_metadata["seed"],
    "gpu_name": gpu_name,
    "gpu_vram_gib": round(gpu_vram_gib, 3),
    "generation_seconds": artwork_metadata["elapsed_seconds"],
    "source_record_sha256": preview_metadata["source_record_sha256"],
    "artwork_prompt_sha256": preview_metadata["artwork_prompt_sha256"],
    "artwork_sha256": artwork_sha256,
    "poster_sha256": final_metadata["output_sha256"],
    "brand_asset_sha256": final_metadata["brand_asset"]["sha256"],
    "created_at_utc": datetime.now(timezone.utc).isoformat(),
}}
(RUN_ROOT / "run_metadata.json").write_text(
    json.dumps(run_record, ensure_ascii=False, indent=2) + "\\n", encoding="utf-8"
)
"""
        ),
        code(
            """archive_path = Path("/kaggle/working/text2image_eventlink_opportunity_poster_v0_3.zip")
if archive_path.exists():
    raise FileExistsError(f"{{archive_path}} existe déjà ; aucun fichier ne sera remplacé.")
with ZipFile(archive_path, "w", ZIP_DEFLATED, compresslevel=6) as archive:
    for path in sorted(RUN_ROOT.rglob("*")):
        if path.is_file():
            archive.write(path, arcname=path.relative_to(RUN_ROOT.parent))
with ZipFile(archive_path) as archive:
    bad_member = archive.testzip()
    if bad_member is not None:
        raise RuntimeError(f"Archive ZIP corrompue : {{bad_member}}")
    archive_members = archive.namelist()
archive_sha256 = sha256_file(archive_path)
if archive_path.stat().st_size == 0:
    raise RuntimeError("L'archive ZIP est vide.")
print("ARCHIVE:", archive_path)
print("ARCHIVE BYTES:", archive_path.stat().st_size)
print("ARCHIVE SHA256:", archive_sha256)
print("ARCHIVE MEMBERS:")
for member in archive_members:
    print(" -", member)

from IPython.display import display, FileLink, Markdown

display(Markdown("### Fond Z-Image-Turbo sans texte"))
display(Image.open(artwork_path))
display(Markdown("### Affiche EventLink composée"))
display(Image.open(final_poster_path))
display(Markdown("### Archive de récupération"))
display(FileLink(archive_path.name, result_html_prefix="Archive ZIP : "))
"""
        ),
    ]
    for index, cell in enumerate(cells):
        if cell["cell_type"] == "code":
            source = "".join(cell["source"])
            source = source.replace("{{", "{").replace("}}", "}")
            cell["source"] = source.splitlines(keepends=True)
        cell["id"] = f"poster-v03-{index:02d}"
    return {
        "cells": cells,
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3",
            },
            "language_info": {"name": "python", "version": "3.10.0"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }


def main() -> None:
    NOTEBOOK_DIR.mkdir(parents=True, exist_ok=True)
    notebook_path = NOTEBOOK_DIR / NOTEBOOK_NAME
    metadata_path = NOTEBOOK_DIR / "kernel-metadata.json"
    notebook_path.write_text(
        json.dumps(notebook(), ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8",
    )
    metadata = {
        "id": "habiregue/text2image-eventlink-opportunity-poster-v0-3",
        "title": "Text2Image EventLink Opportunity Poster V0 3",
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
    metadata_path.write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(notebook_path)
    print(metadata_path)
    print(f"cells={len(notebook()['cells'])}")


if __name__ == "__main__":
    main()
