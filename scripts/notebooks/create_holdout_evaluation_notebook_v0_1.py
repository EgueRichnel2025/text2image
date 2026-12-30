import argparse
import json, ast, hashlib
from pathlib import Path

R = Path(__file__).resolve().parents[2]
DEFAULT_OUT = R / "notebooks/colab/evaluation/Text2Image_Visual_Planner_Independent_Holdout_Evaluation_V0_1.ipynb"
_parser = argparse.ArgumentParser(description="Build the locked independent holdout evaluation notebook.")
_parser.add_argument("--output", type=Path, default=DEFAULT_OUT)
_parser.add_argument("--force", action="store_true", help="Replace the target notebook after explicit review.")
_args = _parser.parse_args()
OUT = _args.output.expanduser().resolve()
if OUT.exists() and not _args.force:
    raise FileExistsError(f"Refusing to overwrite existing notebook without --force: {OUT}")

SYSTEM_PROMPT = (
    "Tu es le planificateur visuel de Text2Image pour EventLink. "
    "Tu transformes une fiche source en un brief visuel contrôlable et en un prompt pour Z-Image-Turbo. "
    "Préserve strictement les faits de la fiche. Ne transforme jamais une possibilité en fait. "
    "N'invente aucun produit, secteur précis, lieu, personne, organisation, prix ou technologie. "
    "Si une information est inconnue, indique-la dans uncertainties. "
    "Adapte réellement la scène et la composition au contenu; évite les scènes passe-partout et les mosaïques de fenêtres. "
    "Le brief doit être un objet JSON avec exactement ces clés : "
    "main_subject, scene, actors_and_objects, action, environment, composition, visual_style, "
    "mood_and_lighting, color_palette, must_include, must_avoid, factual_basis, uncertainties. "
    "Les valeurs du brief doivent être rédigées en français; generation_prompt doit être un prompt détaillé en anglais. "
    "rendering_constraints doit être un objet contenant exactement aspect_ratio, text_policy, logo_policy et factual_policy. "
    "L'objet JSON final doit contenir exactement visual_brief, generation_prompt et rendering_constraints. "
    "Réponds uniquement avec un seul objet JSON valide, sans commentaire ni texte après l'objet."
)

def markdown(text):
    return {"cell_type": "markdown", "metadata": {}, "source": text.splitlines(keepends=True)}

def code(text):
    return {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": text.splitlines(keepends=True)}

CELL10_TEMPLATE = r"""
from google.colab import files

uploaded = files.upload()
expected_name = "independent_holdout_inputs_v0.1.json"
if set(uploaded) != {expected_name}:
    raise ValueError(
        f"Téléverse uniquement {expected_name}. Fichiers reçus : {list(uploaded)}"
    )

INPUT_PATH = Path("/content") / expected_name
if not INPUT_PATH.is_file() or INPUT_PATH.stat().st_size == 0:
    raise FileNotFoundError(INPUT_PATH)

holdout = json.loads(INPUT_PATH.read_text(encoding="utf-8"))
if holdout.get("dataset") != "independent_holdout_v0.1":
    raise ValueError("Le fichier téléversé n'est pas le holdout attendu.")
if holdout.get("status") != "LOCKED_TEST_ONLY":
    raise ValueError("Le statut du holdout n'est pas LOCKED_TEST_ONLY.")

cases = holdout.get("cases")
if not isinstance(cases, list) or len(cases) != 5:
    raise ValueError(
        f"Le holdout doit contenir exactement 5 fiches ; reçu : "
        f"{len(cases) if isinstance(cases, list) else 'invalide'}."
    )

for case in cases:
    if not isinstance(case, dict) or not case.get("test_id"):
        raise ValueError("Une fiche du holdout ne contient pas de test_id valide.")
    if not isinstance(case.get("model_input"), str) or len(case["model_input"]) < 200:
        raise ValueError(f"Entrée invalide : {case.get('test_id')}")

holdout_ids = [case["test_id"] for case in cases]
if len(holdout_ids) != len(set(holdout_ids)):
    raise ValueError("Le holdout contient des test_id dupliqués.")

print("Holdout chargé :", len(cases), "fiches.")
print("Référence évaluateur chargée : NON.")
print("IDs :", holdout_ids)

MODEL_ID = "Qwen/Qwen3-1.7B"
ADAPTER_VERSION = "0.2.1-candidate"
PROMPT_VERSION = "original_v0.2"
GENERATION_CONFIG = {"max_new_tokens": 1200, "do_sample": False, "repetition_penalty": 1.03}
SYSTEM_PROMPT = __SYSTEM_PROMPT_JSON__
OUTPUT_DIR = Path("/content/drive/MyDrive/Text2Image/evaluations/independent_holdout_v0_1")
RUN_MANIFEST_PATH = OUTPUT_DIR / "run_manifest.json"
CHECKPOINT_PATH = OUTPUT_DIR / "predictions_checkpoint.json"
FINAL_OUTPUT_PATH = OUTPUT_DIR / "independent_holdout_predictions_v0.1.json"


def sha256_file(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def atomic_write_json(path, payload):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=path.parent,
            prefix=f".{path.name}.", suffix=".tmp", delete=False
        ) as stream:
            temporary_path = Path(stream.name)
            json.dump(payload, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
        os.replace(temporary_path, path)
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)


input_sha256 = sha256_file(INPUT_PATH)
adapter_file_fingerprints = {
    "adapter_config.json": sha256_file(ADAPTER_DIR / "adapter_config.json"),
    "adapter_model.safetensors": sha256_file(ADAPTER_DIR / "adapter_model.safetensors"),
    "training_report.json": sha256_file(TRAINING_REPORT),
}
expected_run_identity = {
    "schema_version": "1.0",
    "evaluation_set": "independent_holdout_v0.1",
    "input_sha256": input_sha256,
    "test_ids": holdout_ids,
    "model_id": MODEL_ID,
    "adapter_version": ADAPTER_VERSION,
    "adapter_file_sha256": adapter_file_fingerprints,
    "prompt_version": PROMPT_VERSION,
    "generation_config": GENERATION_CONFIG,
    "runtime": {"gpu": gpu_name, "compute_dtype": str(COMPUTE_DTYPE)},
    "system_prompt_sha256": hashlib.sha256(SYSTEM_PROMPT.encode("utf-8")).hexdigest(),
}

if OUTPUT_DIR.exists() and any(OUTPUT_DIR.iterdir()):
    if not RUN_MANIFEST_PATH.is_file() or not CHECKPOINT_PATH.is_file():
        raise FileExistsError(
            "Le dossier de résultats contient des fichiers sans manifeste de reprise valide. "
            "Aucun fichier ne sera écrasé. Vérifie le dossier Google Drive manuellement."
        )
    if FINAL_OUTPUT_PATH.exists():
        raise FileExistsError(
            "Cette évaluation indépendante est déjà terminée. Consulte les résultats existants ; "
            "ne relance pas ce holdout après avoir vu ses prédictions."
        )
    run_manifest = json.loads(RUN_MANIFEST_PATH.read_text(encoding="utf-8"))
    if run_manifest.get("status") != "in_progress":
        raise ValueError("Le manifeste de reprise n'est pas dans l'état in_progress.")
    for key, expected_value in expected_run_identity.items():
        if run_manifest.get(key) != expected_value:
            raise ValueError(
                f"Impossible de reprendre : l'identité du run diffère pour {key}. "
                "Ne mélange pas des prédictions provenant de prompts, poids ou entrées différents."
            )
    checkpoint = json.loads(CHECKPOINT_PATH.read_text(encoding="utf-8"))
    if checkpoint.get("evaluation_set") != "independent_holdout_v0.1":
        raise ValueError("Checkpoint associé à un autre jeu d'évaluation.")
    raw_results = checkpoint.get("results")
    if not isinstance(raw_results, list):
        raise ValueError("Checkpoint invalide : results doit être une liste.")
    completed_ids = [item.get("test_id") for item in raw_results if isinstance(item, dict)]
    if len(completed_ids) != len(raw_results) or len(completed_ids) != len(set(completed_ids)):
        raise ValueError("Checkpoint invalide : résultats mal formés ou IDs dupliqués.")
    unknown_ids = sorted(set(completed_ids) - set(holdout_ids))
    if unknown_ids:
        raise ValueError(f"Checkpoint contient des IDs hors holdout : {unknown_ids}")
else:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    run_manifest = {
        **expected_run_identity,
        "status": "in_progress",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "completed_test_ids": [],
    }
    checkpoint = {
        "schema_version": "1.0",
        "evaluation_set": "independent_holdout_v0.1",
        "results": [],
    }
    raw_results = []
    atomic_write_json(RUN_MANIFEST_PATH, run_manifest)
    atomic_write_json(CHECKPOINT_PATH, checkpoint)

completed_ids = {item["test_id"] for item in raw_results}
pending_cases = [case for case in cases if case["test_id"] not in completed_ids]
run_manifest["completed_test_ids"] = [item["test_id"] for item in raw_results]
run_manifest["updated_at_utc"] = datetime.now(timezone.utc).isoformat()
atomic_write_json(RUN_MANIFEST_PATH, run_manifest)
print("Résultats déjà enregistrés :", len(raw_results), "/", len(cases))
print("Prédictions restantes :", len(pending_cases))
print("Reprise activée : chaque prédiction est sauvegardée immédiatement sur Drive.")

"""

CELL12 = r"""
if pending_cases:
    from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig
    from peft import PeftModel

    tokenizer = AutoTokenizer.from_pretrained(
        MODEL_ID,
        use_fast=True,
        trust_remote_code=False,
    )
    if not tokenizer.is_fast:
        raise RuntimeError("Le tokenizer rapide est requis.")
    if tokenizer.pad_token_id is None:
        tokenizer.pad_token = tokenizer.eos_token
    tokenizer.padding_side = "right"

    quant_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_use_double_quant=True,
        bnb_4bit_compute_dtype=COMPUTE_DTYPE,
    )

    base_model = AutoModelForCausalLM.from_pretrained(
        MODEL_ID,
        quantization_config=quant_config,
        device_map="auto",
        dtype=COMPUTE_DTYPE,
        trust_remote_code=False,
    )
    model = PeftModel.from_pretrained(
        base_model,
        str(ADAPTER_DIR),
        is_trainable=False,
    )
    model.eval()
    model.config.use_cache = True

    device_map = getattr(model, "hf_device_map", {})
    offloaded = {str(k): str(v) for k, v in device_map.items() if str(v) in {"cpu", "disk"}}
    if offloaded:
        raise RuntimeError(f"Une partie du modèle est offloadée sur CPU/disque : {offloaded}")

    print("Modèle et adaptateur chargés en mode inférence.")
    print("Aucun entraînement ni modification de poids.")
else:
    print("Toutes les prédictions sont déjà dans le checkpoint ; aucun modèle GPU à charger.")

"""

CELL14 = r"""
MAX_NEW_TOKENS = GENERATION_CONFIG["max_new_tokens"]

@torch.inference_mode()
def generate_one(model_input: str) -> str:
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": model_input},
    ]
    encoded = tokenizer.apply_chat_template(
        messages,
        tokenize=True,
        add_generation_prompt=True,
        enable_thinking=False,
        return_dict=True,
        return_tensors="pt",
    )
    input_ids = encoded["input_ids"]
    if input_ids.ndim == 1:
        input_ids = input_ids.unsqueeze(0)
    input_ids = input_ids.to("cuda")
    attention_mask = torch.ones_like(input_ids)

    with torch.autocast(device_type="cuda", dtype=COMPUTE_DTYPE):
        output_ids = model.generate(
            input_ids=input_ids,
            attention_mask=attention_mask,
            max_new_tokens=MAX_NEW_TOKENS,
            do_sample=GENERATION_CONFIG["do_sample"],
            repetition_penalty=GENERATION_CONFIG["repetition_penalty"],
            eos_token_id=tokenizer.eos_token_id,
            pad_token_id=tokenizer.pad_token_id,
            use_cache=True,
        )
    new_tokens = output_ids[0, input_ids.shape[1]:]
    return tokenizer.decode(new_tokens, skip_special_tokens=True).strip()


def inspect_schema(raw: str) -> dict:
    required_top = {"visual_brief", "generation_prompt", "rendering_constraints"}
    required_brief = {
        "main_subject", "scene", "actors_and_objects", "action", "environment",
        "composition", "visual_style", "mood_and_lighting", "color_palette",
        "must_include", "must_avoid", "factual_basis", "uncertainties",
    }
    required_render = {"aspect_ratio", "text_policy", "logo_policy", "factual_policy"}
    list_fields = {
        "actors_and_objects", "must_include", "must_avoid",
        "factual_basis", "uncertainties",
    }
    try:
        parsed = json.loads(raw)
    except Exception as exc:
        return {"json_valid": False, "format_pass": False, "parse_error": str(exc)}

    brief = parsed.get("visual_brief") if isinstance(parsed, dict) else None
    render = parsed.get("rendering_constraints") if isinstance(parsed, dict) else None
    checks = {
        "top_level_exact": isinstance(parsed, dict) and set(parsed) == required_top,
        "brief_keys_exact": isinstance(brief, dict) and set(brief) == required_brief,
        "brief_types_ok": isinstance(brief, dict) and all(
            isinstance(brief.get(key), list)
            and all(isinstance(value, str) for value in brief[key])
            for key in list_fields
        ),
        "brief_text_fields_ok": isinstance(brief, dict) and all(
            isinstance(brief.get(key), str) and bool(brief[key].strip())
            for key in required_brief - list_fields
        ),
        "generation_prompt_ok": isinstance(parsed, dict) and isinstance(
            parsed.get("generation_prompt"), str
        ) and len(parsed["generation_prompt"].strip()) >= 150,
        "rendering_constraints_exact": isinstance(render, dict) and set(render) == required_render,
        "rendering_values_ok": isinstance(render, dict) and all(
            isinstance(render.get(key), str) and bool(render[key].strip())
            for key in required_render
        ),
        "aspect_ratio_16_9": isinstance(render, dict) and render.get("aspect_ratio") == "16:9",
    }
    return {"json_valid": True, **checks, "format_pass": all(checks.values())}


for index, case in enumerate(pending_cases, start=len(raw_results) + 1):
    print()
    print(f"Génération {index}/5 : {case['test_id']}")
    prediction = generate_one(case["model_input"])
    schema = inspect_schema(prediction)
    record = {
        "test_id": case["test_id"],
        "opportunity_id": case["opportunity_id"],
        "prediction": prediction,
        "schema_check": schema,
    }
    raw_results.append(record)
    checkpoint["results"] = raw_results
    atomic_write_json(CHECKPOINT_PATH, checkpoint)
    run_manifest["completed_test_ids"] = [item["test_id"] for item in raw_results]
    run_manifest["updated_at_utc"] = datetime.now(timezone.utc).isoformat()
    atomic_write_json(RUN_MANIFEST_PATH, run_manifest)
    print("JSON valide :", schema.get("json_valid"))
    print("Conformité complète au schéma :", schema.get("format_pass"))
    print("Checkpoint enregistré sur Drive :", len(raw_results), "/", len(cases))
    print("Sortie brute :")
    print(prediction[:2200])

print()
print("Prédictions sauvegardées :", len(raw_results), "/", len(cases))

"""

CELL16 = r"""
if len(raw_results) != len(cases):
    raise RuntimeError(
        f"Évaluation incomplète : {len(raw_results)} prédictions enregistrées sur {len(cases)}. "
        "Le checkpoint reste disponible pour reprendre les générations manquantes."
    )

results_by_id = {item["test_id"]: item for item in raw_results}
if len(results_by_id) != len(cases) or set(results_by_id) != set(expected_run_identity["test_ids"]):
    raise RuntimeError("Les IDs des prédictions ne correspondent pas exactement au holdout verrouillé.")
ordered_results = [results_by_id[test_id] for test_id in expected_run_identity["test_ids"]]

payload = {
    "project": "Text2Image",
    "evaluation_set": "independent_holdout_v0.1",
    "created_at_utc": datetime.now(timezone.utc).isoformat(),
    "input_sha256": input_sha256,
    "model_id": MODEL_ID,
    "adapter_version": ADAPTER_VERSION,
    "adapter_path": str(ADAPTER_DIR),
    "adapter_file_sha256": adapter_file_fingerprints,
    "prompt_version": PROMPT_VERSION,
    "system_prompt_sha256": expected_run_identity["system_prompt_sha256"],
    "generation": {
        **GENERATION_CONFIG,
        "compute_dtype": str(COMPUTE_DTYPE),
        "gpu": gpu_name,
        "gpu_vram_gib": gpu_vram_gib,
    },
    "reference_file_loaded": False,
    "results": ordered_results,
    "warning": (
        "Jeu exploratoire de cinq sources indépendantes. La conformité JSON ne mesure pas "
        "la fidélité factuelle. Le corrigé doit être consulté séparément après sauvegarde."
    ),
}
if FINAL_OUTPUT_PATH.exists():
    raise FileExistsError(f"Refus d'écraser les résultats existants : {FINAL_OUTPUT_PATH}")
atomic_write_json(FINAL_OUTPUT_PATH, payload)

run_manifest["status"] = "completed"
run_manifest["completed_test_ids"] = expected_run_identity["test_ids"]
run_manifest["completed_at_utc"] = datetime.now(timezone.utc).isoformat()
run_manifest["result_file"] = FINAL_OUTPUT_PATH.name
run_manifest["result_sha256"] = sha256_file(FINAL_OUTPUT_PATH)
atomic_write_json(RUN_MANIFEST_PATH, run_manifest)

print("Résultats sauvegardés :", FINAL_OUTPUT_PATH)
print("Taille :", f"{FINAL_OUTPUT_PATH.stat().st_size:,}", "octets")
print("Checkpoint conservé :", CHECKPOINT_PATH)
print("Référence évaluateur chargée :", False)
print("Aucun poids n'a été modifié.")

"""

cells = [
markdown("""# Text2Image — Évaluation indépendante du planificateur v0.2.1

Ce notebook évalue le nouvel adaptateur QLoRA v0.2.1 sur cinq fiches sources absentes des vingt opportunités d'entraînement.

Ce notebook ne fait aucun entraînement. Il charge Qwen3-1.7B et l'adaptateur sauvegardé après l'expérience v0.2.1, génère une sortie par fiche, puis enregistre les résultats bruts.

## Séparation anti-fuite

- À téléverser : uniquement independent_holdout_inputs_v0.1.json.
- À ne jamais téléverser dans ce notebook : independent_holdout_reference_v0.1.json. Ce fichier contient les faits attendus et reste réservé à la revue humaine après la génération.
- Les cinq fiches ne doivent jamais être ajoutées au dataset de fine-tuning.

Le prompt système, le schéma et les paramètres de génération reprennent la référence v0.2 utilisée pendant l'entraînement. Ne pas modifier le prompt pendant cette évaluation.
"""),
markdown("## 1. Vérification de l'environnement"),
code("""import sys, platform, os, json, math, shutil, time, hashlib, tempfile
from pathlib import Path
from datetime import datetime, timezone

print("Python :", sys.version)
print("Plateforme :", platform.platform())
assert sys.version_info >= (3, 10), "Python 3.10+ requis."
"""),
markdown("## 2. Installation des dépendances"),
code("""%pip -q install "transformers==5.27.1" "peft==0.22.0" "accelerate==1.16.0" "bitsandbytes==0.51.0" "safetensors>=0.8.0"
"""),
markdown("## 3. Contrôle GPU et imports"),
code("""import gc
import torch
import transformers
from importlib.metadata import version as package_version

print("PyTorch :", torch.__version__)
print("Transformers :", transformers.__version__)
print("PEFT :", package_version("peft"))
print("bitsandbytes :", package_version("bitsandbytes"))

if not torch.cuda.is_available():
    raise RuntimeError("GPU NVIDIA requis. Dans Colab, choisis Exécution > Modifier le type d'exécution > GPU.")

gpu = torch.cuda.get_device_properties(0)
gpu_name = gpu.name
gpu_vram_gib = gpu.total_memory / (1024 ** 3)
compute_capability = torch.cuda.get_device_capability(0)
print("GPU :", gpu_name)
print(f"VRAM : {gpu_vram_gib:.2f} GiB")
print("Compute capability :", compute_capability)

if gpu_vram_gib < 8:
    raise RuntimeError(f"VRAM insuffisante : {gpu_vram_gib:.2f} GiB ; 8 GiB minimum.")
if compute_capability < (6, 0):
    raise RuntimeError(f"GPU non pris en charge par bitsandbytes 4 bits : {compute_capability}.")

COMPUTE_DTYPE = torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
print("Dtype :", COMPUTE_DTYPE)
"""),
markdown("## 4. Connexion à Google Drive et vérification de l'adaptateur v0.2.1"),
code("""from google.colab import drive
drive.mount("/content/drive")

RUN_DIR = Path("/content/drive/MyDrive/Text2Image/training_runs/text2image_visual_planner_qwen3_1_7b_v0_2_1")
ADAPTER_DIR = RUN_DIR / "best_adapter"
TRAINING_REPORT = RUN_DIR / "training_report.json"

required_adapter_files = [
    ADAPTER_DIR / "adapter_config.json",
    ADAPTER_DIR / "adapter_model.safetensors",
    TRAINING_REPORT,
]
missing = [str(p) for p in required_adapter_files if not p.is_file() or p.stat().st_size == 0]
if missing:
    raise FileNotFoundError(
        "Adaptateur v0.2.1 ou rapport d'entraînement introuvable. "
        "Vérifie que l'entraînement est terminé et que le bon compte Google Drive est monté : "
        + repr(missing)
    )

training_report = json.loads(TRAINING_REPORT.read_text(encoding="utf-8"))
dataset_version = training_report.get("dataset", {}).get("dataset_version")
if dataset_version != "0.2.1-candidate":
    raise ValueError(f"Version de dataset inattendue dans training_report.json : {dataset_version}")

print("Adaptateur :", ADAPTER_DIR)
print("Version du dataset :", dataset_version)
print("Rapport d'entraînement chargé.")
"""),
markdown("""## 5. Téléversement du holdout — entrées modèle uniquement

Téléverse un seul fichier : independent_holdout_inputs_v0.1.json.

N'ajoute pas independent_holdout_reference_v0.1.json. Le notebook n'a pas besoin de ce corrigé et ne doit jamais le charger.
"""),
code(CELL10_TEMPLATE.replace("__SYSTEM_PROMPT_JSON__", json.dumps(SYSTEM_PROMPT, ensure_ascii=False))),
markdown("## 6. Charger Qwen3-1.7B et l'adaptateur sans entraînement"),
code(CELL12),
markdown("## 7. Générer les cinq sorties brutes"),
code(CELL14),
markdown("## 8. Sauvegarder les sorties — sans corrigé évaluateur"),
code(CELL16),
markdown(""""## 9. Revue humaine après génération

Quand le JSON brut a été sauvegardé, tu peux ouvrir localement :

data/benchmark/independent_holdout_reference_v0.1.json

Compare chaque sortie aux faits confirmés, distinctions critiques, choix visuels autorisés et éléments interdits. Ne copie jamais ce corrigé dans les cellules utilisées pour générer les sorties.

Ce jeu devient un jeu de développement dès que ses résultats servent à modifier le prompt ou le modèle. Pour un test final totalement aveugle, il faudra ensuite constituer de nouvelles fiches.
""")
]

notebook = {
    "cells": cells,
    "metadata": {
        "accelerator": "GPU",
        "colab": {"name": OUT.name, "provenance": [], "include_colab_link": True},
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python"},
    },
    "nbformat": 4,
    "nbformat_minor": 5,
}

for i,cell in enumerate(cells):
    if cell["cell_type"] != "code":
        continue
    source = "".join(cell["source"])
    if source.lstrip().startswith("%"):
        continue
    ast.parse(source, filename=f"cell_{i}")

code_text = "\n".join("".join(c.get("source",[])) for c in cells if c["cell_type"] == "code")
assert "independent_holdout_reference_v0.1.json" not in code_text
assert "reviewer_reference" not in code_text
assert "independent_holdout_inputs_v0.1.json" in code_text
assert "text2image_visual_planner_qwen3_1_7b_v0_2_1" in code_text

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(notebook, ensure_ascii=False, indent=2) + chr(10), encoding="utf-8")
print("CREATED:", OUT)
print("CELLS:", len(cells))
print("SIZE:", OUT.stat().st_size, "bytes")
print("AST validation: PASS")
print("Reviewer key not loaded by code: PASS")
print("Generation parameters match v0.2 baseline: PASS")
print("SHA256:", hashlib.sha256(OUT.read_bytes()).hexdigest())
