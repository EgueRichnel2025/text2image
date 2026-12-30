"""Deterministic compositing stack package."""

from .branding import (
    LogoCompositionError,
    compose_approved_artifact_logo,
    compose_eventlink_logo,
)

__all__ = [
    "LogoCompositionError",
    "compose_approved_artifact_logo",
    "compose_eventlink_logo",
]
