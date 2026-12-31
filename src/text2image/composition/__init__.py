"""Deterministic compositing stack package."""

from .opportunity_poster import (
    PosterCompositionError,
    build_poster_copy,
    build_poster_artwork_prompt,
    render_opportunity_poster,
)
from .branding import (
    LogoCompositionError,
    compose_approved_artifact_logo,
    compose_eventlink_logo,
)

__all__ = [
    "PosterCompositionError",
    "build_poster_copy",
    "build_poster_artwork_prompt",
    "render_opportunity_poster",
    "LogoCompositionError",
    "compose_approved_artifact_logo",
    "compose_eventlink_logo",
]
