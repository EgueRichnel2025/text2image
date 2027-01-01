"""Deterministic, source-grounded editorial posters for EventLink opportunities.

All visible copy is taken from an explicit allow-list of source fields. The
renderer never asks an image model to draw text and never turns internal notes
or planner prose into public-facing claims.
"""
from __future__ import annotations

import hashlib
import json
import re
import os
import shutil
import subprocess
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any, Iterable
from urllib.parse import urlparse

from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageStat

from text2image.eventlink_identity import resolve_eventlink_visual_identity

from text2image.composition.branding import (
    LogoCompositionError,
    compose_eventlink_logo,
    resolve_eventlink_brand_asset,
)

POSTER_RENDERER_VERSION = "0.3.0"
ARTWORK_PROMPT_VERSION = "source_grounded_campaign_v1.2"
CANVAS_SIZE = (1600, 900)


class PosterCompositionError(ValueError):
    """Raised when source data cannot be rendered without ambiguity or clipping."""


@dataclass(frozen=True)
class PosterField:
    key: str
    label: str
    value: str


@dataclass(frozen=True)
class PosterCopy:
    opportunity_id: str
    title: str
    category: str
    organizer: str
    description: str
    details: tuple[PosterField, ...]
    omitted_fields: tuple[dict[str, str], ...]


@dataclass(frozen=True)
class PosterHighlight:
    value: str
    label: str


# Only these source keys are eligible for public display. In particular, notes,
# collection metadata, planner outputs and internal validation state are absent.
_DETAIL_FIELDS: tuple[tuple[str, str], ...] = (
    ("theme", "THÈME"),
    ("objectives", "OBJECTIFS"),
    ("domains", "DOMAINES"),
    ("topics", "THÉMATIQUES"),
    ("target_audience", "PUBLIC CONCERNÉ"),
    ("eligibility", "ÉLIGIBILITÉ"),
    ("duration", "DURÉE"),
    ("format", "FORMAT"),
    ("location", "LIEU / FORMAT"),
    ("start_date", "DATE DE DÉBUT"),
    ("deadline", "DATE LIMITE"),
    ("benefits", "AVANTAGES"),
    ("rewards", "RÉCOMPENSES"),
    ("prize", "PRIX"),
    ("amount", "MONTANT"),
    ("application_method", "CANDIDATURE"),
    ("application_url", "INSCRIPTION"),
)

def _sha256_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def _clean_source_value(value: Any, *, key: str) -> str | None:
    if value is None:
        return None
    if isinstance(value, str):
        cleaned = " ".join(value.split())
        return cleaned or None
    if isinstance(value, (list, tuple)):
        if not all(isinstance(item, str) for item in value):
            raise PosterCompositionError(f"source_field_{key}_list_must_contain_only_strings")
        cleaned_items = [" ".join(item.split()) for item in value if item.strip()]
        return " · ".join(cleaned_items) or None
    # We intentionally do not stringify arbitrary objects or numeric values:
    # their semantics/units need an explicit source adapter first.
    raise PosterCompositionError(f"source_field_{key}_must_be_string_string_list_or_null")


def _format_source_date(value: str) -> str:
    """Format only an unambiguous ISO calendar date; otherwise preserve verbatim."""
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        try:
            parsed = date.fromisoformat(value)
        except ValueError as exc:
            raise PosterCompositionError("source_contains_invalid_iso_date") from exc
        months = (
            "janvier", "février", "mars", "avril", "mai", "juin",
            "juillet", "août", "septembre", "octobre", "novembre", "décembre",
        )
        return f"{parsed.day} {months[parsed.month - 1]} {parsed.year}"
    return value


def build_poster_copy(source_record: dict[str, Any]) -> PosterCopy:
    """Build public poster copy from a strict allow-list of source fields."""
    from text2image.pipeline.source import normalize_opportunity

    source = normalize_opportunity(source_record)
    description = _clean_source_value(source.get("description"), key="description")
    if not description:
        raise PosterCompositionError("source_description_required_for_poster")

    details: list[PosterField] = []
    omitted_fields: list[dict[str, str]] = []
    date_mentions = re.findall(
        r"\b\d{1,2}(?:er)?\s+(?:au\s+\d{1,2}(?:er)?\s+)?"
        r"(?:janvier|février|mars|avril|mai|juin|juillet|août|"
        r"septembre|octobre|novembre|décembre)\s+\d{4}\b",
        description,
        flags=re.IGNORECASE,
    )
    multi_session_schedule = len(date_mentions) > 1
    seen: set[str] = set()
    for key, label in _DETAIL_FIELDS:
        if key in seen:
            continue
        seen.add(key)
        value = _clean_source_value(source.get(key), key=key)
        if not value:
            continue
        if key == "start_date" and multi_session_schedule:
            omitted_fields.append({
                "key": key,
                "reason": "source_description_contains_multiple_date_ranges",
            })
            continue
        if key in {"start_date", "deadline"}:
            value = _format_source_date(value)
        if key == "application_url" and not re.match(r"^https?://", value, re.IGNORECASE):
            raise PosterCompositionError("application_url_must_be_http_or_https")
        details.append(PosterField(key=key, label=label, value=value))

    return PosterCopy(
        opportunity_id=source["opportunity_id"],
        title=source["title"].strip(),
        category=source["category"].strip(),
        organizer=source["organizer"].strip(),
        description=description,
        details=tuple(details),
        omitted_fields=tuple(omitted_fields),
    )


def build_poster_highlights(source_record: dict[str, Any]) -> tuple[PosterHighlight, ...]:
    """Select at most two short, high-value facts for campaign artwork."""
    from text2image.pipeline.source import normalize_opportunity

    source = normalize_opportunity(source_record)
    description = _clean_source_value(source.get("description"), key="description") or ""
    candidates: list[PosterHighlight] = []

    duration = _clean_source_value(source.get("duration"), key="duration")
    duration_match = re.search(
        r"\b(\d{1,3})\s*(?:heures?|hours?|h)\b",
        duration or description,
        re.IGNORECASE,
    )
    if duration_match:
        candidates.append(PosterHighlight(value=f"{int(duration_match.group(1))} H", label="DURÉE"))
    elif duration:
        candidates.append(PosterHighlight(value=duration, label="DURÉE"))

    amount = _clean_source_value(source.get("amount"), key="amount")
    if amount:
        candidates.append(PosterHighlight(value=amount, label="MONTANT"))

    deadline = _clean_source_value(source.get("deadline"), key="deadline")
    if deadline:
        candidates.append(
            PosterHighlight(value=_format_source_date(deadline), label="DATE LIMITE")
        )

    date_mentions = re.findall(
        r"\b\d{1,2}(?:er)?\s+(?:au\s+\d{1,2}(?:er)?\s+)?"
        r"(?:janvier|février|mars|avril|mai|juin|juillet|août|"
        r"septembre|octobre|novembre|décembre)\s+\d{4}\b",
        description,
        flags=re.IGNORECASE,
    )
    if len(date_mentions) > 1:
        candidates.append(
            PosterHighlight(value=str(len(date_mentions)), label="SESSIONS")
        )

    axes_match = re.search(
        r"\b(?P<count>\d+)\s+axes?\b",
        description,
        re.IGNORECASE,
    )
    if axes_match:
        candidates.append(
            PosterHighlight(value=axes_match.group("count"), label="AXES")
        )

    # Keep the campaign poster intentionally sparse. The detailed facts remain
    # available on the EventLink opportunity page and in the audit sidecar.
    return tuple(candidates[:2])


def _campaign_layout(source_record: dict[str, Any]) -> dict[str, str]:
    """Choose a stable copy/hero orientation without imposing one global layout."""
    opportunity_id = str(source_record.get("opportunity_id") or "eventlink")
    digits = re.search(r"(\d+)$", opportunity_id)
    use_left_copy = int(digits.group(1)) % 2 == 1 if digits else (
        hashlib.sha256(opportunity_id.encode("utf-8")).digest()[0] % 2 == 0
    )
    copy_side = "left" if use_left_copy else "right"
    return {
        "copy_side": copy_side,
        "hero_side": "right" if copy_side == "left" else "left",
        "layout_variant": f"campaign_copy_{copy_side}_hero_{'right' if copy_side == 'left' else 'left'}",
    }


def build_poster_call_to_action(source_record: dict[str, Any]) -> dict[str, str] | None:
    """Build a source-linked CTA without inferring that a homepage is an application form."""
    from text2image.pipeline.source import normalize_opportunity

    source = normalize_opportunity(source_record)
    application_url = source.get("application_url")
    source_url = source_record.get("source_reference")
    selected_url = application_url or source_url
    if not isinstance(selected_url, str) or not re.match(r"^https?://", selected_url, re.IGNORECASE):
        return None
    parsed = urlparse(selected_url)
    host = (parsed.hostname or "").lower()
    if not host:
        return None
    if host.startswith("www."):
        host = host[4:]

    description = _clean_source_value(source.get("description"), key="description") or ""
    rolling = bool(
        re.search(
            r"candidatures?\s+(?:sont\s+)?accept[ée]es?\s+au\s+fil\s+de\s+l['’]eau",
            description,
            re.IGNORECASE,
        )
    )
    if application_url:
        label = "OUVRIR LE LIEN DE CANDIDATURE"
        subtitle = "Lien de candidature indiqué dans la fiche source"
        source_label = "LIEN DE CANDIDATURE"
    elif rolling:
        label = "CANDIDATURES AU FIL DE L’EAU"
        subtitle = "Jusqu’au remplissage des places"
        source_label = "SITE OFFICIEL"
    else:
        label = "CONSULTER LA SOURCE OFFICIELLE"
        subtitle = "Retrouver les informations et modalités publiées"
        source_label = "SOURCE OFFICIELLE"
    return {
        "label": label,
        "subtitle": subtitle,
        "source_label": source_label,
        "host": host,
        "url": selected_url,
    }


def _extract_max_team_size(text: str) -> int | None:
    """Read an explicit team-size ceiling without inferring one from audience size."""
    number_words = {
        "one": 1, "un": 1, "une": 1,
        "two": 2, "deux": 2,
        "three": 3, "trois": 3,
        "four": 4, "quatre": 4,
        "five": 5, "cinq": 5,
        "six": 6, "sept": 7, "seven": 7,
        "eight": 8, "huit": 8,
        "nine": 9, "neuf": 9,
        "ten": 10, "dix": 10,
    }
    number = r"(?P<count>\d{1,2}|" + "|".join(number_words) + r")"
    patterns = (
        rf"\b(?:teams?|équipes?|groupes?)\s+(?:of|de)\s*{number}\s+"
        r"(?:people|persons|members|participants|personnes|membres)\s*"
        r"(?:maximum|max\.?|at most|au maximum)?\b",
        rf"\b(?:up to|at most|maximum(?: of)?|jusqu['’]?à|au maximum|maximum de)\s*"
        rf"{number}\s*(?:people|persons|members|participants|personnes|membres)\b",
    )
    for pattern in patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            raw_count = match.group("count").casefold()
            return int(raw_count) if raw_count.isdigit() else number_words[raw_count]
    return None


def build_poster_artwork_prompt(source_record: dict[str, Any]) -> str:
    """Build a source-grounded campaign-art prompt without leaking poster copy."""
    from text2image.pipeline.source import normalize_opportunity

    source = normalize_opportunity(source_record)
    identity = resolve_eventlink_visual_identity(source)
    category = str(identity.get("category") or source.get("category") or "").casefold()

    color_language = {
        "#1E88E5": "electric cobalt-blue accents",
        "#43A047": "vivid emerald-green accents",
        "#8E24AA": "saturated amethyst-violet accents",
        "#FFB300": "warm golden-amber accents",
        "#FF6B1A": "vivid tangerine-orange accents",
        "#00897B": "deep teal accents",
        "#757575": "refined graphite-gray accents",
    }
    category_color = str(identity.get("category_color_hex") or "").upper()
    color_phrase = color_language.get(
        category_color,
        "one vivid accent drawn from the event's visual identity",
    )

    # Interpret only public, event-related source fields. Raw copy, names,
    # URLs and collection metadata never enter the image prompt.
    semantic_fields = (
        "title", "description", "theme", "objectives", "domains", "topics",
        "target_audience", "duration", "format", "location",
    )
    semantic_text = " ".join(
        str(source.get(key) or "")
        for key in semantic_fields
    ).casefold()
    semantic_text = re.sub(r"[^a-z0-9à-ÿ]+", " ", semantic_text)
    max_team_size = _extract_max_team_size(semantic_text)
    allows_solo_participation = bool(re.search(
        r"\b(work alone|alone|individually|individual participation|"
        r"individuel(?:le)?|seuls?|solo)\b",
        semantic_text,
    ))

    is_hackathon = "hackathon" in category or "hackathon" in semantic_text
    is_ai = bool(re.search(
        r"\b(ai|artificial intelligence|intelligence artificielle|machine learning|"
        r"apprentissage automatique|deep learning|llm|generative ai|ia)\b",
        semantic_text,
    ))
    is_building = bool(re.search(
        r"\b(build|building|constru|créer|creation|prototype|demonstration|"
        r"démonstration|develop|dévelop|solution|problème|problem|maker)\w*",
        semantic_text,
    ))
    is_presenting = bool(re.search(
        r"\b(present|présent|pitch|panel|jury|demonstrat|démonstrat)\w*",
        semantic_text,
    ))

    if is_hackathon and is_ai and is_building and is_presenting:
        if allows_solo_participation:
            hero_concept = (
                "The entire campaign is built around one solo maker as the single human "
                "protagonist, caught in the charged instant of presenting a working "
                "AI proof-of-concept. The maker stands in a powerful three-quarter pose, "
                "one hand guiding a singular, asymmetrical solution sculpture suspended "
                "in front of them. The sculpture is a monumental folded ribbon of "
                "translucent violet glass, built from three interlocking planes and one "
                "precise flowing filament of light. A few delicate fragments gather at "
                "one end and resolve into a beautifully coherent, elegant form at the "
                "other. This abstract transformation represents a concrete problem "
                "becoming a demonstrable intelligent solution. "
                "The maker's gesture and this sculptural transformation "
                "tell the whole story in one glance."
            )
        elif max_team_size is not None and max_team_size <= 4:
            hero_concept = (
                f"Show a compact team of no more than {max_team_size} makers, with one "
                "presenter as the clear protagonist, demonstrating a working AI "
                "proof-of-concept. Their shared focus is one singular, asymmetrical "
                "solution sculpture made of translucent planes and a flowing filament "
                "of light, changing from fragmented to coherent. Keep the team small "
                "and the single solution form dominant."
            )
        else:
            hero_concept = (
                "One lead maker is the unmistakable human protagonist, presenting a "
                "working AI proof-of-concept. The maker's focused gesture reveals one "
                "singular, asymmetrical solution sculpture made of translucent planes "
                "and a flowing filament of light, changing from fragmented to coherent. "
                "This abstract transformation represents a concrete problem becoming "
                "a demonstrable intelligent solution."
            )
    elif is_hackathon and is_building:
        hero_concept = (
            "Show one maker at the decisive moment of turning a real-world challenge "
            "into a working demonstration. Centre the image on one bold, source-compatible "
            "prototype concept and the maker's precise gesture that brings it to life. "
            "The prototype must remain an abstract visual symbol unless the source names "
            "a specific thing being built."
        )
    elif is_hackathon:
        hero_concept = (
            "Show one distinctive moment of a maker-focused challenge: a single person "
            "turning a difficult idea into a clear, tangible demonstration. Give the "
            "moment a strong visual metaphor grounded in the published event activity."
        )
    elif any(token in category for token in ("formation", "training", "cours", "education")):
        hero_concept = (
            "One learner is the clear protagonist, visibly mastering the specific skill "
            "described by the source. Capture one expressive, hands-on moment of discovery "
            "and the tangible result of that learning."
        )
    elif any(token in category for token in ("bourse", "scholarship", "grant")):
        hero_concept = (
            "One memorable visual metaphor for an educational opportunity: a single "
            "architectural threshold opening from a quiet foreground into a luminous, "
            "promising space, expressed at a human scale."
        )
    else:
        hero_concept = (
            "Depict the actual activity and outcome described by the source through one "
            "strong, memorable hero subject. Choose a concrete visual metaphor directly "
            "supported by those activities, rather than a generic category symbol."
        )

    return " ".join(
        [
            "Create a premium, stylized 3D editorial campaign key visual with the finish "
            "of a major international event advertisement.",
            "Use a bold sculptural silhouette, expressive perspective, "
            "dramatic depth and a memorable single focal idea.",
            hero_concept,
            f"Use {color_phrase} as a powerful identity accent, balanced by deep plum, "
            "ink and luminous neutral tones selected to make the hero subject stand out.",
            "Compose the scene as a dynamic 16:9 landscape artwork with a clear visual "
            "hierarchy, atmospheric depth, refined materials and confident cinematic light. "
            "Reserve an integrated, visually quiet region for the later poster title.",
            "The image is artwork only: every surface is visually clean and unmarked, "
            "with no lettering, symbols that resemble writing, labels or branding. "
            "Keep the composition elegant, sparse and instantly readable at poster size."
        ]
    )


def _font(size: int, *, bold: bool = False, italic: bool = False) -> ImageFont.FreeTypeFont:
    """Load a scalable Unicode font from system, fontconfig, or Matplotlib locations."""
    style_names = {
        (False, False): "Regular",
        (True, False): "Bold",
        (False, True): "Italic",
        (True, True): "Bold Italic",
    }
    filenames = {
        (False, False): ["Lato-Regular.ttf", "DejaVuSans.ttf", "NotoSans-Regular.ttf", "FreeSans.ttf", "LiberationSans-Regular.ttf"],
        (True, False): ["Lato-Bold.ttf", "DejaVuSans-Bold.ttf", "NotoSans-Bold.ttf", "FreeSansBold.ttf", "LiberationSans-Bold.ttf"],
        (False, True): ["Lato-Italic.ttf", "DejaVuSans-Oblique.ttf", "NotoSans-Italic.ttf", "FreeSansOblique.ttf", "LiberationSans-Italic.ttf"],
        (True, True): ["Lato-BoldItalic.ttf", "DejaVuSans-BoldOblique.ttf", "NotoSans-BoldItalic.ttf", "FreeSansBoldOblique.ttf", "LiberationSans-BoldItalic.ttf"],
    }
    candidates: list[Path] = []
    tried: list[str] = []

    # Explicit directories are useful in minimal containers and managed notebooks.
    roots = [
        Path("/usr/share/fonts/truetype/lato"),
        Path("/usr/share/fonts/truetype/dejavu"),
        Path("/usr/share/fonts/truetype/noto"),
        Path("/usr/share/fonts/truetype/freefont"),
        Path("/usr/share/fonts/truetype/liberation2"),
    ]
    custom_root = os.environ.get("EVENTLINK_FONT_DIR")
    if custom_root:
        roots.insert(0, Path(custom_root).expanduser())
    for root in roots:
        for filename in filenames[(bold, italic)]:
            candidates.append(root / filename)

    # Matplotlib bundles DejaVu Sans independently of OS font packages.
    try:
        import matplotlib
        mpl_fonts = Path(matplotlib.get_data_path()) / "fonts" / "ttf"
        candidates.extend(mpl_fonts / filename for filename in filenames[(bold, italic)])
    except Exception:
        pass

    # Respect fonts installed through fontconfig, including non-Debian layouts.
    fc_match = shutil.which("fc-match")
    if fc_match:
        style = style_names[(bold, italic)]
        for family in ("Lato", "DejaVu Sans", "Noto Sans", "FreeSans", "Liberation Sans"):
            try:
                result = subprocess.run(
                    [fc_match, "-f", "%{file}", f"{family}:style={style}"],
                    check=False, capture_output=True, text=True, timeout=5,
                )
                resolved = result.stdout.strip()
                if result.returncode == 0 and resolved:
                    candidates.append(Path(resolved))
            except (OSError, subprocess.SubprocessError):
                continue

    seen: set[str] = set()
    for path in candidates:
        marker = str(path)
        if marker in seen:
            continue
        seen.add(marker)
        tried.append(marker)
        if not path.is_file():
            continue
        try:
            font = ImageFont.truetype(str(path), size=size)
            # PIL FreeType renders these Latin Extended glyphs without falling
            # back to its tiny bitmap default; all candidate families include them.
            for glyph in "éèêàùçœ’–É":
                font.getmask(glyph)
            return font
        except (OSError, ValueError):
            continue
    raise PosterCompositionError(
        "poster_scalable_unicode_font_unavailable: " + ", ".join(tried)
    )


def _text_width(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont) -> float:
    box = draw.textbbox((0, 0), text, font=font)
    return float(box[2] - box[0])


def _wrap(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.ImageFont,
    max_width: int,
) -> list[str]:
    words = text.split()
    if not words:
        return []
    lines: list[str] = []
    line = ""
    for word in words:
        candidate = f"{line} {word}".strip()
        if _text_width(draw, candidate, font) <= max_width:
            line = candidate
            continue
        if line:
            lines.append(line)
            line = ""
        # Do not allow a long single token to spill outside its box.
        if _text_width(draw, word, font) > max_width:
            chunk = ""
            for char in word:
                if _text_width(draw, chunk + char, font) > max_width and chunk:
                    lines.append(chunk)
                    chunk = char
                else:
                    chunk += char
            line = chunk
        else:
            line = word
    if line:
        lines.append(line)
    return lines


def _draw_wrapped(
    draw: ImageDraw.ImageDraw,
    text: str,
    xy: tuple[int, int],
    font: ImageFont.ImageFont,
    fill: tuple[int, int, int],
    max_width: int,
    *,
    max_lines: int,
    line_gap: int = 8,
    ellipsis: bool = False,
) -> tuple[int, bool]:
    lines = _wrap(draw, text, font, max_width)
    clipped = len(lines) > max_lines
    if clipped and not ellipsis:
        raise PosterCompositionError("poster_text_overflow_requires_review")
    if clipped:
        lines = lines[:max_lines]
        last = lines[-1]
        while last and _text_width(draw, last + "…", font) > max_width:
            last = last[:-1].rstrip()
        lines[-1] = last + "…"
    x, y = xy
    line_height = int(font.size * 1.22)
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        y += line_height + line_gap
    return y, clipped


def _load_approved_eventlink_icon() -> tuple[Image.Image, dict[str, str]]:
    """Load the approved square app-icon signature and verify its provenance."""
    asset_path, asset_type, asset_source = resolve_eventlink_brand_asset()
    provenance_path = asset_path.with_suffix(".provenance.json")
    if not asset_path.is_file() or not provenance_path.is_file():
        raise PosterCompositionError("approved_eventlink_icon_or_provenance_missing")
    try:
        provenance = json.loads(provenance_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise PosterCompositionError("eventlink_icon_provenance_invalid") from exc
    if not isinstance(provenance, dict):
        raise PosterCompositionError("eventlink_icon_provenance_must_be_object")
    if provenance.get("asset_type") != "application_icon_signature":
        raise PosterCompositionError("eventlink_icon_asset_type_not_approved")
    if provenance.get("approved_usage") != "illustration_signature":
        raise PosterCompositionError("eventlink_icon_usage_not_approved")
    asset_sha256 = hashlib.sha256(asset_path.read_bytes()).hexdigest()
    if provenance.get("packaged_sha256") != asset_sha256:
        raise PosterCompositionError("eventlink_icon_sha256_mismatch")
    try:
        with Image.open(asset_path) as opened:
            opened.load()
            icon = opened.copy()
    except OSError as exc:
        raise PosterCompositionError("eventlink_icon_cannot_be_opened") from exc
    return icon, {
        "path": str(asset_path.resolve()),
        "asset_type": asset_type,
        "asset_source": asset_source,
        "usage": "application_icon_signature",
        "sha256": asset_sha256,
        "provenance_sha256": hashlib.sha256(provenance_path.read_bytes()).hexdigest(),
    }


def _palette_for(identity: dict[str, Any]):
    """Derive a legible campaign palette anchored to EventLink's canonical color."""
    accent = tuple(int(channel) for channel in identity["category_color_rgb"])
    background = tuple(max(5, round(channel * 0.22)) for channel in accent)
    secondary = tuple(round(channel + (255 - channel) * 0.48) for channel in accent)
    paper = (246, 243, 237)
    return background, accent, secondary, paper


def _draw_hero_art(
    image: Image.Image, category: str, palette, artwork_path: Path | None = None
) -> str | None:
    """Fill the whole 16:9 campaign canvas with supplied artwork or a quiet fallback."""
    background, accent, secondary, _ = palette
    if artwork_path is not None:
        if not artwork_path.is_file() or artwork_path.stat().st_size == 0:
            raise PosterCompositionError("poster_artwork_file_missing_or_empty")
        try:
            with Image.open(artwork_path) as opened:
                opened.load()
                rgb_artwork = opened.convert("RGB")
                channel_ranges = [high - low for low, high in rgb_artwork.getextrema()]
                channel_stddev = ImageStat.Stat(rgb_artwork).stddev
                if max(channel_ranges, default=0) < 8 or sum(channel_stddev) / 3 < 2.0:
                    raise PosterCompositionError(
                        "poster_artwork_is_degenerate_or_black: "
                        f"channel_ranges={channel_ranges}, stddev={channel_stddev}"
                    )
                artwork = ImageOps.fit(
                    rgb_artwork, CANVAS_SIZE, method=Image.Resampling.LANCZOS
                ).convert("RGBA")
        except PosterCompositionError:
            raise
        except OSError as exc:
            raise PosterCompositionError("poster_artwork_cannot_be_opened") from exc
        image.alpha_composite(artwork)
        return hashlib.sha256(artwork_path.read_bytes()).hexdigest()

    # Honest preview fallback: a restrained category-colored background, never
    # pretending to be a generated event illustration.
    base = Image.new("RGBA", CANVAS_SIZE, (*background, 255))
    pixels = base.load()
    for y in range(CANVAS_SIZE[1]):
        factor = 0.10 * y / max(1, CANVAS_SIZE[1] - 1)
        row_color = tuple(max(0, min(255, round(c * (1 - factor)))) for c in background)
        for x in range(CANVAS_SIZE[0]):
            pixels[x, y] = (*row_color, 255)
    d = ImageDraw.Draw(base, "RGBA")
    d.ellipse((970, 120, 1660, 820), outline=(*secondary, 55), width=5)
    d.ellipse((1080, 220, 1550, 690), outline=(*accent, 100), width=3)
    d.arc((930, 90, 1680, 840), start=195, end=330, fill=(*accent, 130), width=8)
    image.alpha_composite(base)
    return None


def _draw_copy_scrim(image: Image.Image, copy_side: str) -> None:
    """Add a soft dark gradient behind type without creating a hard panel."""
    overlay = Image.new("RGBA", CANVAS_SIZE, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    width = 940
    for step in range(width):
        progress = step / max(1, width - 1)
        alpha = int(224 * ((1.0 - progress) ** 1.7))
        if alpha <= 0:
            continue
        x = step if copy_side == "left" else CANVAS_SIZE[0] - 1 - step
        draw.line((x, 0, x, CANVAS_SIZE[1]), fill=(5, 8, 16, alpha), width=1)
    image.alpha_composite(overlay)


def _short_cta_label(call_to_action: dict[str, str]) -> str:
    label = call_to_action.get("label", "").casefold()
    if "candid" in label or "application" in label or "postul" in label:
        return "CANDIDATER"
    if "rolling" in label or "fil de l" in label:
        return "DÉCOUVRIR"
    return "EN SAVOIR PLUS"


def _draw_campaign_highlights(
    draw: ImageDraw.ImageDraw,
    highlights: tuple[PosterHighlight, ...],
    origin_x: int,
    top: int,
    width: int,
    accent: tuple[int, int, int],
) -> None:
    if not highlights:
        return
    gap = 34
    slot_width = (width - gap * (len(highlights) - 1)) // len(highlights)
    for index, item in enumerate(highlights):
        x = origin_x + index * (slot_width + gap)
        draw.rounded_rectangle((x, top, x + 5, top + 70), radius=2, fill=(*accent, 255))
        value_font = _font(43, bold=True)
        value = item.value
        while _text_width(draw, value, value_font) > slot_width - 22 and value_font.size > 25:
            value_font = _font(value_font.size - 2, bold=True)
        draw.text((x + 18, top - 2), value, font=value_font, fill=(255, 255, 255, 255))
        label_font = _font(14, bold=True)
        label = item.label.upper()
        draw.text((x + 19, top + 49), label, font=label_font, fill=(*accent, 255))


def _draw_campaign_cta(
    draw: ImageDraw.ImageDraw,
    call_to_action: dict[str, str] | None,
    origin_x: int,
    top: int,
    accent: tuple[int, int, int],
    max_width: int,
) -> None:
    if not call_to_action:
        return
    label = _short_cta_label(call_to_action)
    font = _font(17, bold=True)
    host = call_to_action.get("host", "")
    host_font = _font(13)
    label_width = int(_text_width(draw, label, font))
    host_width = int(_text_width(draw, host, host_font)) if host else 0
    total_width = min(max_width, label_width + (host_width + 34 if host else 42) + 48)
    box = (origin_x, top, origin_x + total_width, top + 52)
    draw.rounded_rectangle(box, radius=26, fill=(*accent, 255))
    draw.text((origin_x + 23, top + 15), label, font=font, fill=(255, 255, 255, 255))
    if host and total_width > label_width + host_width + 58:
        split_x = origin_x + 34 + label_width + 12
        draw.line((split_x, top + 12, split_x, top + 40), fill=(255, 255, 255, 150), width=1)
        draw.text((split_x + 12, top + 18), host, font=host_font, fill=(255, 255, 255, 245))


def _validate_artwork_provenance(
    artwork_path: Path | None,
    *,
    opportunity_id: str,
    source_record_sha256: str,
    artwork_prompt_sha256: str,
) -> dict[str, Any]:
    """Verify an existing Z-Image sidecar; flag external art as unverified."""
    if artwork_path is None:
        return {"verified": False, "reason": "no_artwork_file_supplied"}

    sidecar_path = artwork_path.with_suffix(".json")
    if not sidecar_path.is_file():
        return {"verified": False, "reason": "external_artwork_has_no_sidecar"}

    try:
        sidecar = json.loads(sidecar_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise PosterCompositionError("artwork_sidecar_is_invalid") from exc
    if not isinstance(sidecar, dict):
        raise PosterCompositionError("artwork_sidecar_must_be_object")
    if sidecar.get("artifact_type") != "eventlink_poster_text_free_artwork_preview":
        raise PosterCompositionError("artwork_sidecar_has_unrecognized_artifact_type")
    if sidecar.get("status") != "artwork_preview_not_approved":
        raise PosterCompositionError("artwork_sidecar_is_not_an_unapproved_preview")
    if sidecar.get("publication_allowed") is not False:
        raise PosterCompositionError("artwork_sidecar_publication_flag_must_be_false")
    if sidecar.get("opportunity_id") != opportunity_id:
        raise PosterCompositionError("artwork_opportunity_id_mismatch")
    if sidecar.get("source_record_sha256") != source_record_sha256:
        raise PosterCompositionError("artwork_source_record_hash_mismatch")
    if sidecar.get("artwork_prompt_sha256") != artwork_prompt_sha256:
        raise PosterCompositionError("artwork_prompt_hash_does_not_match_poster")
    if Path(str(sidecar.get("output_path", ""))).expanduser().resolve() != artwork_path:
        raise PosterCompositionError("artwork_sidecar_output_path_mismatch")
    actual_hash = hashlib.sha256(artwork_path.read_bytes()).hexdigest()
    if sidecar.get("output_sha256") != actual_hash:
        raise PosterCompositionError("artwork_image_hash_mismatch")
    return {
        "verified": True,
        "poster_metadata_sha256": sidecar.get("poster_metadata_sha256"),
    }




def render_opportunity_poster(
    source_record: dict[str, Any],
    output_path: str | Path,
    *,
    preview_only: bool = True,
    artwork_path: str | Path | None = None,
    overwrite: bool = False,
) -> dict[str, Any]:
    """Render a sparse, event-specific 16:9 campaign poster preview."""
    if not isinstance(preview_only, bool):
        raise PosterCompositionError("preview_only_must_be_boolean")
    if not isinstance(overwrite, bool):
        raise PosterCompositionError("overwrite_must_be_boolean")

    target = Path(output_path).expanduser().resolve()
    if target.suffix.lower() != ".png":
        raise PosterCompositionError("poster_output_must_use_png_extension")
    metadata_path = target.with_suffix(".json")
    artwork_prompt_path = target.with_suffix(".artwork_prompt.txt")
    existing_outputs = [
        path for path in (target, metadata_path, artwork_prompt_path) if path.exists()
    ]
    if existing_outputs and not overwrite:
        raise FileExistsError("poster_output_exists_use_overwrite_to_replace")

    copy = build_poster_copy(source_record)
    identity = resolve_eventlink_visual_identity(source_record)
    layout = _campaign_layout(source_record)
    source_json = json.dumps(
        source_record,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    )
    source_hash = _sha256_text(source_json)
    artwork_prompt = build_poster_artwork_prompt(source_record)
    artwork_prompt_sha256 = _sha256_text(artwork_prompt)
    palette = _palette_for(identity)
    background, accent, secondary, paper = palette

    image = Image.new("RGBA", CANVAS_SIZE, (*background, 255))
    artwork_file = (
        Path(artwork_path).expanduser().resolve()
        if artwork_path is not None
        else None
    )
    if artwork_file is not None and artwork_file == target:
        raise PosterCompositionError("poster_output_must_not_overwrite_its_artwork_input")
    artwork_provenance = _validate_artwork_provenance(
        artwork_file,
        opportunity_id=copy.opportunity_id,
        source_record_sha256=source_hash,
        artwork_prompt_sha256=artwork_prompt_sha256,
    )
    artwork_sha256 = _draw_hero_art(image, copy.category, palette, artwork_file)
    # A restrained color grade carries the exact EventLink category identity
    # into the artwork without forcing a monochrome palette.
    category_wash = Image.new("RGBA", CANVAS_SIZE, (*accent, 18))
    image.alpha_composite(category_wash)
    _draw_copy_scrim(image, layout["copy_side"])
    draw = ImageDraw.Draw(image, "RGBA")

    copy_width = 690
    margin = 88
    copy_x = margin if layout["copy_side"] == "left" else CANVAS_SIZE[0] - margin - copy_width
    category_label = identity["category_label"].upper()
    category_font = _font(19, bold=True)
    draw.text((copy_x, 82), category_label, font=category_font, fill=(*accent, 255))
    draw.rounded_rectangle(
        (copy_x, 119, copy_x + 72, 124), radius=2, fill=(*accent, 255)
    )

    title_font = None
    title_lines = None
    title_width = copy_width - 12
    for size in (68, 64, 60, 56, 52, 48, 44, 40, 36):
        candidate = _font(size, bold=True)
        lines = _wrap(draw, copy.title, candidate, title_width)
        line_height = int(size * 1.12)
        if len(lines) <= 5 and len(lines) * line_height <= 390:
            title_font, title_lines = candidate, lines
            break
    if title_font is None or title_lines is None:
        raise PosterCompositionError("poster_title_does_not_fit_campaign_layout")
    title_end, _ = _draw_wrapped(
        draw,
        copy.title,
        (copy_x, 168),
        title_font,
        (255, 255, 255, 255),
        title_width,
        max_lines=5,
        line_gap=2,
        ellipsis=False,
    )

    organizer_y = title_end + 22
    organizer_font = _font(20)
    organizer = copy.organizer
    organizer_lines = _wrap(draw, organizer, organizer_font, title_width)
    if len(organizer_lines) > 2:
        organizer = organizer_lines[0].rstrip(" .") + "…"
    _draw_wrapped(
        draw,
        organizer,
        (copy_x, organizer_y),
        organizer_font,
        (246, 244, 241, 235),
        title_width,
        max_lines=2,
        line_gap=2,
        ellipsis=True,
    )

    highlights = build_poster_highlights(source_record)
    _draw_campaign_highlights(
        draw, highlights, copy_x, 636, copy_width, accent
    )
    call_to_action = build_poster_call_to_action(source_record)
    _draw_campaign_cta(
        draw, call_to_action, copy_x, 778, accent, copy_width
    )

    app_icon, brand_metadata = _load_approved_eventlink_icon()
    try:
        branded_image = compose_eventlink_logo(
            image,
            app_icon,
            position="bottom-right",
            max_width_ratio=0.060,
            max_height_ratio=0.066,
            margin_ratio=0.035,
            opacity=1.0,
        )
    except LogoCompositionError as exc:
        raise PosterCompositionError(f"eventlink_signature_composition_failed:{exc}") from exc

    target.parent.mkdir(parents=True, exist_ok=True)
    branded_image.convert("RGB").save(target, format="PNG", optimize=True)
    rendered_sha = hashlib.sha256(target.read_bytes()).hexdigest()
    artwork_prompt_path.write_text(artwork_prompt + "\n", encoding="utf-8")

    rendered_highlights = [
        {"value": item.value, "label": item.label} for item in highlights
    ]
    visible_fields = ["title", "eventlink_category", "organizer"]
    if rendered_highlights:
        visible_fields.append("highlights")
    if call_to_action:
        visible_fields.append("call_to_action")

    metadata = {
        "renderer": "eventlink_opportunity_poster",
        "renderer_version": POSTER_RENDERER_VERSION,
        "typography": {
            "font_engine": "Pillow FreeType",
            "font_file": str(_font(12).path),
            "bitmap_fallback_allowed": False,
            "unicode_glyph_validation": "passed",
        },
        "opportunity_id": copy.opportunity_id,
        "status": "preview_not_approved" if preview_only else "rendered_not_approved",
        "approval_required_before_publication": True,
        "source_record_sha256": source_hash,
        "output_path": str(target),
        "output_sha256": rendered_sha,
        "width": CANVAS_SIZE[0],
        "height": CANVAS_SIZE[1],
        "aspect_ratio": "16:9",
        "copy_source_policy": "explicit_source_field_allowlist_only",
        "eventlink_visual_identity": identity,
        "layout_variant": layout["layout_variant"],
        "copy_side": layout["copy_side"],
        "hero_side": layout["hero_side"],
        "visible_copy_fields": visible_fields,
        "rendered_poster_highlights": rendered_highlights,
        "call_to_action": call_to_action,
        "always_rendered_source_values": {
            "opportunity_id": copy.opportunity_id,
            "title": copy.title,
            "category": copy.category,
            "organizer": copy.organizer,
        },
        "available_source_fields_not_printed": [
            {"key": field.key, "label": field.label, "value": field.value}
            for field in copy.details
        ],
        "omitted_source_fields": list(copy.omitted_fields),
        "source_description_rendered": False,
        "full_eligibility_and_detail_policy": "kept_on_eventlink_opportunity_page",
        "visual_artwork": (
            "supplied_text_free_image"
            if artwork_sha256
            else "category_color_campaign_fallback"
        ),
        "artwork_sha256": artwork_sha256,
        "artwork_provenance_verified": artwork_provenance["verified"],
        "artwork_provenance": artwork_provenance,
        "artwork_origin_poster_metadata_sha256": artwork_provenance.get(
            "poster_metadata_sha256"
        ),
        "artwork_prompt_path": str(artwork_prompt_path),
        "artwork_prompt_version": ARTWORK_PROMPT_VERSION,
        "artwork_prompt_sha256": artwork_prompt_sha256,
        "brand_asset": brand_metadata,
        "brand_usage": "application_icon_signature",
        "brand_position": "bottom-right",
        "description_truncated_with_ellipsis": False,
        "detail_values_truncated_with_ellipsis": [],
        "title_truncated": False,
    }
    temporary = metadata_path.with_suffix(metadata_path.suffix + ".tmp")
    temporary.write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    temporary.replace(metadata_path)
    return metadata
