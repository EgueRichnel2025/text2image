from __future__ import annotations

import unittest

from text2image.eventlink_identity import (
    EVENTLINK_CATEGORY_COLORS,
    resolve_eventlink_visual_identity,
)


class EventLinkIdentityTests(unittest.TestCase):
    def test_canonical_palette_matches_eventlink_flutter_theme(self):
        expected = {
            "formation": "#1E88E5",
            "opportunite": "#43A047",
            "hackathon": "#8E24AA",
            "bourse": "#FFB300",
            "evenement": "#FF6B1A",
            "ressource": "#00897B",
            "autre": "#757575",
        }
        self.assertEqual(
            {key: value[0] for key, value in EVENTLINK_CATEGORY_COLORS.items()},
            expected,
        )

    def test_source_category_maps_to_canonical_eventlink_category(self):
        cases = {
            "Hackathon": ("hackathon", "#8E24AA"),
            "Bourse": ("bourse", "#FFB300"),
            "Formation": ("formation", "#1E88E5"),
            "Stage": ("opportunite", "#43A047"),
            "Concours d’innovation": ("evenement", "#FF6B1A"),
            "Ressource": ("ressource", "#00897B"),
            "Autre": ("autre", "#757575"),
        }
        for source_category, expected in cases.items():
            with self.subTest(category=source_category):
                identity = resolve_eventlink_visual_identity({"category": source_category})
                self.assertEqual(
                    (identity["category"], identity["category_color_hex"]),
                    expected,
                )

    def test_explicit_eventlink_category_takes_precedence(self):
        identity = resolve_eventlink_visual_identity({
            "category": "Concours d'innovation",
            "eventlink_category": "hackathon",
        })
        self.assertEqual(identity["category"], "hackathon")
        self.assertEqual(identity["category_color_hex"], "#8E24AA")
        self.assertEqual(identity["resolution"], "explicit_eventlink_category")

    def test_eventlink_supplied_color_is_used(self):
        identity = resolve_eventlink_visual_identity({
            "category": "Hackathon",
            "eventlink_category_color": "#9230AA",
        })
        self.assertEqual(identity["category_color_hex"], "#9230AA")
        self.assertEqual(identity["color_source"], "eventlink_source")

    def test_invalid_explicit_category_and_color_fail_closed(self):
        with self.assertRaisesRegex(ValueError, "unsupported_eventlink_category"):
            resolve_eventlink_visual_identity({
                "category": "Hackathon",
                "eventlink_category": "purple_event",
            })
        with self.assertRaisesRegex(ValueError, "eventlink_category_color_must_be_hex_rgb"):
            resolve_eventlink_visual_identity({
                "category": "Hackathon",
                "eventlink_category_color": "purple",
            })


if __name__ == "__main__":
    unittest.main()
