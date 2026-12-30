"""End-to-end orchestration for EventLink opportunity visuals."""

from .review import FactualReviewError, record_factual_review, validate_factual_approval
from .image_review import ImageReviewError, record_image_review, validate_image_review
from .orchestrator import (
    PipelineExecutionError,
    PlanningResult,
    plan_opportunity,
)
from .source import (
    build_planner_input,
    load_opportunity_record,
    normalize_opportunity,
)

_APPROVED_RUN_EXPORTS = {
    "ApprovedVisualRunError",
    "preflight_approved_visual_run",
    "run_approved_visual_pipeline",
}

__all__ = [
    "FactualReviewError",
    "ImageReviewError",
    "ApprovedVisualRunError",
    "PipelineExecutionError",
    "record_factual_review",
    "validate_factual_approval",
    "record_image_review",
    "validate_image_review",
    "preflight_approved_visual_run",
    "run_approved_visual_pipeline",
    "PlanningResult",
    "build_planner_input",
    "load_opportunity_record",
    "normalize_opportunity",
    "plan_opportunity",
]


def __getattr__(name: str):
    """Load the approved GPU runner lazily to avoid composition import cycles."""
    if name in _APPROVED_RUN_EXPORTS:
        from . import approved_visual_run

        return getattr(approved_visual_run, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
