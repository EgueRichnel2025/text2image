from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path

import numpy as np

try:
    import cv2  # noqa: F401
except ImportError as exc:  # pragma: no cover - depends on optional composition extra
    raise unittest.SkipTest("OpenCV composition extra is not installed") from exc

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/evaluation/repair_ti_opp_005_v0_1.py"
SPEC = importlib.util.spec_from_file_location("ti_opp_005_cpu_retouch", SCRIPT)
if SPEC is None or SPEC.loader is None:
    raise RuntimeError("cannot_load_ti_opp_005_cpu_retouch_script")
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def synthetic_reference() -> np.ndarray:
    image = np.zeros((576, 1024, 3), dtype=np.uint8)
    for y in range(576):
        image[y, :, :] = (62 + y // 20, 39 + y // 40, 20 + y // 50)
    # A simple robot-shaped foreground surrogate in the exact repair zone.
    cv2.circle(image, (22, 188), 18, (190, 190, 190), -1)
    cv2.rectangle(image, (5, 205), (54, 330), (150, 170, 180), -1)
    # Pseudo-text bars on the laptop display are overwritten by the dashboard.
    cv2.rectangle(image, (438, 389), (564, 464), (18, 190, 220), -1)
    return image


class TIopp005CpuRetouchTests(unittest.TestCase):
    def test_cpu_retouch_is_deterministic_and_does_not_mutate_source(self) -> None:
        source = synthetic_reference()
        original = source.copy()

        first = MODULE.repair_image(source)
        second = MODULE.repair_image(source)

        self.assertEqual(first.shape, (576, 1024, 3))
        self.assertEqual(first.dtype, np.uint8)
        self.assertTrue(np.array_equal(source, original))
        self.assertTrue(np.array_equal(first, second))
        self.assertFalse(np.array_equal(first, source))
        # The synthetic robot head is no longer the original foreground gray.
        self.assertFalse(np.array_equal(first[188, 22], source[188, 22]))

    def test_dashboard_assets_have_expected_dimensions_and_color_channels(self) -> None:
        for image, expected in (
            (MODULE._abstract_top_monitor_ui(), (150, 220, 3)),
            (MODULE._abstract_upper_right_wall_ui(), (145, 220, 3)),
            (MODULE._abstract_right_monitor_ui(), (135, 220, 3)),
            (MODULE._abstract_laptop_ui(), (160, 260, 3)),
        ):
            self.assertEqual(image.shape, expected)
            self.assertEqual(image.dtype, np.uint8)

    def test_cpu_retouch_rejects_unexpected_dimensions(self) -> None:
        with self.assertRaisesRegex(ValueError, "expected_1024x576"):
            MODULE.repair_image(np.zeros((512, 512, 3), dtype=np.uint8))


if __name__ == "__main__":
    unittest.main()
