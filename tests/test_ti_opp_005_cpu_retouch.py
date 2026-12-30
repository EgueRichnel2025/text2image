from __future__ import annotations

import importlib.util
from pathlib import Path

import numpy as np
import pytest

pytest.importorskip("cv2")

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/evaluation/repair_ti_opp_005_v0_1.py"
SPEC = importlib.util.spec_from_file_location("ti_opp_005_cpu_retouch", SCRIPT)
assert SPEC is not None and SPEC.loader is not None
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def synthetic_reference() -> np.ndarray:
    import cv2

    image = np.zeros((576, 1024, 3), dtype=np.uint8)
    for y in range(576):
        image[y, :, :] = (62 + y // 20, 39 + y // 40, 20 + y // 50)
    # A simple robot-shaped foreground surrogate in the exact repair zone.
    cv2.circle(image, (22, 188), 18, (190, 190, 190), -1)
    cv2.rectangle(image, (5, 205), (54, 330), (150, 170, 180), -1)
    # Pseudo-text bars on the laptop display are overwritten by the dashboard.
    cv2.rectangle(image, (438, 389), (564, 464), (18, 190, 220), -1)
    return image


def test_cpu_retouch_is_deterministic_and_does_not_mutate_source() -> None:
    source = synthetic_reference()
    original = source.copy()

    first = MODULE.repair_image(source)
    second = MODULE.repair_image(source)

    assert first.shape == source.shape == (576, 1024, 3)
    assert first.dtype == np.uint8
    assert np.array_equal(source, original)
    assert np.array_equal(first, second)
    assert not np.array_equal(first, source)
    # The center of the synthetic robot head is no longer the original foreground gray.
    assert not np.array_equal(first[188, 22], source[188, 22])


def test_cpu_retouch_rejects_unexpected_dimensions() -> None:
    with pytest.raises(ValueError, match="expected_1024x576"):
        MODULE.repair_image(np.zeros((512, 512, 3), dtype=np.uint8))
