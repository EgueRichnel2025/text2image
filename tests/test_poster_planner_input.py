from __future__ import annotations

import unittest

from text2image.pipeline.source import build_planner_input


class PosterPlannerInputTests(unittest.TestCase):
    def test_planner_receives_canonical_eventlink_category_and_exact_color(self):
        source = {
            "opportunity_id": "TI-OPP-009",
            "title": "AI Solution Makers Hackathon",
            "description": "Hackathon virtuel de 72 heures.",
            "category": "Hackathon",
            "organizer": "AI Solution Makers",
            "location": "En ligne",
            "target_audience": "Développeurs",
            "source_reference": "https://example.org",
        }
        planner_input = build_planner_input(source)
        self.assertIn("Catégorie EventLink : Hackathon (hackathon)", planner_input)
        self.assertIn("Couleur officielle de la catégorie : #8E24AA", planner_input)
        self.assertIn("ne le remplace pas par une palette générique", planner_input.lower())


if __name__ == "__main__":
    unittest.main()
