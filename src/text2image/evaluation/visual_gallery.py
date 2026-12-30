"""Build a static, provenance-aware gallery for historical visual references.

The gallery is deliberately reference-only: it does not create pipeline approvals,
does not change source images, and does not mark legacy output as production-ready.
"""
from __future__ import annotations

import csv
import hashlib
import html
import json
import os
import tempfile
from pathlib import Path
from typing import Any
from urllib.parse import quote

from PIL import Image

_REQUIRED_FIELDS = (
    "reference_id",
    "opportunity_id",
    "title",
    "image_path",
    "origin",
    "production_status",
    "prior_assessment",
    "limitation",
)
_REVIEW_COLUMNS = (
    "reference_id",
    "opportunity_id",
    "reviewer_id",
    "subject_fidelity",
    "important_elements",
    "scene_coherence",
    "no_contradiction",
    "no_unsupported_facts",
    "visual_quality",
    "landscape_16_9",
    "overall_verdict",
    "comments",
)


class VisualGalleryError(ValueError):
    """Raised when a visual reference gallery cannot be built safely."""


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _load_manifest(path: Path) -> dict[str, Any]:
    if not path.is_file():
        raise VisualGalleryError(f"gallery_manifest_missing:{path}")
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise VisualGalleryError("gallery_manifest_invalid_json") from exc
    if not isinstance(payload, dict):
        raise VisualGalleryError("gallery_manifest_must_be_object")
    references = payload.get("references")
    if not isinstance(references, list) or not references:
        raise VisualGalleryError("gallery_manifest_references_must_be_nonempty_list")
    return payload


def _resolve_reference_image(reference: dict[str, Any], repo_root: Path) -> Path:
    image_value = reference.get("image_path")
    if not isinstance(image_value, str) or not image_value.strip():
        raise VisualGalleryError("reference_image_path_missing")
    relative = Path(image_value)
    if relative.is_absolute() or ".." in relative.parts:
        raise VisualGalleryError("reference_image_path_must_be_repo_relative")
    image_path = (repo_root / relative).resolve()
    if not image_path.is_relative_to(repo_root):
        raise VisualGalleryError("reference_image_path_escapes_repo_root")
    if not image_path.is_file() or image_path.stat().st_size == 0:
        raise VisualGalleryError(f"reference_image_missing_or_empty:{image_value}")
    return image_path


def _inspect_reference(
    reference: dict[str, Any],
    *,
    repo_root: Path,
    reference_index: int,
) -> dict[str, Any]:
    missing = [field for field in _REQUIRED_FIELDS if field not in reference]
    if missing:
        raise VisualGalleryError(
            f"reference_{reference_index}_missing_fields:{','.join(missing)}"
        )
    for field in _REQUIRED_FIELDS:
        if not isinstance(reference[field], str) or not reference[field].strip():
            raise VisualGalleryError(
                f"reference_{reference_index}_field_must_be_nonempty_string:{field}"
            )
    if reference["production_status"] != "reference_only_not_approved":
        raise VisualGalleryError(
            f"reference_{reference_index}_must_be_marked_reference_only_not_approved"
        )

    image_path = _resolve_reference_image(reference, repo_root)
    try:
        with Image.open(image_path) as image:
            image.verify()
        with Image.open(image_path) as image:
            width, height = image.size
            image_format = image.format or "unknown"
    except Exception as exc:
        raise VisualGalleryError(
            f"reference_{reference_index}_image_invalid:{reference['image_path']}"
        ) from exc

    return {
        **reference,
        "resolved_image_path": image_path,
        "width": width,
        "height": height,
        "format": image_format,
        "file_size_bytes": image_path.stat().st_size,
        "sha256": _sha256_file(image_path),
    }


def _relative_image_url(image_path: Path, output_dir: Path) -> str:
    relative = os.path.relpath(image_path, output_dir)
    return quote(Path(relative).as_posix(), safe="/._-")


def _render_html(
    *,
    title: str,
    warning: str,
    references: list[dict[str, Any]],
    output_path: Path,
) -> str:
    cards: list[str] = []
    for reference in references:
        image_url = _relative_image_url(
            reference["resolved_image_path"], output_path.parent
        )
        cards.append(
            f"""
            <article class="card">
              <div class="image-frame">
                <img src="{html.escape(image_url, quote=True)}"
                     alt="{html.escape(reference['title'], quote=True)}"
                     loading="lazy">
              </div>
              <div class="card-body">
                <div class="badges">
                  <span class="badge warning">RÉFÉRENCE UNIQUEMENT</span>
                  <span class="badge">{html.escape(reference['opportunity_id'])}</span>
                </div>
                <h2>{html.escape(reference['title'])}</h2>
                <p class="origin">{html.escape(reference['origin'])}</p>
                <h3>Évaluation antérieure</h3>
                <p>{html.escape(reference['prior_assessment'])}</p>
                <h3>Limite connue</h3>
                <p>{html.escape(reference['limitation'])}</p>
                <dl>
                  <div><dt>Dimensions</dt><dd>{reference['width']} × {reference['height']}</dd></div>
                  <div><dt>Format</dt><dd>{html.escape(reference['format'])}</dd></div>
                  <div><dt>Taille</dt><dd>{reference['file_size_bytes']} octets</dd></div>
                  <div><dt>SHA-256</dt><dd class="hash">{reference['sha256']}</dd></div>
                </dl>
              </div>
            </article>
            """
        )

    page_title = html.escape(title)
    page_warning = html.escape(warning)
    return f"""<!doctype html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{page_title}</title>
  <style>
    :root {{
      color-scheme: light;
      font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      background: #f3f5f8;
      color: #172033;
    }}
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; }}
    header {{ padding: 36px clamp(20px, 5vw, 72px) 28px; background: #122846; color: white; }}
    header h1 {{ max-width: 1000px; margin: 0 0 12px; font-size: clamp(1.7rem, 3vw, 2.5rem); }}
    header p {{ max-width: 950px; margin: 0; color: #d8e2ef; line-height: 1.6; }}
    .warning-panel {{ margin: 24px auto; max-width: 1500px; padding: 16px 20px; width: calc(100% - 40px); border-left: 5px solid #d97706; border-radius: 8px; background: #fff7e8; color: #713f12; line-height: 1.6; }}
    main {{ max-width: 1600px; margin: 0 auto; padding: 0 20px 50px; }}
    .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 460px), 1fr)); gap: 22px; }}
    .card {{ background: white; overflow: hidden; border: 1px solid #e1e6ee; border-radius: 14px; box-shadow: 0 8px 28px rgba(17, 35, 59, .07); }}
    .image-frame {{ min-height: 220px; background: #e9edf3; display: flex; align-items: center; justify-content: center; }}
    .image-frame img {{ display: block; width: 100%; height: auto; max-height: 420px; object-fit: contain; }}
    .card-body {{ padding: 20px 22px 24px; }}
    .badges {{ display: flex; flex-wrap: wrap; gap: 8px; }}
    .badge {{ display: inline-block; padding: 5px 9px; border-radius: 999px; background: #eaf0f7; color: #254363; font-size: .72rem; font-weight: 700; letter-spacing: .03em; }}
    .badge.warning {{ background: #fff0d5; color: #8a4b08; }}
    h2 {{ margin: 14px 0 5px; font-size: 1.35rem; }}
    h3 {{ margin: 17px 0 5px; font-size: .86rem; text-transform: uppercase; letter-spacing: .05em; color: #43546b; }}
    p {{ line-height: 1.58; margin: 5px 0; }}
    .origin {{ color: #596b82; font-size: .9rem; }}
    dl {{ border-top: 1px solid #e7ebf1; margin: 18px 0 0; padding-top: 12px; }}
    dl div {{ display: grid; grid-template-columns: 112px minmax(0, 1fr); gap: 12px; padding: 4px 0; font-size: .78rem; }}
    dt {{ color: #64748b; }}
    dd {{ margin: 0; overflow-wrap: anywhere; color: #25344b; }}
    .hash {{ font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: .69rem; }}
    footer {{ max-width: 1500px; margin: 0 auto; padding: 0 20px 32px; color: #64748b; font-size: .82rem; }}
    @media (max-width: 520px) {{ .image-frame {{ min-height: 150px; }} .card-body {{ padding: 16px; }} dl div {{ grid-template-columns: 85px minmax(0,1fr); }} }}
  </style>
</head>
<body>
  <header>
    <h1>{page_title}</h1>
    <p>Galerie de comparaison visuelle des anciens rendus conservés dans le dépôt Text2Image.</p>
  </header>
  <div class="warning-panel"><strong>Attention :</strong> {page_warning}
    Aucune carte de cette galerie ne constitue une approbation factuelle ou une autorisation de publication.
  </div>
  <main>
    <section class="grid">
      {''.join(cards)}
    </section>
  </main>
  <footer>Galerie générée localement. Les originaux ne sont ni modifiés ni déplacés. Les empreintes SHA-256 identifient précisément les fichiers présentés.</footer>
</body>
</html>
"""


def _write_atomic(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            prefix=f".{path.stem}-",
            suffix=".tmp",
            dir=path.parent,
            mode="w",
            encoding="utf-8",
            newline="",
            delete=False,
        ) as stream:
            temp_path = Path(stream.name)
            stream.write(content)
        os.replace(temp_path, path)
    finally:
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)


def build_visual_review_gallery(
    manifest_path: str | Path,
    *,
    repo_root: str | Path,
    output_html: str | Path,
    output_csv: str | Path,
) -> dict[str, Any]:
    """Validate legacy references and render a static gallery plus CSV template."""
    root = Path(repo_root).expanduser().resolve()
    manifest_file = Path(manifest_path).expanduser().resolve()
    if not manifest_file.is_relative_to(root):
        raise VisualGalleryError("gallery_manifest_must_be_inside_repo_root")
    output_path = Path(output_html).expanduser()
    csv_path = Path(output_csv).expanduser()
    if not output_path.is_absolute():
        output_path = root / output_path
    if not csv_path.is_absolute():
        csv_path = root / csv_path
    output_path = output_path.resolve()
    csv_path = csv_path.resolve()
    if not output_path.is_relative_to(root) or not csv_path.is_relative_to(root):
        raise VisualGalleryError("gallery_outputs_must_be_inside_repo_root")
    if output_path == csv_path:
        raise VisualGalleryError("gallery_html_and_csv_outputs_must_be_distinct")

    manifest = _load_manifest(manifest_file)
    inspected: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    for index, item in enumerate(manifest["references"], start=1):
        if not isinstance(item, dict):
            raise VisualGalleryError(f"reference_{index}_must_be_object")
        inspected_item = _inspect_reference(
            item,
            repo_root=root,
            reference_index=index,
        )
        reference_id = inspected_item["reference_id"]
        if reference_id in seen_ids:
            raise VisualGalleryError(f"duplicate_reference_id:{reference_id}")
        seen_ids.add(reference_id)
        inspected.append(inspected_item)

    title = manifest.get("title", "Références visuelles Text2Image")
    warning = manifest.get(
        "warning",
        "Ces rendus sont des références historiques uniquement.",
    )
    if not isinstance(title, str) or not title.strip():
        raise VisualGalleryError("gallery_title_must_be_nonempty_string")
    if not isinstance(warning, str) or not warning.strip():
        raise VisualGalleryError("gallery_warning_must_be_nonempty_string")

    protected_paths = {manifest_file}
    protected_paths.update(item["resolved_image_path"] for item in inspected)
    if output_path in protected_paths or csv_path in protected_paths:
        raise VisualGalleryError(
            "gallery_outputs_must_not_overwrite_manifest_or_reference_images"
        )
    if csv_path.exists():
        raise VisualGalleryError(
            f"review_csv_already_exists_refusing_to_overwrite:{csv_path}"
        )

    page = _render_html(
        title=title,
        warning=warning,
        references=inspected,
        output_path=output_path,
    )
    _write_atomic(output_path, page)

    from io import StringIO

    csv_buffer = StringIO(newline="")
    writer = csv.DictWriter(csv_buffer, fieldnames=_REVIEW_COLUMNS)
    writer.writeheader()
    for item in inspected:
        writer.writerow({
            "reference_id": item["reference_id"],
            "opportunity_id": item["opportunity_id"],
            "reviewer_id": "",
            "subject_fidelity": "",
            "important_elements": "",
            "scene_coherence": "",
            "no_contradiction": "",
            "no_unsupported_facts": "",
            "visual_quality": "",
            "landscape_16_9": "",
            "overall_verdict": "",
            "comments": "",
        })
    _write_atomic(csv_path, csv_buffer.getvalue())

    return {
        "status": "created",
        "reference_count": len(inspected),
        "html_path": str(output_path),
        "csv_path": str(csv_path),
        "references": [
            {
                "reference_id": item["reference_id"],
                "opportunity_id": item["opportunity_id"],
                "image_path": item["image_path"],
                "sha256": item["sha256"],
                "width": item["width"],
                "height": item["height"],
                "production_status": item["production_status"],
            }
            for item in inspected
        ],
    }
