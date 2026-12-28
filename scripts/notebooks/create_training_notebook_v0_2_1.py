import json, ast, hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "notebooks/colab/training/Text2Image_Visual_Planner_Training_Colab.ipynb"
OUTPUT = ROOT / "notebooks/generated/Text2Image_Visual_Planner_Training_Colab_V0_2_1.ipynb"
EXPECTED_ZIP = "text2image_visual_planner_pilot_v0.2.1_candidate.zip"
EXPECTED_PAIRS = "visual_planning_pairs_pilot_v0.2.1_candidate.json"
EXPECTED_STYLE = "illustration éditoriale 3D semi-réaliste"

if OUTPUT.exists():
    raise FileExistsError(f"Refusing to overwrite {OUTPUT}")
nb = json.loads(SOURCE.read_text(encoding="utf-8"))

def get_source(cell):
    return "".join(cell.get("source", []))

def set_source(cell, content):
    cell["source"] = content.splitlines(keepends=True)

# Rename the historical v0.2 test split as an internal development diagnostic.
replacements = [
    ("test_group_ids", "internal_dev_group_ids"),
    ("test_records", "internal_dev_records"),
    ("test_dataset", "internal_dev_dataset"),
    ("baseline_results", "baseline_dev_results"),
    ("finetuned_results", "finetuned_dev_results"),
]
for cell in nb["cells"]:
    content = get_source(cell)
    for old, new in replacements:
        content = content.replace(old, new)
    set_source(cell, content)

set_source(nb["cells"][0], """# Text2Image — Entraînement du planificateur visuel (Google Colab)

Notebook de travail — candidate dataset v0.2.1

Ce notebook entraîne par QLoRA le composant qui transforme une fiche EventLink en :
1. un brief visuel structuré ;
2. un prompt naturel destiné au générateur d’images Z-Image-Turbo.

Il n’entraîne pas le générateur d’images. Z-Image-Turbo reste le moteur de génération pré-entraîné.

### Modèle et méthode
- Modèle de langage : Qwen/Qwen3-1.7B.
- Adaptation : QLoRA 4 bits avec PEFT et bitsandbytes.
- Environnement : Google Colab avec GPU NVIDIA.
- Sauvegarde : nouveau dossier Google Drive text2image_visual_planner_qwen3_1_7b_v0_2_1 ; aucun fichier v0.2 n’est écrasé.

### Données v0.2.1
Le corpus contient 20 fiches et 40 exemples supervisés, deux variantes par fiche. Les cibles ont été relues et harmonisées vers l’illustration éditoriale 3D semi-réaliste. La candidate a été validée par l’utilisateur pour préparer cette expérience ; le modèle reste expérimental.

Le split reste groupé par source : 32 exemples train / 4 validation / 4 diagnostic interne. Les deux sources du diagnostic interne ont déjà servi au développement des prompts v0.2 ; elles ne constituent donc pas un test indépendant.

Un jeu indépendant de cinq fiches, independent_holdout_v0.1, est conservé séparément. Il ne doit pas être téléversé dans ce notebook ni utilisé pendant l’entraînement. Il sera évalué après sauvegarde du nouvel adaptateur, dans un notebook distinct.

### Prompt système
Le prompt système original v0.2 est conservé volontairement : les essais comparatifs ont montré une meilleure conformité structurelle que le prompt strict v0.3. Le style 3D est appris principalement à partir des cibles v0.2.1.

### Avant de lancer
1. Dans Colab, choisir Exécution > Modifier le type d’exécution > GPU.
2. Exécuter les cellules dans l’ordre, sans en sauter.
3. Lorsque le notebook le demande, téléverser un seul fichier : text2image_visual_planner_pilot_v0.2.1_candidate.zip.
4. Autoriser l’accès à Google Drive.
5. Vérifier que le dossier Drive v0.2.1 n’existe pas déjà avec des résultats ; le notebook refuse d’écraser un run antérieur.

Le GPU gratuit de Colab n’est pas garanti ; le notebook vérifie le matériel avant de télécharger le modèle.
""")

set_source(nb["cells"][8], """from google.colab import drive
drive.mount("/content/drive")

PROJECT_RUN_NAME = "text2image_visual_planner_qwen3_1_7b_v0_2_1"
DRIVE_RUN_DIR = Path("/content/drive/MyDrive/Text2Image/training_runs") / PROJECT_RUN_NAME

if DRIVE_RUN_DIR.exists() and any(DRIVE_RUN_DIR.iterdir()):
    raise FileExistsError(
        f"Le dossier {DRIVE_RUN_DIR} contient déjà des fichiers. "
        "Le notebook refuse de remplacer un entraînement précédent."
    )

DRIVE_RUN_DIR.mkdir(parents=True, exist_ok=True)
print("Dossier de sauvegarde v0.2.1 :", DRIVE_RUN_DIR)
print("Les artefacts v0.2 restent séparés et intacts.")
""")

set_source(nb["cells"][9], """## 5. Téléversement du corpus v0.2.1

Téléverse un seul fichier : text2image_visual_planner_pilot_v0.2.1_candidate.zip. Il se trouve dans Text2Image/data/training/.

N'utilise pas le ZIP v0.2 et ne téléverse pas le fichier de référence du holdout indépendant.
""")

content = get_source(nb["cells"][10]).replace(
    'EXPECTED_ZIP_NAME = "text2image_visual_planner_pilot_v0.2.zip"',
    f'EXPECTED_ZIP_NAME = "{EXPECTED_ZIP}"'
)
set_source(nb["cells"][10], content)

set_source(nb["cells"][11], """## 6. Lecture et validation stricte des données v0.2.1

Le ZIP doit contenir les fiches sources originales et le nouveau fichier de 40 paires supervisées. Les exemples incomplets, les identifiants dupliqués ou les styles différents du vocabulaire 3D contrôlé sont refusés avant l'entraînement.
""")

cell12 = get_source(nb["cells"][12])
cell12 = cell12.replace(
    '"visual_planning_pairs_pilot_v0.2.json"',
    f'"{EXPECTED_PAIRS}"'
)
cell12 = cell12.replace(
    'Fichiers manquants dans le ZIP v0.2 :',
    'Fichiers manquants dans le ZIP v0.2.1 :'
)
cell12 = cell12.replace(
    'Le fichier de paires visuelles v0.2 est invalide.',
    'Le fichier de paires visuelles v0.2.1 candidate est invalide.'
)
cell12 = cell12.replace(
    'Le dataset v0.2 attendu est 20 sources/40 exemples;',
    'Le dataset v0.2.1 attendu est 20 sources/40 exemples;'
)
needle = '''if not isinstance(pairs_document, dict) or not isinstance(pairs_document.get("examples"), list):
    raise ValueError("Le fichier de paires visuelles v0.2.1 candidate est invalide.")

'''
if needle not in cell12:
    raise RuntimeError("Pairs validation insertion point not found.")
cell12 = cell12.replace(
    needle,
    needle + '''if pairs_document.get("version") != "0.2.1-candidate":
    raise ValueError(f"Version du dataset inattendue : {pairs_document.get('version')}")

''',
    1
)
needle2 = '''    visual_brief = target.get("visual_brief")
    if not isinstance(visual_brief, dict) or set(visual_brief) != required_brief:
        missing = sorted(required_brief - set(visual_brief or {}))
        extra = sorted(set(visual_brief or {}) - required_brief)
        raise ValueError(f"{example_id} : schéma du brief invalide. Manquants={missing}, extra={extra}")

'''
if needle2 not in cell12:
    raise RuntimeError("Visual brief validation insertion point not found.")
cell12 = cell12.replace(
    needle2,
    needle2 + f'''    if visual_brief.get("visual_style") != "{EXPECTED_STYLE}":
        raise ValueError(f"{{example_id}} : style visuel hors vocabulaire contrôlé.")

''',
    1
)
cell12 = cell12.replace(
    'print("Contrôle du dataset v0.2 : OK")',
    'print("Version : v0.2.1-candidate")\nprint("Style 3D éditorial contrôlé : OK")\nprint("Contrôle du dataset v0.2.1 : OK")'
)
set_source(nb["cells"][12], cell12)

set_source(nb["cells"][13], """## 7. Séparation train / validation / diagnostic interne

La séparation est groupée par fiche source, avec une graine fixe. Les deux variantes d'une même fiche restent ensemble. Les 2 fiches réservées au diagnostic interne ont déjà servi à développer les prompts v0.2 ; elles ne constituent pas un test indépendant.

Un holdout indépendant de cinq autres opportunités est conservé hors du ZIP d'entraînement et ne sera chargé qu'après l'entraînement, dans un notebook séparé.
""")

cell14 = get_source(nb["cells"][14])
cell14 = cell14.replace('"test_groups"', '"internal_dev_groups"')
cell14 = cell14.replace('"test_examples"', '"internal_dev_examples"')
cell14 = cell14.replace('print("Test sources :")', 'print("Sources du diagnostic interne :")')
cell14 = cell14.replace('print("Test sources :",', 'print("Sources du diagnostic interne :",')
cell14 = cell14.replace('Contrôle anti-fuite entre variantes : OK', 'Contrôle anti-fuite train/validation/diagnostic : OK')
set_source(nb["cells"][14], cell14)

cell18 = get_source(nb["cells"][18])
cell18 = cell18.replace('" | test ="', '" | diagnostic interne ="')
set_source(nb["cells"][18], cell18)

set_source(nb["cells"][19], """## 10. Évaluation de référence — diagnostic interne avant adaptation

Ces quatre exemples correspondent à deux fiches déjà utilisées pour développer les prompts v0.2. Ils servent à comparer le schéma baseline / après adaptation, mais ne constituent pas le holdout indépendant.
""")

cell20 = get_source(nb["cells"][20])
cell20 = cell20.replace("Évaluation de référence terminée.", "Évaluation de diagnostic interne terminée.")
set_source(nb["cells"][20], cell20)

set_source(nb["cells"][23], """## 12. Rechargement du meilleur adaptateur et diagnostic interne

Le meilleur checkpoint selon la perte de validation est rechargé. Les quatre sorties de cette section servent uniquement à comparer le schéma sur les deux fiches déjà utilisées pendant le développement des prompts.

Le holdout indépendant de cinq sources ne doit pas être chargé dans ce notebook.
""")

cell24 = get_source(nb["cells"][24])
cell24 = cell24.replace("comparison = {", "dev_comparison = {")
cell24 = cell24.replace('"test_examples": len(internal_dev_records)', '"internal_dev_examples": len(internal_dev_records)')
cell24 = cell24.replace('print(json.dumps(comparison, ensure_ascii=False, indent=2))', 'print(json.dumps(dev_comparison, ensure_ascii=False, indent=2))')
cell24 = cell24.replace('"EXEMPLE :",', '"DIAGNOSTIC INTERNE :",')
cell24 = cell24.replace('"APRÈS QLoRA :",', '"APRÈS QLoRA v0.2.1 :",')
set_source(nb["cells"][24], cell24)

cell22 = get_source(nb["cells"][22])
cell22 = cell22.replace(
    'LOCAL_RUN_DIR = Path("/content/text2image_visual_planner")',
    'LOCAL_RUN_DIR = Path("/content/text2image_visual_planner_v0_2_1")'
)
set_source(nb["cells"][22], cell22)

cell26 = get_source(nb["cells"][26])
cell26 = cell26.replace('"dataset_version": "0.2"', '"dataset_version": "0.2.1-candidate"')
cell26 = cell26.replace('"test_source_groups": len(internal_dev_group_ids)', '"internal_dev_source_groups": len(internal_dev_group_ids)')
cell26 = cell26.replace('"test_examples": len(internal_dev_records)', '"internal_dev_examples": len(internal_dev_records)')
cell26 = cell26.replace('"test_example_ids": [x["example_id"] for x in internal_dev_records]', '"internal_dev_example_ids": [x["example_id"] for x in internal_dev_records]')
cell26 = cell26.replace('"test_source_ids": sorted(internal_dev_group_ids)', '"internal_dev_source_ids": sorted(internal_dev_group_ids)')
cell26 = cell26.replace('"test_comparison": comparison', '"internal_dev_comparison": dev_comparison')
cell26 = cell26.replace('"baseline_results": baseline_dev_results', '"baseline_dev_results": baseline_dev_results')
cell26 = cell26.replace('"finetuned_results": finetuned_dev_results', '"finetuned_dev_results": finetuned_dev_results')
cell26 = cell26.replace(
    '"total_examples": len(training_records),',
    '"total_examples": len(training_records),\n        "dataset_archive_sha256": hashlib.sha256(DATA_ZIP_PATH.read_bytes()).hexdigest(),'
)
cell26 = cell26.replace(
    'Le corpus pilote actuel est trop petit pour prouver une généralisation.',
    'Le corpus de 40 cibles synthétiques issues de 20 fiches est trop petit pour prouver une généralisation.'
)
cell26 = cell26.replace(
    'text2image_visual_planner_qwen3_1_7b_lora_v0_2")',
    'text2image_visual_planner_qwen3_1_7b_lora_v0_2_1")'
)
set_source(nb["cells"][26], cell26)

set_source(nb["cells"][27], """## 14. Contrôle final

Le run est considéré comme techniquement terminé uniquement si le nouvel adaptateur et les rapports v0.2.1 existent et sont non vides. La perte de validation et la conformité JSON ne démontrent ni la fidélité factuelle ni la généralisation.

Après sauvegarde, le nouvel adaptateur sera évalué séparément sur les cinq sources du holdout indépendant. L'adaptateur v0.2 demeure inchangé.
""")

nb.setdefault("metadata", {}).setdefault("colab", {})["name"] = OUTPUT.name
nb["metadata"]["colab"]["provenance"] = []
nb["metadata"]["accelerator"] = "GPU"

all_text = "\n".join(get_source(c) for c in nb["cells"])
for stale in [
    'PROJECT_RUN_NAME = "text2image_visual_planner_qwen3_1_7b_v0_2"',
    'EXPECTED_ZIP_NAME = "text2image_visual_planner_pilot_v0.2.zip"',
    'visual_planning_pairs_pilot_v0.2.json',
    'LOCAL_RUN_DIR = Path("/content/text2image_visual_planner")',
    'text2image_visual_planner_qwen3_1_7b_lora_v0_2")',
]:
    if stale in all_text:
        raise RuntimeError(f"Stale v0.2 reference remains: {stale}")

assert "internal_dev_records" in all_text
assert "baseline_dev_results" in all_text
assert "finetuned_dev_results" in all_text
assert EXPECTED_ZIP in all_text and EXPECTED_PAIRS in all_text
assert "independent_holdout_reference" not in all_text
assert "independent_holdout_inputs" not in all_text

for i, cell in enumerate(nb["cells"]):
    if cell["cell_type"] != "code":
        continue
    code = get_source(cell)
    if code.lstrip().startswith("%"):
        continue
    ast.parse(code, filename=f"cell_{i}")

OUTPUT.write_text(json.dumps(nb, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("CREATED:", OUTPUT)
print("CELLS:", len(nb["cells"]))
print("SIZE:", OUTPUT.stat().st_size, "bytes")
print("All normal Python cells: AST PASS")
print("New Drive run path only: PASS")
print("Candidate ZIP and pair filename: PASS")
print("Holdout key and inputs not embedded: PASS")
print("SHA256:", hashlib.sha256(OUTPUT.read_bytes()).hexdigest())
