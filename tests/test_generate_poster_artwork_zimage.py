from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from PIL import Image, ImageDraw

from text2image.composition.opportunity_poster import render_opportunity_poster


def sample_source() -> dict:
    return {
        "opportunity_id": "TI-POSTER-GEN",
        "title": "Innovation Hackathon",
        "description": "A virtual hackathon focused on practical AI solutions.",
        "category": "Hackathon",
        "organizer": "Example Organizer",
        "location": "Online",
        "target_audience": "Developers and interdisciplinary teams.",
        "source_reference": "https://example.org/hackathon",
        "start_date": "2027-01-06",
        "deadline": None,
    }


def load_module():
    script = (
        Path(__file__).resolve().parents[1]
        / "scripts/generation/generate_poster_artwork_zimage.py"
    )
    spec = importlib.util.spec_from_file_location("text2image_poster_artwork_zimage_test", script)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class FakeGenerator:
    def __init__(self, device):
        self.device = device
        self.seed = None

    def manual_seed(self, seed):
        self.seed = seed
        return self


class FakeCuda:
    def mem_get_info(self, device):
        return (8 * 1024**3, 16 * 1024**3)

    def reset_peak_memory_stats(self, device):
        self.reset_device = device

    def max_memory_allocated(self, device):
        return 512 * 1024**2

    def get_device_name(self, device):
        return "Fake CUDA GPU"

    def empty_cache(self):
        self.cleared = True


class FakePipeline:
    def __init__(self, *, black: bool = False):
        self.calls = []
        self.black = black

    def __call__(self, **kwargs):
        self.calls.append(kwargs)
        image = Image.new("RGB", (1024, 576), (0, 0, 0) if self.black else (15, 35, 65))
        if not self.black:
            draw = ImageDraw.Draw(image)
            draw.rectangle((512, 0, 1023, 575), fill=(220, 95, 45))
        return SimpleNamespace(images=[image])


class GeneratePosterArtworkTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        self.poster_path = self.root / "poster.png"
        render_opportunity_poster(sample_source(), self.poster_path)
        self.poster_metadata = self.poster_path.with_suffix(".json")
        self.prompt_path = self.poster_path.with_suffix(".artwork_prompt.txt")
        self.output = self.root / "artwork.png"

    def tearDown(self):
        self.temp_dir.cleanup()

    def fake_torch(self):
        cuda = FakeCuda()
        return SimpleNamespace(
            Generator=FakeGenerator,
            cuda=cuda,
            __version__="test-torch",
        )

    def run_cli(self, module, *, extra_args=None, build_pipeline=None):
        argv = [
            "generate_poster_artwork_zimage.py",
            "--poster-metadata", str(self.poster_metadata),
            "--prompt-file", str(self.prompt_path),
            "--output", str(self.output),
        ] + (extra_args or [])
        fake_torch = self.fake_torch()
        context = patch.object(
            module,
            "build_pipeline",
            return_value=(FakePipeline(), "test-dtype"),
        )
        if build_pipeline is not None:
            context = patch.object(module, "build_pipeline", side_effect=build_pipeline)
        with (
            patch.object(sys, "argv", argv),
            patch.dict(sys.modules, {"torch": fake_torch}),
            context,
        ):
            return module.main()

    def test_generates_text_free_artwork_preview_bound_to_source_and_prompt(self):
        module = load_module()
        self.run_cli(module)
        self.assertTrue(self.output.is_file())
        metadata = json.loads(self.output.with_suffix(".json").read_text(encoding="utf-8"))
        with Image.open(self.output) as image:
            self.assertEqual(image.size, (1024, 576))
        self.assertEqual(metadata["status"], "artwork_preview_not_approved")
        self.assertFalse(metadata["publication_allowed"])
        expected_source_hash = json.loads(
            self.poster_metadata.read_text()
        )["source_record_sha256"]
        self.assertEqual(metadata["source_record_sha256"], expected_source_hash)
        self.assertIn("artwork_prompt_sha256", metadata)
        self.assertEqual(metadata["cpu_offload_mode"], "sequential")
        self.assertEqual(metadata["image_quality_gate"], "passed_non_degenerate_rgb")


    def test_black_generated_artwork_is_rejected_before_writing_png_or_sidecar(self):
        module = load_module()

        def black_builder(*_args, **_kwargs):
            return FakePipeline(black=True), "test-dtype"

        with self.assertRaisesRegex(RuntimeError, "z_image_returned_degenerate_or_black_image"):
            self.run_cli(module, build_pipeline=black_builder)
        self.assertFalse(self.output.exists())
        self.assertFalse(self.output.with_suffix(".json").exists())

    def test_poster_generation_requests_sequential_cpu_offload(self):
        module = load_module()
        observed = {}

        def fake_builder(*args, **kwargs):
            observed.update(kwargs)
            return FakePipeline(), "test-dtype"

        self.run_cli(module, build_pipeline=fake_builder)
        self.assertIs(observed.get("sequential_cpu_offload"), True)
        self.assertIs(observed.get("low_cpu_mem_usage"), True)

    def test_compact_checkpoint_can_select_model_level_cpu_offload_and_records_model_id(self):
        module = load_module()
        observed = {}

        def fake_builder(*args, **kwargs):
            observed.update(kwargs)
            return FakePipeline(), "test-dtype"

        model_id = "unsloth/Z-Image-Turbo-unsloth-bnb-4bit"
        self.run_cli(
            module,
            extra_args=[
                "--model-id", model_id,
                "--model-placement", "model_cpu_offload",
                "--revision", "test-model-revision",
            ],
            build_pipeline=fake_builder,
        )
        self.assertEqual(observed.get("model_id"), model_id)
        self.assertIs(observed.get("sequential_cpu_offload"), False)
        self.assertIs(observed.get("low_cpu_mem_usage"), True)
        metadata = json.loads(self.output.with_suffix(".json").read_text(encoding="utf-8"))
        self.assertEqual(metadata["model_id"], model_id)
        self.assertEqual(metadata["model_revision"], "test-model-revision")
        self.assertEqual(metadata["cpu_offload_mode"], "model")

    def test_modified_prompt_is_rejected_before_gpu_loading(self):
        module = load_module()
        modified_prompt = self.prompt_path.read_text() + " Extra unsupported claim.\n"
        self.prompt_path.write_text(modified_prompt, encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "artwork_prompt_hash_mismatch"):
            self.run_cli(
                module,
                build_pipeline=lambda *_args, **_kwargs: self.fail(
                    "GPU pipeline must not load"
                ),
            )

    def test_non_preview_poster_metadata_is_rejected(self):
        module = load_module()
        payload = json.loads(self.poster_metadata.read_text(encoding="utf-8"))
        payload["status"] = "approved"
        self.poster_metadata.write_text(json.dumps(payload), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "poster_metadata_must_be_preview_not_approved"):
            self.run_cli(
                module,
                build_pipeline=lambda *_args, **_kwargs: self.fail(
                    "GPU pipeline must not load"
                ),
            )

    def test_tampered_poster_image_is_rejected_before_gpu_loading(self):
        module = load_module()
        self.poster_path.write_bytes(b"tampered-poster")
        with self.assertRaisesRegex(ValueError, "poster_image_hash_mismatch"):
            self.run_cli(
                module,
                build_pipeline=lambda *_args, **_kwargs: self.fail("GPU pipeline must not load"),
            )

    def test_output_cannot_overwrite_source_poster(self):
        module = load_module()
        argv = [
            "generate_poster_artwork_zimage.py",
            "--poster-metadata", str(self.poster_metadata),
            "--prompt-file", str(self.prompt_path),
            "--output", str(self.poster_path),
            "--overwrite",
        ]
        with patch.object(sys, "argv", argv):
            with self.assertRaisesRegex(
                ValueError, "artwork_output_must_not_overwrite_source_poster"
            ):
                module.main()

    def test_output_cannot_be_overwritten_without_explicit_flag(self):
        module = load_module()
        self.output.write_bytes(b"existing")
        with self.assertRaisesRegex(FileExistsError, "artwork_output_exists"):
            self.run_cli(
                module,
                build_pipeline=lambda *_args, **_kwargs: self.fail(
                    "GPU pipeline must not load"
                ),
            )


class ZImageDtypeSelectionTests(unittest.TestCase):
    def load_base_module(self):
        script = (
            Path(__file__).resolve().parents[1]
            / "scripts/generation/generate_zimage_turbo.py"
        )
        spec = importlib.util.spec_from_file_location("text2image_zimage_loader_test", script)
        assert spec and spec.loader
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def test_ampere_gpu_uses_native_bf16_without_emulation_probe(self):
        module = self.load_base_module()
        cuda = SimpleNamespace(
            get_device_capability=lambda _device: (8, 0),
            is_bf16_supported=lambda: True,
        )
        torch = SimpleNamespace(cuda=cuda, bfloat16="bf16", float32="fp32")
        self.assertEqual(module._select_inference_dtype(torch), "bf16")

    def test_turing_gpu_uses_bf16_only_after_operation_probe(self):
        module = self.load_base_module()
        cuda = SimpleNamespace(
            get_device_capability=lambda _device: (7, 5),
            is_bf16_supported=lambda: True,
        )
        torch = SimpleNamespace(cuda=cuda, bfloat16="bf16", float32="fp32")
        with patch.object(module, "_probe_bf16_inference_kernels", return_value=True) as probe:
            self.assertEqual(module._select_inference_dtype(torch), "bf16")
        probe.assert_called_once_with(torch)

    def test_turing_gpu_uses_fp32_if_bf16_probe_fails(self):
        module = self.load_base_module()
        cuda = SimpleNamespace(
            get_device_capability=lambda _device: (7, 5),
            is_bf16_supported=lambda: True,
        )
        torch = SimpleNamespace(cuda=cuda, bfloat16="bf16", float32="fp32")
        with patch.object(module, "_probe_bf16_inference_kernels", side_effect=RuntimeError("kernel unsupported")):
            self.assertEqual(module._select_inference_dtype(torch), "fp32")

    def test_turing_gpu_uses_fp32_if_bf16_storage_is_not_supported(self):
        module = self.load_base_module()
        cuda = SimpleNamespace(
            get_device_capability=lambda _device: (7, 5),
            is_bf16_supported=lambda: False,
        )
        torch = SimpleNamespace(cuda=cuda, bfloat16="bf16", float32="fp32")
        with patch.object(module, "_probe_bf16_inference_kernels") as probe:
            self.assertEqual(module._select_inference_dtype(torch), "fp32")
        probe.assert_not_called()


if __name__ == "__main__":
    unittest.main()
