#!/usr/bin/env python3
"""Create a CPU-only local repair candidate from the archived TI-OPP-005 V0.1 image.

The source image is never overwritten. The repaired raw PNG and the EventLink-signed
PNG are emitted separately, together with provenance metadata. This is an experimental
visual repair; it does not establish factual or publication approval.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from text2image.composition.branding import (  # noqa: E402
    DEFAULT_EVENTLINK_APP_ICON,
    compose_eventlink_logo,
)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def round_rect(
    canvas: np.ndarray,
    p1: tuple[int, int],
    p2: tuple[int, int],
    color: tuple[int, int, int],
    thickness: int = -1,
    radius: int = 5,
) -> None:
    """Draw an anti-aliased rounded rectangle in OpenCV BGR space."""
    x1, y1 = p1
    x2, y2 = p2
    radius = max(1, min(radius, (x2 - x1) // 2, (y2 - y1) // 2))
    if thickness < 0:
        cv2.rectangle(canvas, (x1 + radius, y1), (x2 - radius, y2), color, -1, cv2.LINE_AA)
        cv2.rectangle(canvas, (x1, y1 + radius), (x2, y2 - radius), color, -1, cv2.LINE_AA)
        centers = (
            (x1 + radius, y1 + radius),
            (x2 - radius, y1 + radius),
            (x1 + radius, y2 - radius),
            (x2 - radius, y2 - radius),
        )
        for center in centers:
            cv2.circle(canvas, center, radius, color, -1, cv2.LINE_AA)
        return

    cv2.line(canvas, (x1 + radius, y1), (x2 - radius, y1), color, thickness, cv2.LINE_AA)
    cv2.line(canvas, (x1 + radius, y2), (x2 - radius, y2), color, thickness, cv2.LINE_AA)
    cv2.line(canvas, (x1, y1 + radius), (x1, y2 - radius), color, thickness, cv2.LINE_AA)
    cv2.line(canvas, (x2, y1 + radius), (x2, y2 - radius), color, thickness, cv2.LINE_AA)
    centers = (
        (x1 + radius, y1 + radius),
        (x2 - radius, y1 + radius),
        (x1 + radius, y2 - radius),
        (x2 - radius, y2 - radius),
    )
    for center in centers:
        cv2.circle(canvas, center, radius, color, thickness, cv2.LINE_AA)


def _rebuild_left_monitor(image: np.ndarray) -> np.ndarray:
    """Restore the small edge monitor partly occluded by the removed robot."""
    height, width = image.shape[:2]
    monitor = image.copy()
    round_rect(monitor, (-8, 276), (91, 369), (230, 190, 40), -1, 9)
    round_rect(monitor, (-4, 280), (87, 365), (82, 63, 20), -1, 6)
    round_rect(monitor, (1, 286), (81, 357), (63, 43, 14), -1, 3)
    cv2.line(monitor, (51, 292), (51, 351), (137, 116, 42), 1, cv2.LINE_AA)

    left_bars = (
        (36, 297, (232, 200, 48)),
        (31, 305, (183, 110, 220)),
        (42, 313, (232, 200, 48)),
        (27, 321, (232, 200, 48)),
        (39, 329, (232, 200, 48)),
        (30, 337, (183, 110, 220)),
    )
    for end_x, y, color in left_bars:
        round_rect(monitor, (5, y), (end_x, y + 3), color, -1, 2)

    for index, bar_width in enumerate((18, 24, 15, 22, 12)):
        y = 296 + index * 10
        color = (183, 110, 220) if index == 2 else (231, 200, 50)
        round_rect(monitor, (57, y), (57 + bar_width, y + 3), color, -1, 2)

    monitor = cv2.GaussianBlur(monitor, (0, 0), 0.45)
    alpha = np.zeros((height, width), dtype=np.float32)
    cv2.rectangle(alpha, (0, 276), (90, 369), 1.0, -1)
    alpha = cv2.GaussianBlur(alpha, (0, 0), 1.0)[..., None]
    result = (
        monitor.astype(np.float32) * alpha + image.astype(np.float32) * (1.0 - alpha)
    ).clip(0, 255).astype(np.uint8)

    glow = np.zeros_like(result)
    cv2.rectangle(glow, (0, 277), (89, 368), (80, 225, 244), 2, cv2.LINE_AA)
    glow = cv2.GaussianBlur(glow, (0, 0), 3.0)
    return cv2.addWeighted(result, 1.0, glow, 0.035, 0)


def _repair_wall_transition(image: np.ndarray) -> np.ndarray:
    """Continue the clean blue wall texture into the area previously covered by the robot."""
    height, width = image.shape[:2]
    if width < 150 or height < 280:
        return image
    # The donor patch is an unobstructed section of the same blue wall, just to the right.
    donor = image[220:276, 72:137].copy()
    mask = np.full(donor.shape[:2], 255, dtype=np.uint8)
    # Blend the donor into the former robot shoulder area, avoiding the nearby man's head.
    try:
        return cv2.seamlessClone(donor, image, mask, (32, 248), cv2.NORMAL_CLONE)
    except cv2.error:
        # Keep the inpainted original rather than failing the entire repair if cloning is unsupported.
        return image


def _abstract_top_monitor_ui(width: int = 220, height: int = 150) -> np.ndarray:
    """Create a dark dashboard with icons, a trend and bars, but no text."""
    canvas = np.zeros((height, width, 3), dtype=np.uint8)
    for y in range(height):
        t = y / max(1, height - 1)
        color = np.array([46, 31, 17]) * (1.0 - t) + np.array([62, 40, 21]) * t
        canvas[y, :, :] = color.astype(np.uint8)
    for x, color in ((13, (183, 110, 214)), (23, (235, 210, 55)), (33, (235, 210, 55))):
        cv2.circle(canvas, (x, 13), 3, color, -1, cv2.LINE_AA)
    round_rect(canvas, (47, 10), (207, 16), (110, 96, 59), -1, 3)
    round_rect(canvas, (12, 29), (67, 135), (80, 66, 34), 1, 5)
    round_rect(canvas, (77, 29), (145, 135), (80, 66, 34), 1, 5)
    round_rect(canvas, (155, 29), (208, 135), (80, 66, 34), 1, 5)
    # Small signal bars.
    for i, bar_w in enumerate((35, 44, 28, 39, 31, 42)):
        y = 43 + i * 13
        color = (183, 110, 214) if i in (1, 4) else (235, 210, 55)
        round_rect(canvas, (19, y), (19 + bar_w, y + 5), color, -1, 2)
    # Central rising chart.
    pts = np.array([(87, 105), (101, 85), (116, 91), (133, 57)], dtype=np.int32)
    cv2.polylines(canvas, [pts], False, (187, 120, 220), 2, cv2.LINE_AA)
    for point in pts:
        cv2.circle(canvas, tuple(point), 3, (218, 155, 236), -1, cv2.LINE_AA)
    for i, h in enumerate((22, 35, 28, 49, 60)):
        x = 86 + i * 11
        cv2.rectangle(canvas, (x, 125 - h), (x + 6, 125), (224, 195, 55), -1, cv2.LINE_AA)
    # Right-side donut.
    cv2.circle(canvas, (181, 70), 19, (224, 195, 55), 5, cv2.LINE_AA)
    cv2.ellipse(canvas, (181, 70), (19, 19), -90, 0, 230, (184, 110, 220), 5, cv2.LINE_AA)
    glow = cv2.GaussianBlur(canvas, (0, 0), 2.0)
    return cv2.addWeighted(canvas, 0.88, glow, 0.12, 0)


def _abstract_upper_right_wall_ui(width: int = 220, height: int = 145) -> np.ndarray:
    """Create a text-free dashboard for the upper-right wall display."""
    canvas = np.zeros((height, width, 3), dtype=np.uint8)
    for y in range(height):
        t = y / max(1, height - 1)
        color = np.array([47, 31, 15]) * (1.0 - t) + np.array([66, 43, 21]) * t
        canvas[y, :, :] = color.astype(np.uint8)

    # Header: status dots and a single quiet divider, not a text-like label.
    for x, color in ((15, (183, 110, 214)), (26, (235, 210, 55)), (37, (235, 210, 55))):
        cv2.circle(canvas, (x, 13), 3, color, -1, cv2.LINE_AA)
    cv2.line(canvas, (54, 13), (205, 13), (105, 91, 56), 3, cv2.LINE_AA)

    # Left card: balanced bars and a smooth trend line instead of pseudo-text rows.
    round_rect(canvas, (10, 27), (133, 133), (86, 68, 34), 1, 5)
    for index, bar_h in enumerate((28, 43, 35, 60, 49, 73)):
        x = 22 + index * 17
        cv2.rectangle(
            canvas, (x, 119 - bar_h), (x + 9, 119),
            (224, 195, 55) if index % 2 == 0 else (69, 207, 226),
            -1, cv2.LINE_AA,
        )
    points = np.array([(20, 80), (43, 68), (66, 74), (88, 54), (111, 60)], dtype=np.int32)
    cv2.polylines(canvas, [points], False, (187, 120, 220), 2, cv2.LINE_AA)
    for point in points:
        cv2.circle(canvas, tuple(point), 3, (220, 154, 232), -1, cv2.LINE_AA)

    # Right card: a large segmented ring and two small data markers.
    round_rect(canvas, (143, 27), (210, 133), (86, 68, 34), 1, 5)
    cv2.circle(canvas, (176, 73), 24, (66, 202, 225), 6, cv2.LINE_AA)
    cv2.ellipse(canvas, (176, 73), (24, 24), -90, 0, 225, (184, 110, 220), 6, cv2.LINE_AA)
    cv2.ellipse(canvas, (176, 73), (14, 14), 0, 40, 165, (224, 195, 55), 3, cv2.LINE_AA)
    round_rect(canvas, (157, 111), (171, 115), (69, 207, 226), -1, 2)
    round_rect(canvas, (179, 111), (196, 115), (187, 120, 220), -1, 2)

    glow = cv2.GaussianBlur(canvas, (0, 0), 2.0)
    return cv2.addWeighted(canvas, 0.88, glow, 0.12, 0)


def _abstract_right_monitor_ui(width: int = 220, height: int = 135) -> np.ndarray:
    """Create a dark cyan/pink dashboard consistent with the other screens, without text."""
    canvas = np.zeros((height, width, 3), dtype=np.uint8)
    for y in range(height):
        t = y / max(1, height - 1)
        color = np.array([58, 35, 17]) * (1.0 - t) + np.array([72, 47, 22]) * t
        canvas[y, :, :] = color.astype(np.uint8)

    # Slim header and a subtle cyan separator; no labels or faux writing.
    for x, color in ((13, (183, 110, 214)), (23, (235, 210, 55)), (33, (235, 210, 55))):
        cv2.circle(canvas, (x, 13), 3, color, -1, cv2.LINE_AA)
    round_rect(canvas, (47, 10), (207, 16), (110, 96, 59), -1, 3)
    cv2.line(canvas, (108, 28), (108, 119), (85, 83, 43), 1, cv2.LINE_AA)

    # Left panel: compact horizontal signal bars.
    for i, bar_w in enumerate((56, 43, 64, 49, 35, 57)):
        y = 36 + i * 13
        color = (183, 110, 214) if i in (1, 4) else (225, 211, 73)
        round_rect(canvas, (17, y), (17 + bar_w, y + 5), color, -1, 2)

    # Right panel: trend line, compact columns and a ring indicator.
    pts = np.array([(120, 87), (137, 68), (153, 76), (181, 43)], dtype=np.int32)
    cv2.polylines(canvas, [pts], False, (187, 120, 220), 2, cv2.LINE_AA)
    for point in pts:
        cv2.circle(canvas, tuple(point), 3, (220, 154, 232), -1, cv2.LINE_AA)
    for i, bar_h in enumerate((17, 25, 21, 34)):
        x = 119 + i * 12
        cv2.rectangle(canvas, (x, 119 - bar_h), (x + 7, 119), (224, 195, 55), -1, cv2.LINE_AA)
    cv2.circle(canvas, (190, 99), 10, (225, 211, 73), 3, cv2.LINE_AA)

    glow = cv2.GaussianBlur(canvas, (0, 0), 2.0)
    return cv2.addWeighted(canvas, 0.88, glow, 0.12, 0)


def _project_screen(
    image: np.ndarray,
    ui: np.ndarray,
    quad: list[tuple[int, int]],
    opacity: float = 0.96,
    feather: float = 0.65,
) -> np.ndarray:
    """Project a designed interface into a screen quadrilateral with a soft edge."""
    height, width = image.shape[:2]
    ui_h, ui_w = ui.shape[:2]
    src = np.float32([[0, 0], [ui_w - 1, 0], [ui_w - 1, ui_h - 1], [0, ui_h - 1]])
    dst = np.float32(quad)
    transform = cv2.getPerspectiveTransform(src, dst)
    warped = cv2.warpPerspective(ui, transform, (width, height), flags=cv2.INTER_CUBIC)
    alpha = cv2.warpPerspective(
        np.full((ui_h, ui_w), 255, dtype=np.uint8), transform, (width, height), flags=cv2.INTER_CUBIC
    )
    if feather > 0:
        alpha = cv2.GaussianBlur(alpha, (0, 0), feather)
    alpha = alpha.astype(np.float32)[..., None] / 255.0
    alpha *= float(opacity)
    return (warped.astype(np.float32) * alpha + image.astype(np.float32) * (1.0 - alpha)).clip(0, 255).astype(np.uint8)


def _abstract_laptop_ui(width: int = 260, height: int = 160) -> np.ndarray:
    """Create non-semantic dashboard graphics; deliberately no text or numerals."""
    canvas = np.zeros((height, width, 3), dtype=np.uint8)
    for y in range(height):
        ratio = y / max(1, height - 1)
        color = np.array([48, 30, 14]) * (1.0 - ratio) + np.array([64, 39, 17]) * ratio
        canvas[y, :, :] = color.astype(np.uint8)

    for x, color in (
        (14, (183, 110, 214)),
        (23, (235, 210, 55)),
        (32, (235, 210, 55)),
    ):
        cv2.circle(canvas, (x, 13), 3, color, -1, cv2.LINE_AA)
    round_rect(canvas, (45, 10), (243, 16), (132, 111, 57), -1, 3)
    round_rect(canvas, (12, 27), (77, 145), (91, 73, 34), 1, 5)
    round_rect(canvas, (86, 27), (181, 145), (91, 73, 34), 1, 5)
    round_rect(canvas, (190, 27), (247, 145), (91, 73, 34), 1, 5)

    for index, bar_width in enumerate((48, 36, 53, 42, 30, 50, 39)):
        y = 43 + index * 13
        color = (183, 110, 214) if index in (1, 5) else (230, 205, 55)
        round_rect(canvas, (20, y), (20 + bar_width, y + 5), color, -1, 2)

    for index, bar_height in enumerate((28, 47, 37, 65, 52, 76)):
        x = 99 + index * 12
        cv2.rectangle(
            canvas,
            (x, 125 - bar_height // 2),
            (x + 7, 125),
            (224, 195, 55),
            -1,
            cv2.LINE_AA,
        )
    points = np.array([(100, 87), (126, 75), (151, 80), (176, 49)], dtype=np.int32)
    cv2.polylines(canvas, [points], False, (187, 120, 220), 2, cv2.LINE_AA)
    for point in points:
        cv2.circle(canvas, tuple(point), 3, (218, 155, 236), -1, cv2.LINE_AA)

    cv2.circle(canvas, (218, 65), 23, (202, 171, 66), 6, cv2.LINE_AA)
    cv2.ellipse(canvas, (218, 65), (23, 23), -90, 0, 230, (184, 110, 220), 6, cv2.LINE_AA)
    for y, bar_width, color in (
        (104, 32, (228, 200, 50)),
        (116, 23, (184, 110, 220)),
        (128, 27, (228, 200, 50)),
    ):
        round_rect(canvas, (199, y), (199 + bar_width, y + 4), color, -1, 2)

    glow = cv2.GaussianBlur(canvas, (0, 0), 2.0)
    return cv2.addWeighted(canvas, 0.88, glow, 0.12, 0)


def repair_image(source: np.ndarray) -> np.ndarray:
    """Remove the left-edge robot and replace laptop pseudo-code with abstract UI."""
    if source.ndim != 3 or source.shape[2] != 3:
        raise ValueError("source_must_be_three_channel_bgr")
    height, width = source.shape[:2]
    if (width, height) != (1024, 576):
        raise ValueError("ti_opp_005_v0_1_expected_1024x576")

    mask = np.zeros((height, width), dtype=np.uint8)
    robot = np.array(
        [[
            (0, 151), (9, 146), (21, 148), (34, 154), (45, 168),
            (52, 185), (54, 205), (50, 221), (56, 234), (64, 247),
            (66, 261), (65, 277), (53, 291), (55, 311), (56, 329),
            (50, 338), (0, 338),
        ]],
        dtype=np.int32,
    )
    cv2.fillPoly(mask, robot, 255)
    mask = cv2.dilate(
        mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)), iterations=1
    )
    result = cv2.inpaint(source, mask, 9, cv2.INPAINT_TELEA)

    edge_mask = np.zeros((height, width), dtype=np.uint8)
    cv2.ellipse(edge_mask, (60, 241), (8, 17), -8, 0, 360, 255, -1)
    edge_mask = cv2.dilate(
        edge_mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)), iterations=1
    )
    result = cv2.inpaint(result, edge_mask, 7, cv2.INPAINT_TELEA)
    result = _repair_wall_transition(result)
    result = _rebuild_left_monitor(result)

    # Harmonize both background monitors: retain each screen frame and only replace its display area.
    result = _project_screen(
        result, _abstract_top_monitor_ui(),
        [(75, 89), (238, 91), (235, 203), (76, 201)],
    )
    result = _project_screen(
        result, _abstract_right_monitor_ui(),
        [(891, 285), (1007, 287), (1005, 350), (891, 348)],
        opacity=1.0,
    )
    result = _project_screen(
        result, _abstract_upper_right_wall_ui(),
        [(807, 77), (979, 79), (976, 200), (806, 198)],
        opacity=1.0,
        feather=0.22,
    )

    ui = _abstract_laptop_ui()
    source_quad = np.float32([[0, 0], [259, 0], [259, 159], [0, 159]])
    target_quad = np.float32([[438, 389], [564, 392], [557, 464], [431, 461]])
    transform = cv2.getPerspectiveTransform(source_quad, target_quad)
    warped = cv2.warpPerspective(ui, transform, (width, height), flags=cv2.INTER_CUBIC)
    alpha = cv2.warpPerspective(
        np.full((160, 260), 255, dtype=np.uint8),
        transform,
        (width, height),
        flags=cv2.INTER_CUBIC,
    )
    alpha = cv2.GaussianBlur(alpha, (0, 0), 0.8).astype(np.float32)[..., None] / 255.0
    return (
        warped.astype(np.float32) * alpha + result.astype(np.float32) * (1.0 - alpha)
    ).clip(0, 255).astype(np.uint8)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True, help="Original V0.1 raw PNG.")
    parser.add_argument("--output", type=Path, required=True, help="Branded experimental PNG.")
    parser.add_argument(
        "--logo", type=Path, default=DEFAULT_EVENTLINK_APP_ICON,
        help="Official square EventLink app icon.",
    )
    parser.add_argument("--force", action="store_true", help="Allow replacing output files.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    source_path = args.input.expanduser().resolve()
    output_path = args.output.expanduser().resolve()
    logo_path = args.logo.expanduser().resolve()
    raw_output = output_path.with_name(f"{output_path.stem}_raw{output_path.suffix}")
    metadata_path = output_path.with_suffix(".json")
    for required in (source_path, logo_path):
        if not required.is_file():
            raise FileNotFoundError(required)
    if not args.force and any(path.exists() for path in (output_path, raw_output, metadata_path)):
        raise FileExistsError("output_exists_use_--force_to_replace")

    source = cv2.imread(str(source_path), cv2.IMREAD_COLOR)
    if source is None:
        raise ValueError("input_image_cannot_be_decoded")
    repaired = repair_image(source)
    raw_output.parent.mkdir(parents=True, exist_ok=True)
    if not cv2.imwrite(str(raw_output), repaired):
        raise OSError("raw_output_write_failed")

    with Image.open(raw_output) as raw_image:
        raw_image.load()
        with Image.open(logo_path) as logo_image:
            logo_image.load()
            branded = compose_eventlink_logo(
                raw_image.copy(),
                logo_image.copy(),
                position="bottom-right",
                max_width_ratio=0.085,
                max_height_ratio=0.10,
                margin_ratio=0.03,
                opacity=1.0,
            )
    branded.save(output_path, format="PNG")

    metadata: dict[str, Any] = {
        "opportunity_id": "TI-OPP-005",
        "version": "v0.1-cpu-local-repair-experimental-v3.1",
        "status": "research_baseline_not_approved",
        "publication_ready": False,
        "human_visual_review": "required_not_performed",
        "factual_review": "required_not_performed",
        "processing": "opencv_cpu_inpaint_and_deterministic_vector_ui",
        "model_inference": False,
        "gpu_used": False,
        "training_performed": False,
        "source_path": str(source_path),
        "source_sha256": sha256_file(source_path),
        "raw_output_path": str(raw_output),
        "raw_output_sha256": sha256_file(raw_output),
        "branded_output_path": str(output_path),
        "branded_output_sha256": sha256_file(output_path),
        "logo_path": str(logo_path),
        "logo_sha256": sha256_file(logo_path),
        "dimensions": [1024, 576],
        "changes": [
            "removed_left_edge_robot_with_local_cpu_inpainting",
            "reconstructed_occluded_left_monitor_with_abstract_non_textual_ui",
            "smoothed_wall_texture_transition_at_removed_robot_boundary",
            "replaced_background_monitor_pseudo_text_with_abstract_dashboards",
            "replaced_upper_right_wall_monitor_rows_with_abstract_graphics",
            "expanded_upper_right_screen_mask_to_remove_residual_source_pixels",
            "replaced_laptop_pseudo_code_with_abstract_dashboard_graphics",
            "reapplied_official_eventlink_app_icon_signature_bottom_right",
        ],
    }
    metadata_path.write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(metadata, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise
