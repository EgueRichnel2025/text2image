#!/usr/bin/env python3
"""Ensure scalable Unicode fonts exist before rendering an EventLink poster."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from text2image.composition.opportunity_poster import PosterCompositionError, _font  # noqa: E402

_REQUIRED_STYLES = (
    (False, False, "regular"),
    (True, False, "bold"),
    (False, True, "italic"),
    (True, True, "bold_italic"),
)


def _resolve_all_styles() -> dict[str, str]:
    resolved: dict[str, str] = {}
    errors: list[str] = []
    for bold, italic, label in _REQUIRED_STYLES:
        try:
            font = _font(20, bold=bold, italic=italic)
            font_path = getattr(font, "path", None)
            if not font_path or not Path(str(font_path)).is_file():
                raise PosterCompositionError("resolved_font_has_no_existing_file_path")
            resolved[label] = str(Path(str(font_path)).resolve())
        except PosterCompositionError as exc:
            errors.append(f"{label}: {exc}")
    if errors:
        raise PosterCompositionError("poster_font_preflight_failed: " + " | ".join(errors))
    return resolved


def _install_system_fonts() -> None:
    apt_get = shutil.which("apt-get")
    if not apt_get:
        raise RuntimeError("No apt-get was found and no scalable Unicode fonts are installed.")
    if hasattr(os, "geteuid") and os.geteuid() != 0:
        raise RuntimeError("System fonts are missing and apt-get requires root privileges.")
    env = dict(os.environ)
    env["DEBIAN_FRONTEND"] = "noninteractive"
    subprocess.run([apt_get, "update", "-qq"], check=True, env=env, timeout=600)
    subprocess.run(
        [apt_get, "install", "-y", "-qq", "--no-install-recommends", "fonts-lato", "fonts-dejavu-core"],
        check=True, env=env, timeout=600,
    )
    fc_cache = shutil.which("fc-cache")
    if fc_cache:
        subprocess.run([fc_cache, "-f"], check=False, capture_output=True, text=True, timeout=60)


def ensure_poster_fonts() -> dict[str, str]:
    try:
        return _resolve_all_styles()
    except PosterCompositionError as initial_error:
        print("No complete system/Matplotlib font set was found; installing Lato and DejaVu Sans.")
        try:
            _install_system_fonts()
        except Exception as install_error:
            raise RuntimeError(
                "EventLink poster font setup failed before model download. "
                f"Initial scan: {initial_error}. Font installation: {type(install_error).__name__}: {install_error}"
            ) from install_error
        try:
            return _resolve_all_styles()
        except PosterCompositionError as final_error:
            raise RuntimeError(
                "Fonts were installed but a complete scalable Unicode family is still unavailable: "
                f"{final_error}"
            ) from final_error


def main() -> int:
    resolved = ensure_poster_fonts()
    print("EVENTLINK POSTER FONT PREFLIGHT: OK")
    print(json.dumps(resolved, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
