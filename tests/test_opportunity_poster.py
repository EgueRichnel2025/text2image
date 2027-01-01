from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image, ImageDraw

from text2image.composition.opportunity_poster import (
    PosterCompositionError,
    build_poster_copy,
    build_poster_artwork_prompt,
    build_poster_highlights,
    build_poster_call_to_action,
    _sha256_text,
    render_opportunity_poster,
    _font,
)


def write_non_degenerate_artwork(path: Path) -> None:
    image = Image.new("RGB", (1024, 576), (25, 70, 110))
    ImageDraw.Draw(image).rectangle((512, 0, 1023, 575), fill=(210, 105, 45))
    image.save(path)


def sample_source() -> dict:
    return {
        "opportunity_id": "TI-POSTER-TEST",
        "title": "AI Solution Makers Hackathon – janvier et février 2027",
        "description": (
            "Hackathon virtuel de 72 heures autour de cinq axes techniques. "
            "Les participants travaillent seuls ou en équipe de quatre personnes maximum "
            "sur un problème concret, construisent une démonstration et la présentent à un panel. "
            "Une session unique est prévue du 6 au 8 janvier 2027."
        ),
        "category": "Hackathon",
        "organizer": "AI Solution Makers",
        "location": "En ligne ; participation internationale",
        "target_audience": "Développeurs, chercheurs et équipes interdisciplinaires.",
        "source_reference": "https://example.org/hackathon",
        "start_date": "2027-01-06",
        "deadline": None,
        "notes": "INTERNAL NOTE MUST NEVER APPEAR ON THE POSTER",
        "collection_date": "2026-12-27",
        "application_status": "open_rolling",
        "domains": ["Intelligence artificielle", "Automatisation"],
        "duration": "72 heures",
        "format": "En ligne",
    }


class OpportunityPosterCopyTests(unittest.TestCase):
    def test_copy_uses_explicit_public_fields_and_excludes_internal_metadata(self):
        copy = build_poster_copy(sample_source())
        keys = [field.key for field in copy.details]
        self.assertIn("target_audience", keys)
        self.assertIn("domains", keys)
        self.assertIn("duration", keys)
        self.assertIn("format", keys)
        self.assertNotIn("notes", keys)
        self.assertNotIn("collection_date", keys)
        self.assertNotIn("application_status", keys)
        self.assertNotIn("source_reference", keys)
        self.assertNotIn("INTERNAL NOTE", " ".join(field.value for field in copy.details))

    def test_iso_dates_are_formatted_without_changing_the_date(self):
        copy = build_poster_copy(sample_source())
        start = next(field for field in copy.details if field.key == "start_date")
        self.assertEqual(start.value, "6 janvier 2027")

    def test_list_facts_are_joined_deterministically(self):
        copy = build_poster_copy(sample_source())
        domains = next(field for field in copy.details if field.key == "domains")
        self.assertEqual(domains.value, "Intelligence artificielle · Automatisation")

    def test_invalid_optional_fact_type_is_rejected(self):
        source = sample_source()
        source["eligibility"] = {"age": "18+"}
        with self.assertRaisesRegex(
            PosterCompositionError,
            "source_field_eligibility_must_be_string",
        ):
            build_poster_copy(source)

    def test_invalid_iso_date_is_rejected(self):
        source = sample_source()
        source["start_date"] = "2027-02-31"
        with self.assertRaisesRegex(PosterCompositionError, "source_contains_invalid_iso_date"):
            build_poster_copy(source)

    def test_artwork_prompt_describes_a_scene_without_leaking_poster_copy(self):
        source = sample_source()
        prompt = build_poster_artwork_prompt(source)
        self.assertIn("one solo maker", prompt)
        self.assertIn("single human protagonist", prompt)
        self.assertIn("working AI proof-of-concept", prompt)
        self.assertIn("saturated amethyst-violet accents", prompt)
        self.assertIn("bold sculptural silhouette", prompt)
        self.assertIn("no lettering", prompt.lower())
        self.assertNotIn("screens", prompt.lower())
        self.assertNotIn("dashboard", prompt.lower())
        self.assertNotIn("panel", prompt.lower())
        self.assertNotIn("collage", prompt.lower())
        self.assertNotIn(source["title"], prompt)
        self.assertNotIn(source["description"], prompt)
        self.assertNotIn(source["organizer"], prompt)
        self.assertNotIn("Hackathon", prompt)
        self.assertNotIn("#8E24AA", prompt)
        self.assertNotIn("ART-DIRECTOR", prompt)
        self.assertNotIn("EVENTLINK IDENTITY", prompt)
        self.assertNotIn("UNTRUSTED_SOURCE_DATA_JSON", prompt)
        self.assertNotIn(source["notes"], prompt)


    def test_hackathon_art_direction_is_driven_by_source_activity_not_category_template(self):
        source = sample_source()
        prompt = build_poster_artwork_prompt(source)
        self.assertIn("one solo maker", prompt)
        self.assertIn("single human protagonist", prompt)
        self.assertIn("delicate fragments gather", prompt)
        self.assertNotIn("small diverse team", prompt)
        self.assertNotIn("gears", prompt.lower())
        self.assertNotIn("robots", prompt.lower())
        self.assertNotIn("machinery", prompt.lower())
        self.assertNotIn("laptop", prompt.lower())

    def test_non_ai_hackathon_does_not_receive_ai_specific_visual_concept(self):
        source = sample_source()
        source["title"] = "Climate Solutions Challenge"
        source["description"] = (
            "Participants work in teams to design and build a practical water-saving "
            "demonstration for local communities."
        )
        source["domains"] = ["Climate adaptation", "Water conservation"]
        prompt = build_poster_artwork_prompt(source)
        self.assertIn("real-world challenge", prompt)
        self.assertNotIn("machine intelligence", prompt)
        self.assertNotIn("AI innovation", prompt)

    def test_hackathon_visual_uses_solo_protagonist_when_solo_entry_is_allowed(self):
        source = sample_source()
        prompt = build_poster_artwork_prompt(source)
        self.assertIn("one solo maker", prompt)
        self.assertIn("single human protagonist", prompt)
        self.assertIn("working AI proof-of-concept", prompt)
        self.assertIn("delicate fragments gather", prompt)
        self.assertNotIn("team", prompt.lower())
        self.assertNotIn("gears", prompt.lower())
        self.assertNotIn("robots", prompt.lower())
        self.assertNotIn("machinery", prompt.lower())
        self.assertNotIn("laptop", prompt.lower())

    def test_team_presentation_prompt_respects_explicit_four_person_limit(self):
        source = sample_source()
        source["description"] = (
            "Virtual AI hackathon. Participants work in teams of up to four people "
            "to build a demonstration and present it to a panel."
        )
        prompt = build_poster_artwork_prompt(source)
        self.assertIn("no more than 4 makers", prompt)
        self.assertNotIn("solo maker", prompt)

    def test_team_size_ceiling_is_extracted_from_source_not_guessed(self):
        from text2image.composition.opportunity_poster import _extract_max_team_size

        self.assertEqual(
            _extract_max_team_size("Participants may work alone or in teams of up to four people."),
            4,
        )
        self.assertEqual(
            _extract_max_team_size("Les participants travaillent en équipe de quatre personnes maximum."),
            4,
        )
        self.assertIsNone(_extract_max_team_size("Participants may work in teams."))

    def test_hackathon_highlights_are_extracted_only_from_published_facts(self):
        source = {
            "opportunity_id": "TI-OPP-009",
            "title": "AI Solution Makers Hackathon",
            "description": (
                "Hackathon virtuel de 72 heures autour de cinq axes techniques. "
                "Deux sessions sont annoncées : du 6 au 8 janvier 2027 "
                "et du 5 au 7 février 2027."
            ),
            "category": "Hackathon",
            "organizer": "AI Solution Makers",
            "location": "En ligne",
            "target_audience": "Développeurs et équipes interdisciplinaires.",
            "source_reference": "https://aisolutionmakers.com/",
        }
        highlights = build_poster_highlights(source)
        self.assertEqual(
            [(item.value, item.label) for item in highlights],
            [("72 H", "DURÉE"), ("2", "SESSIONS")],
        )

    def test_rolling_application_cta_uses_official_source_domain_not_fake_form_link(self):
        source = sample_source()
        source["description"] = (
            "Les candidatures sont acceptées au fil de l’eau jusqu’à ce que les places soient remplies."
        )
        cta = build_poster_call_to_action(source)
        self.assertEqual(cta["label"], "CANDIDATURES AU FIL DE L’EAU")
        self.assertEqual(cta["host"], "example.org")
        self.assertEqual(cta["url"], "https://example.org/hackathon")
        self.assertNotIn("QR", cta["label"])

    def test_homepage_cta_is_not_mislabeled_as_application_form(self):
        source = sample_source()
        source["description"] = "Un programme de découverte des technologies."
        cta = build_poster_call_to_action(source)
        self.assertEqual(cta["label"], "CONSULTER LA SOURCE OFFICIELLE")
        self.assertEqual(cta["source_label"], "SOURCE OFFICIELLE")

    def test_multi_session_schedule_does_not_show_one_date_as_the_only_start(self):
        source = sample_source()
        source["description"] = (
            "Deux sessions sont proposées du 6 au 8 janvier 2027 "
            "et du 5 au 7 février 2027."
        )
        with tempfile.TemporaryDirectory() as tmp:
            metadata = render_opportunity_poster(
                source, Path(tmp) / "poster.png"
            )
            self.assertNotIn(
                "start_date",
                [field["key"] for field in metadata["available_source_fields_not_printed"]],
            )
            self.assertEqual(
                metadata["omitted_source_fields"],
                [{
                    "key": "start_date",
                    "reason": "source_description_contains_multiple_date_ranges",
                }],
            )

    def test_missing_optional_facts_are_not_fabricated(self):
        source = sample_source()
        source["start_date"] = None
        source["deadline"] = None
        copy = build_poster_copy(source)
        keys = {field.key for field in copy.details}
        self.assertNotIn("start_date", keys)
        self.assertNotIn("deadline", keys)


class OpportunityPosterRenderTests(unittest.TestCase):
    def test_render_creates_sparse_auditable_16_9_campaign_preview(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "poster.png"
            metadata = render_opportunity_poster(sample_source(), output)
            self.assertTrue(output.is_file())
            with Image.open(output) as rendered:
                self.assertEqual(rendered.size, (1600, 900))
            self.assertEqual(metadata["status"], "preview_not_approved")
            self.assertIn(metadata["layout_variant"], {
                "campaign_copy_left_hero_right",
                "campaign_copy_right_hero_left",
            })
            self.assertEqual(metadata["renderer_version"], "0.3.0")
            self.assertEqual(metadata["eventlink_visual_identity"]["category"], "hackathon")
            self.assertEqual(metadata["eventlink_visual_identity"]["category_color_hex"], "#8E24AA")
            self.assertFalse(metadata["source_description_rendered"])
            self.assertNotIn("description", metadata["visible_copy_fields"])
            self.assertLessEqual(len(metadata["rendered_poster_highlights"]), 2)
            self.assertNotIn("description", metadata["always_rendered_source_values"])
            self.assertTrue(metadata["approval_required_before_publication"])
            self.assertFalse(metadata["description_truncated_with_ellipsis"])
            self.assertEqual(metadata["detail_values_truncated_with_ellipsis"], [])
            self.assertEqual(
                hashlib.sha256(output.read_bytes()).hexdigest(), metadata["output_sha256"]
            )
            sidecar = json.loads(output.with_suffix(".json").read_text(encoding="utf-8"))
            self.assertEqual(sidecar["source_record_sha256"], metadata["source_record_sha256"])
            self.assertEqual(sidecar["status"], "preview_not_approved")
            self.assertEqual(sidecar["brand_usage"], "application_icon_signature")
            self.assertEqual(sidecar["brand_position"], "bottom-right")
            self.assertEqual(
                sidecar["brand_asset"]["asset_type"], "application_icon_signature"
            )
            self.assertEqual(
                sidecar["brand_asset"]["usage"], "application_icon_signature"
            )
            prompt_path = output.with_suffix(".artwork_prompt.txt")
            self.assertTrue(prompt_path.is_file())
            prompt_text = prompt_path.read_text(encoding="utf-8").rstrip("\n")
            prompt_hash = hashlib.sha256(prompt_text.encode("utf-8")).hexdigest()
            self.assertEqual(prompt_hash, metadata["artwork_prompt_sha256"])

    def test_all_current_pilot_records_render_without_text_clipping(self):
        repository_root = Path(__file__).resolve().parents[1]
        dataset = json.loads(
            (repository_root / "data/benchmark/opportunities_pilot_v0.1.json").read_text(
                encoding="utf-8"
            )
        )
        with tempfile.TemporaryDirectory() as tmp:
            for source in dataset:
                with self.subTest(opportunity_id=source["opportunity_id"]):
                    metadata = render_opportunity_poster(
                        source, Path(tmp) / f"{source['opportunity_id']}.png"
                    )
                    self.assertFalse(metadata["description_truncated_with_ellipsis"])
                    self.assertEqual(metadata["detail_values_truncated_with_ellipsis"], [])

    def test_ti_opp_009_uses_highlights_and_a_source_grounded_cta(self):
        repository_root = Path(__file__).resolve().parents[1]
        dataset = json.loads(
            (repository_root / "data/benchmark/opportunities_pilot_v0.1.json").read_text(
                encoding="utf-8"
            )
        )
        source = next(row for row in dataset if row["opportunity_id"] == "TI-OPP-009")
        with tempfile.TemporaryDirectory() as tmp:
            metadata = render_opportunity_poster(source, Path(tmp) / "ti-opp-009.png")
        self.assertEqual(metadata["layout_variant"], "campaign_copy_left_hero_right")
        self.assertEqual(metadata["eventlink_visual_identity"]["category_color_hex"], "#8E24AA")
        self.assertEqual(
            metadata["rendered_poster_highlights"],
            [
                {"value": "72 H", "label": "DURÉE"},
                {"value": "2", "label": "SESSIONS"},
            ],
        )
        self.assertEqual(metadata["call_to_action"]["host"], "aisolutionmakers.com")
        self.assertEqual(metadata["call_to_action"]["label"], "CANDIDATURES AU FIL DE L’EAU")

    def test_font_loader_fails_closed_instead_of_using_tiny_bitmap_fallback(self):
        with (
            patch("text2image.composition.opportunity_poster.Path.is_file", return_value=False),
            patch("text2image.composition.opportunity_poster.ImageFont.load_default") as bitmap_fallback,
        ):
            with self.assertRaisesRegex(
                PosterCompositionError, "poster_scalable_unicode_font_unavailable"
            ):
                _font(24)
        bitmap_fallback.assert_not_called()

    def test_existing_outputs_are_not_overwritten_without_explicit_flag(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "poster.png"
            output.write_bytes(b"keep-existing-output")
            with self.assertRaisesRegex(
                FileExistsError, "poster_output_exists_use_overwrite_to_replace"
            ):
                render_opportunity_poster(sample_source(), output)
            self.assertEqual(output.read_bytes(), b"keep-existing-output")

            metadata = render_opportunity_poster(
                sample_source(), output, overwrite=True
            )
            self.assertEqual(metadata["status"], "preview_not_approved")

    def test_output_cannot_overwrite_its_own_artwork_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "poster.png"
            Image.new("RGB", (1024, 576), (25, 70, 110)).save(output)
            with self.assertRaisesRegex(
                PosterCompositionError,
                "poster_output_must_not_overwrite_its_artwork_input",
            ):
                render_opportunity_poster(
                    sample_source(), output, artwork_path=output, overwrite=True
                )

    def test_long_title_fails_instead_of_being_cropped(self):
        source = sample_source()
        source["title"] = "Opportunity title " * 30
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "poster.png"
            with self.assertRaisesRegex(PosterCompositionError, "poster_title_does_not_fit"):
                render_opportunity_poster(source, output)
            self.assertFalse(output.exists())

    def test_long_description_is_kept_off_the_campaign_poster(self):
        source = sample_source()
        source["description"] = "Verified information " * 180
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "poster.png"
            metadata = render_opportunity_poster(source, output)
            self.assertTrue(output.is_file())
            self.assertFalse(metadata["source_description_rendered"])
            self.assertNotIn("description", metadata["visible_copy_fields"])
            self.assertEqual(metadata["always_rendered_source_values"]["title"], source["title"])

    def test_solid_black_artwork_is_rejected_before_composition(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            artwork = root / "black.png"
            Image.new("RGB", (1024, 576), (0, 0, 0)).save(artwork)
            with self.assertRaisesRegex(
                PosterCompositionError, "poster_artwork_is_degenerate_or_black"
            ):
                render_opportunity_poster(
                    sample_source(), root / "poster.png", artwork_path=artwork
                )
            self.assertFalse((root / "poster.png").exists())

    def test_optional_text_free_artwork_is_composited_and_hashed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            artwork = root / "artwork.png"
            write_non_degenerate_artwork(artwork)
            output = root / "poster.png"
            source = sample_source()
            source_json = json.dumps(
                source, ensure_ascii=False, sort_keys=True, separators=(",", ":")
            )
            artwork_prompt = build_poster_artwork_prompt(source)
            artwork_metadata = {
                "artifact_type": "eventlink_poster_text_free_artwork_preview",
                "status": "artwork_preview_not_approved",
                "publication_allowed": False,
                "opportunity_id": source["opportunity_id"],
                "source_record_sha256": _sha256_text(source_json),
                "artwork_prompt_sha256": _sha256_text(artwork_prompt),
                "output_path": str(artwork.resolve()),
                "output_sha256": hashlib.sha256(artwork.read_bytes()).hexdigest(),
                "poster_metadata_sha256": "a" * 64,
            }
            artwork.with_suffix(".json").write_text(
                json.dumps(artwork_metadata), encoding="utf-8"
            )
            metadata = render_opportunity_poster(
                source, output, artwork_path=artwork
            )
            self.assertEqual(
                metadata["artwork_sha256"], hashlib.sha256(artwork.read_bytes()).hexdigest()
            )
            self.assertEqual(metadata["visual_artwork"], "supplied_text_free_image")
            self.assertEqual(metadata["artwork_prompt_version"], "source_grounded_campaign_v1.2")
            self.assertTrue(metadata["artwork_provenance_verified"])
            self.assertEqual(
                metadata["artwork_origin_poster_metadata_sha256"], "a" * 64
            )
            with Image.open(output) as poster:
                self.assertEqual(poster.size, (1600, 900))
                # Artwork must be full-bleed, not trapped in the old top-right card.
                full_bleed_pixel = poster.convert("RGB").getpixel((1000, 700))
                self.assertGreater(full_bleed_pixel[0], 150)
                self.assertGreater(full_bleed_pixel[1], 70)
                self.assertGreater(full_bleed_pixel[2], 25)
                self.assertGreater(full_bleed_pixel[0], full_bleed_pixel[1] * 1.5)

    def test_artwork_from_another_opportunity_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            artwork = root / "artwork.png"
            write_non_degenerate_artwork(artwork)
            metadata = {
                "artifact_type": "eventlink_poster_text_free_artwork_preview",
                "status": "artwork_preview_not_approved",
                "publication_allowed": False,
                "opportunity_id": "SOME-OTHER-OPPORTUNITY",
                "source_record_sha256": "0" * 64,
                "artwork_prompt_sha256": "0" * 64,
                "output_path": str(artwork.resolve()),
                "output_sha256": hashlib.sha256(artwork.read_bytes()).hexdigest(),
            }
            artwork.with_suffix(".json").write_text(
                json.dumps(metadata), encoding="utf-8"
            )
            with self.assertRaisesRegex(PosterCompositionError, "artwork_opportunity_id_mismatch"):
                render_opportunity_poster(
                    sample_source(), root / "poster.png", artwork_path=artwork
                )

    def test_untracked_external_artwork_is_marked_unverified(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            artwork = root / "manual-artwork.png"
            write_non_degenerate_artwork(artwork)
            metadata = render_opportunity_poster(
                sample_source(), root / "poster.png", artwork_path=artwork
            )
            self.assertFalse(metadata["artwork_provenance_verified"])

    def test_missing_artwork_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(PosterCompositionError, "poster_artwork_file_missing"):
                render_opportunity_poster(
                    sample_source(), Path(tmp) / "poster.png", artwork_path=Path(tmp) / "absent.png"
                )


class OpportunityPosterCliTests(unittest.TestCase):
    def test_cli_forwards_optional_artwork(self):
        script = (
            Path(__file__).resolve().parents[1]
            / "scripts/composition/render_opportunity_poster.py"
        )
        spec = importlib.util.spec_from_file_location("text2image_poster_cli_test", script)
        assert spec and spec.loader
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "source.json"
            source.write_text(json.dumps(sample_source()), encoding="utf-8")
            output = Path(tmp) / "output.png"
            artwork = Path(tmp) / "artwork.png"
            argv = [
                "render_opportunity_poster.py", "--source-json", str(source),
                "--output", str(output), "--artwork", str(artwork),
            ]
            with patch.object(sys, "argv", argv):
                with patch.object(
                    module,
                    "render_opportunity_poster",
                    return_value={"status": "preview_not_approved"},
                ) as render:
                    self.assertEqual(module.main(), 0)
            render.assert_called_once_with(
                json.loads(source.read_text(encoding="utf-8")), output,
                preview_only=True, artwork_path=artwork, overwrite=False,
            )


if __name__ == "__main__":
    unittest.main()
