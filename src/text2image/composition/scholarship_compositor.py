"""Deterministic, perspective-correct document and laptop-screen composition.

The generated photograph remains the background. For TI-OPP-001, this module
replaces only the visible paper and display planes with designed, readable UI.
It uses explicit image-space quadrilaterals and preserves the foreground hands
and pen from the original photograph.
"""
from __future__ import annotations

from pathlib import Path
from typing import Iterable

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

# Coordinates are calibrated for the 1024x576 V0.4 TI-OPP-001 background.
PAPER_QUAD = [(363, 220), (602, 255), (447, 550), (204, 476)]
SCREEN_QUAD = [(574, 72), (874, 101), (832, 282), (548, 253)]

FONT_DIR = Path("/usr/share/fonts/truetype/lato")


def _font(name: str, size: int) -> ImageFont.FreeTypeFont:
    """Load a readable font across Kaggle/local runtimes, with a PIL fallback."""
    preferred = FONT_DIR / name
    candidates = [preferred]

    # Kaggle images do not necessarily install Lato or system DejaVu fonts.
    # Matplotlib ships a bundled DejaVu font in standard Kaggle environments.
    try:
        from matplotlib import font_manager
        weight = "bold" if any(tag in name for tag in ("Bold", "Black", "Semibold")) else "regular"
        prop = font_manager.FontProperties(family="DejaVu Sans", weight=weight)
        candidates.append(Path(font_manager.findfont(prop, fallback_to_default=True)))
    except Exception:
        pass

    candidates.extend([
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
        if any(tag in name for tag in ("Bold", "Black", "Semibold"))
        else Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
        Path("/usr/local/share/fonts/DejaVuSans.ttf"),
    ])
    seen = set()
    for candidate in candidates:
        key = str(candidate)
        if key in seen:
            continue
        seen.add(key)
        if candidate.is_file():
            try:
                return ImageFont.truetype(str(candidate), size=size)
            except OSError:
                continue

    # Pillow's bundled bitmap/scalable default is guaranteed to exist.
    try:
        return ImageFont.load_default(size=size)
    except TypeError:  # Compatibility with older Pillow releases.
        return ImageFont.load_default()


def _fit_text(draw: ImageDraw.ImageDraw, xy: tuple[int, int], text: str,
              font: ImageFont.FreeTypeFont, fill, max_width: int) -> None:
    draw.text(xy, text, font=font, fill=fill)


def _draw_field(draw, x, y, label, value="", width=440, label_font=None,
                value_font=None, line=True):
    label_font = label_font or _font("Lato-Bold.ttf", 23)
    value_font = value_font or _font("Lato-Regular.ttf", 25)
    draw.text((x, y), label.upper(), font=label_font, fill=(74, 87, 103))
    if value:
        draw.text((x, y + 31), value, font=value_font, fill=(44, 57, 72))
    if line:
        yy = y + (66 if value else 55)
        draw.line((x, yy, x + width, yy), fill=(177, 187, 197), width=2)


def _make_application_form() -> Image.Image:
    w, h = 1200, 1500
    im = Image.new("RGB", (w, h), (249, 249, 246))
    # Very subtle paper shading and grain, not a flat digital-white rectangle.
    rng = np.random.default_rng(20261228)
    noise = rng.normal(0, 0.65, (h, w)).astype(np.float32)
    arr = np.empty((h, w, 3), dtype=np.uint8)
    base = np.array([249, 249, 246], dtype=np.float32)
    for y in range(h):
        shade = 1.8 * (y / h)
        arr[y] = np.clip(base - shade + noise[y, :, None], 0, 255).astype(np.uint8)
    im = Image.fromarray(arr, "RGB")
    d = ImageDraw.Draw(im)

    navy = (24, 55, 88)
    blue = (42, 86, 125)
    ink = (39, 51, 64)
    muted = (105, 117, 129)
    pale = (226, 233, 239)
    margin = 72

    # Clear, conventional institutional form header.
    d.rectangle((0, 0, w, 190), fill=navy)
    d.rectangle((0, 184, w, 190), fill=(201, 164, 91))
    d.text((margin, 38), "STUDENT FUNDING PROGRAMME", font=_font("Lato-Bold.ttf", 27), fill=(219, 230, 239))
    d.text((margin, 80), "SCHOLARSHIP APPLICATION", font=_font("Lato-Black.ttf", 53), fill=(255, 255, 255))
    d.text((margin, 148), "APPLICATION FORM  /  2027 INTAKE", font=_font("Lato-Bold.ttf", 23), fill=(226, 234, 242))

    # Intro strip and form sections.
    d.text((margin, 220), "Complete all required fields clearly.", font=_font("Lato-Regular.ttf", 23), fill=muted)
    d.rounded_rectangle((margin, 270, w - margin, 326), radius=9, fill=(233, 239, 244))
    d.text((margin + 20, 285), "01   APPLICANT INFORMATION", font=_font("Lato-Black.ttf", 29), fill=navy)

    lab = _font("Lato-Bold.ttf", 22)
    val = _font("Lato-Regular.ttf", 25)
    _draw_field(d, margin, 360, "Full name", width=490, label_font=lab, value_font=val)
    _draw_field(d, 650, 360, "Date of birth", width=478, label_font=lab, value_font=val)
    _draw_field(d, margin, 445, "Email address", width=490, label_font=lab, value_font=val)
    _draw_field(d, 650, 445, "Phone number", width=478, label_font=lab, value_font=val)
    _draw_field(d, margin, 530, "Current institution", width=1056, label_font=lab, value_font=val)
    _draw_field(d, margin, 615, "Programme of study", width=680, label_font=lab, value_font=val)
    _draw_field(d, 825, 615, "Study level", width=303, label_font=lab, value_font=val)

    d.rounded_rectangle((margin, 715, w - margin, 771), radius=9, fill=(233, 239, 244))
    d.text((margin + 20, 730), "02   ACADEMIC BACKGROUND", font=_font("Lato-Black.ttf", 29), fill=navy)
    _draw_field(d, margin, 805, "Most recent qualification", width=1056, label_font=lab, value_font=val)
    _draw_field(d, margin, 890, "Institution attended", width=650, label_font=lab, value_font=val)
    _draw_field(d, 795, 890, "Graduation year", width=333, label_font=lab, value_font=val)

    d.rounded_rectangle((margin, 990, w - margin, 1046), radius=9, fill=(233, 239, 244))
    d.text((margin + 20, 1005), "03   REQUIRED DOCUMENTS", font=_font("Lato-Black.ttf", 29), fill=navy)
    checkbox_font = _font("Lato-Regular.ttf", 23)
    items = [(margin, 1080, "Academic transcript"), (margin + 535, 1080, "Motivation letter"),
             (margin, 1140, "Proof of enrolment"), (margin + 535, 1140, "Identity document")]
    for x, y, text in items:
        d.rounded_rectangle((x, y + 2, x + 27, y + 29), radius=3, outline=blue, width=3)
        d.text((x + 42, y), text, font=checkbox_font, fill=ink)

    d.line((margin, 1220, w - margin, 1220), fill=pale, width=3)
    d.text((margin, 1248), "APPLICANT DECLARATION", font=_font("Lato-Black.ttf", 24), fill=navy)
    d.text((margin, 1290), "I confirm that the information provided is complete and accurate.",
           font=_font("Lato-Regular.ttf", 22), fill=ink)
    d.text((margin, 1370), "Applicant signature", font=lab, fill=muted)
    d.line((margin + 225, 1405, 650, 1405), fill=(150, 160, 170), width=2)
    d.text((790, 1370), "Date", font=lab, fill=muted)
    d.line((850, 1405, w - margin, 1405), fill=(150, 160, 170), width=2)
    return im


def _make_portal_screen() -> Image.Image:
    w, h = 1600, 1000
    im = Image.new("RGB", (w, h), (247, 249, 252))
    d = ImageDraw.Draw(im)
    navy = (25, 57, 91)
    blue = (47, 105, 157)
    ink = (42, 54, 68)
    muted = (105, 118, 133)
    border = (222, 228, 235)
    white = (255, 255, 255)

    # Browser chrome.
    d.rectangle((0, 0, w, 66), fill=(238, 241, 245))
    for i, c in enumerate(((207, 90, 83), (223, 177, 76), (93, 163, 111))):
        d.ellipse((24 + i * 28, 24, 40 + i * 28, 40), fill=c)
    d.rounded_rectangle((145, 14, 1330, 52), radius=15, fill=white, outline=(216, 222, 230), width=2)
    d.text((175, 22), "scholarship-portal  /  application", font=_font("Lato-Regular.ttf", 22), fill=(111, 122, 134))

    # Portal header and main layout.
    d.rectangle((0, 66, w, 176), fill=navy)
    d.text((66, 99), "SCHOLARSHIP PORTAL", font=_font("Lato-Black.ttf", 38), fill=white)
    d.text((1200, 108), "MY ACCOUNT", font=_font("Lato-Bold.ttf", 23), fill=(226, 234, 242))

    d.text((72, 218), "My application", font=_font("Lato-Black.ttf", 42), fill=ink)
    d.text((72, 274), "Complete the details below to continue your application.",
           font=_font("Lato-Regular.ttf", 24), fill=muted)
    d.text((72, 330), "APPLICATION PROGRESS", font=_font("Lato-Bold.ttf", 19), fill=muted)
    d.rounded_rectangle((72, 366, 1515, 386), radius=10, fill=(225, 231, 238))
    d.rounded_rectangle((72, 366, 780, 386), radius=10, fill=blue)
    d.text((1360, 328), "2 OF 4", font=_font("Lato-Bold.ttf", 20), fill=blue)

    # Step navigation.
    d.rounded_rectangle((68, 425, 420, 925), radius=14, fill=white, outline=border, width=2)
    steps = [("1", "Personal profile", True), ("2", "Application details", True),
             ("3", "Upload documents", False), ("4", "Review & submit", False)]
    for idx, (num, label, done) in enumerate(steps):
        yy = 470 + idx * 105
        fill = blue if idx == 1 else ((75, 139, 112) if done else (235, 239, 243))
        tfill = white if (idx == 1 or done) else muted
        d.ellipse((96, yy, 142, yy + 46), fill=fill)
        d.text((111, yy + 8), num, font=_font("Lato-Bold.ttf", 24), fill=tfill)
        d.text((160, yy + 8), label, font=_font("Lato-Bold.ttf", 22 if idx == 1 else 20), fill=ink if idx == 1 else muted)

    # Form panel.
    d.rounded_rectangle((455, 425, 1530, 925), radius=14, fill=white, outline=border, width=2)
    d.text((505, 464), "Application details", font=_font("Lato-Black.ttf", 30), fill=ink)
    d.text((505, 510), "Tell us about the programme you wish to pursue.",
           font=_font("Lato-Regular.ttf", 21), fill=muted)

    def screen_field(x, y, label, placeholder, width=440):
        d.text((x, y), label, font=_font("Lato-Bold.ttf", 19), fill=(73, 86, 101))
        d.rounded_rectangle((x, y + 32, x + width, y + 83), radius=7, fill=white, outline=(202, 211, 220), width=2)
        d.text((x + 15, y + 45), placeholder, font=_font("Lato-Regular.ttf", 19), fill=(137, 148, 159))

    screen_field(505, 570, "Programme applied for", "Select a programme", 445)
    screen_field(1000, 570, "Intended institution", "Enter institution name", 470)
    screen_field(505, 700, "Study level", "Undergraduate", 445)
    screen_field(1000, 700, "Intended start year", "2027", 470)

    d.rounded_rectangle((505, 820, 1470, 884), radius=9, fill=(239, 245, 249), outline=(218, 229, 237), width=2)
    d.text((530, 839), "NEXT STEP", font=_font("Lato-Bold.ttf", 18), fill=blue)
    d.text((675, 836), "Upload your transcript and motivation letter", font=_font("Lato-Semibold.ttf", 21), fill=ink)
    d.rounded_rectangle((1298, 942, 1515, 990), radius=8, fill=blue)
    d.text((1335, 952), "SAVE & CONTINUE", font=_font("Lato-Bold.ttf", 18), fill=white)

    return im


def _warp(asset: Image.Image, quad: Iterable[tuple[float, float]], size: tuple[int, int]) -> np.ndarray:
    src = np.array([[0, 0], [asset.width - 1, 0], [asset.width - 1, asset.height - 1], [0, asset.height - 1]], dtype=np.float32)
    dst = np.array(list(quad), dtype=np.float32)
    matrix = cv2.getPerspectiveTransform(src, dst)
    return cv2.warpPerspective(np.array(asset.convert("RGB")), matrix, size,
                               flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT)


def _polygon_mask(size: tuple[int, int], points: list[tuple[int, int]], blur: float = 1.0) -> np.ndarray:
    mask = np.zeros((size[1], size[0]), dtype=np.uint8)
    cv2.fillPoly(mask, [np.array(points, dtype=np.int32)], 255)
    if blur:
        mask = cv2.GaussianBlur(mask, (0, 0), blur)
    return mask.astype(np.float32) / 255.0


def _blend_warp(base: np.ndarray, warped: np.ndarray, quad, opacity: float = 1.0) -> np.ndarray:
    h, w = base.shape[:2]
    coverage = _polygon_mask((w, h), quad, blur=0.8) * opacity
    a = coverage[..., None]
    return np.clip(base.astype(np.float32) * (1 - a) + warped.astype(np.float32) * a, 0, 255).astype(np.uint8)


def composite_scholarship_application(source: Image.Image) -> Image.Image:
    """Replace the paper and laptop display on the calibrated V0.4 image."""
    if source.size != (1024, 576):
        raise ValueError(f"TI-OPP-001 compositor expects 1024x576, got {source.size}")
    base = np.array(source.convert("RGB"))

    # Screen first, then paper. The original foreground hand/pen is restored last.
    screen = _warp(_make_portal_screen(), SCREEN_QUAD, (source.width, source.height))
    base = _blend_warp(base, screen, SCREEN_QUAD, opacity=0.975)

    paper = _warp(_make_application_form(), PAPER_QUAD, (source.width, source.height))
    # Preserve soft contact shadows along the page edge.
    shadow_mask = _polygon_mask((source.width, source.height), PAPER_QUAD, blur=5.0)
    shadow_mask = np.roll(shadow_mask, 2, axis=0) * 0.14
    base = (base.astype(np.float32) * (1.0 - shadow_mask[..., None])).clip(0, 255).astype(np.uint8)
    base = _blend_warp(base, paper, PAPER_QUAD, opacity=1.0)

    # Preserve skin regions from the original photograph. Color segmentation is
    # restricted to two manually bounded hand ROIs so the paper and desk are not
    # mistaken for foreground objects.
    original = np.array(source.convert("RGB"), dtype=np.uint8)
    hsv = cv2.cvtColor(original, cv2.COLOR_RGB2HSV)
    foreground = np.zeros((source.height, source.width), dtype=np.uint8)
    for x1, y1, x2, y2 in ((0, 300, 330, 445), (460, 380, 610, 576)):
        roi = hsv[y1:y2, x1:x2]
        skin_a = cv2.inRange(roi, np.array([0, 65, 40], np.uint8), np.array([30, 255, 255], np.uint8))
        skin_b = cv2.inRange(roi, np.array([170, 65, 40], np.uint8), np.array([180, 255, 255], np.uint8))
        # Keep only clearly skin-coloured pixels; broad closing would pull
        # generated paper marks into the hand mask and resurrect pseudo-text.
        mask = cv2.bitwise_or(skin_a, skin_b)
        mask = cv2.dilate(mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)), iterations=1)
        foreground[y1:y2, x1:x2] = np.maximum(foreground[y1:y2, x1:x2], mask)

    # Retain the original narrow pen shaft above the right hand.
    pen = np.zeros_like(foreground)
    pen_points = np.array([(526, 414), (539, 386), (553, 357), (568, 330)], dtype=np.int32)
    cv2.polylines(pen, [pen_points], False, 255, thickness=7, lineType=cv2.LINE_AA)
    foreground = cv2.bitwise_or(foreground, pen)
    foreground = cv2.GaussianBlur(foreground, (0, 0), 1.15).astype(np.float32) / 255.0
    base = np.clip(base.astype(np.float32) * (1 - foreground[..., None]) +
                   original.astype(np.float32) * foreground[..., None], 0, 255).astype(np.uint8)

    return Image.fromarray(base, "RGB")


def composite_file(input_path: str | Path, output_path: str | Path) -> Path:
    source = Image.open(input_path).convert("RGB")
    result = composite_scholarship_application(source)
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    result.save(output, format="PNG", optimize=True)
    return output


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="Original generated PNG")
    parser.add_argument("output", help="Composited PNG destination")
    args = parser.parse_args()
    print(composite_file(args.input, args.output))
