import unittest
from types import SimpleNamespace

from scene_generator import (
    PayloadRejected, WorkerSceneGenerator, job_request_from_payload,
    payload_from_scene_plan,
)
from scene_planner import build_scene_plan
from local_model_adapter import LocalVideoModelAdapter
from worker import GenerationWorker, ModelNotConfigured


def payload():
    return {
        "product": {
            "name": "Luminária",
            "image_url": "https://cdn.example.com/lamp.jpg",
            "notes": "Manter aparência original",
        },
        "style": "UGC",
        "format": "9:16",
        "scenes": [
            {"prompt": "Pessoa apresenta a luminária", "duration_seconds": 5},
            {"prompt": "Close na luminária", "duration_seconds": 5},
        ],
    }


class FakeAdapter:
    ready = True

    def __init__(self):
        self.calls = []

    def generate_scene(self, scene, product):
        self.calls.append((scene, product))
        return b"scene-video"


class SceneGeneratorTests(unittest.TestCase):
    def test_parses_and_validates_durable_payload(self):
        request = job_request_from_payload(payload())
        self.assertEqual(request.product.name, "Luminária")
        self.assertEqual(request.style, "UGC")
        self.assertEqual(len(request.scenes), 2)
        self.assertEqual(request.scenes[0].duration_seconds, 5)


    def test_scene_plan_converts_to_worker_payload_without_losing_reference(self):
        plan = build_scene_plan(
            product_name="Luminária",
            reference_image_url="https://cdn.example.com/lamp.jpg",
            style="UGC",
            total_seconds=20,
            scene_count=4,
        )
        data = payload_from_scene_plan(plan, product_notes="Preservar acabamento")
        request = job_request_from_payload(data)

        self.assertEqual(request.product.name, "Luminária")
        self.assertEqual(request.product.notes, "Preservar acabamento")
        self.assertEqual(request.style, "UGC")
        self.assertEqual(len(request.scenes), 4)
        self.assertTrue(all(
            scene.reference_image_url == "https://cdn.example.com/lamp.jpg"
            for scene in request.scenes
        ))
        self.assertEqual(sum(scene.duration_seconds for scene in request.scenes), 20)

    def test_scene_plan_conversion_rejects_invalid_input(self):
        with self.assertRaises(PayloadRejected):
            payload_from_scene_plan(None)
        plan = build_scene_plan(
            product_name="Produto", reference_image_url=None, style="Ads"
        )
        with self.assertRaises(PayloadRejected):
            payload_from_scene_plan(plan, product_notes=None)

    def test_generates_each_scene_through_local_worker(self):
        adapter = FakeAdapter()
        generator = WorkerSceneGenerator(GenerationWorker(adapter))
        outputs = generator.generate_scenes(payload())
        self.assertEqual(outputs, [b"scene-video", b"scene-video"])
        self.assertEqual(len(adapter.calls), 2)
        self.assertEqual(adapter.calls[0][1].image_url, "https://cdn.example.com/lamp.jpg")


    def test_full_planner_to_local_adapter_flow_preserves_product_reference(self):
        class Downloader:
            def __init__(self):
                self.urls = []

            def download(self, url):
                self.urls.append(url)
                return SimpleNamespace(content=b"original-product-image")

        class Runtime:
            health = SimpleNamespace(ready=True)

            def __init__(self):
                self.calls = []

            def generate_scene(self, scene, product, reference_image, *, seed=None):
                self.calls.append((scene, product, reference_image, seed))
                return b"generated-scene-mp4"

        plan = build_scene_plan(
            product_name="Luminária",
            reference_image_url="https://cdn.example.com/lamp.jpg",
            style="UGC",
            total_seconds=20,
            scene_count=4,
        )
        durable_payload = payload_from_scene_plan(plan)
        downloader = Downloader()
        runtime = Runtime()
        local_adapter = LocalVideoModelAdapter(runtime, downloader, base_seed=2026)
        generator = WorkerSceneGenerator(GenerationWorker(local_adapter))

        outputs = generator.generate_scenes(durable_payload)

        self.assertEqual(outputs, [b"generated-scene-mp4"] * 4)
        self.assertEqual(downloader.urls, ["https://cdn.example.com/lamp.jpg"] * 4)
        self.assertEqual(len(runtime.calls), 4)
        self.assertTrue(all(
            call[2] == b"original-product-image" for call in runtime.calls
        ))
        seeds = [call[3] for call in runtime.calls]
        self.assertEqual(len(set(seeds)), 4)
        self.assertTrue(all(
            isinstance(seed, int) and 0 <= seed <= 0x7FFFFFFF
            for seed in seeds
        ))

    def test_rejects_malformed_payload_before_inference(self):
        adapter = FakeAdapter()
        generator = WorkerSceneGenerator(GenerationWorker(adapter))
        invalid = payload()
        invalid["scenes"] = [{"prompt": "Cena", "duration_seconds": True}]
        with self.assertRaises(PayloadRejected):
            generator.generate_scenes(invalid)
        self.assertEqual(adapter.calls, [])

    def test_rejects_missing_product_and_bad_scene_shape(self):
        invalid = payload()
        invalid["product"] = None
        with self.assertRaises(PayloadRejected):
            job_request_from_payload(invalid)
        invalid = payload()
        invalid["scenes"] = ["não é objeto"]
        with self.assertRaises(PayloadRejected):
            job_request_from_payload(invalid)

    def test_fails_closed_when_local_model_is_not_ready(self):
        class UnreadyAdapter:
            ready = False

            def generate_scene(self, scene, product):
                raise AssertionError("inference must not be called")

        generator = WorkerSceneGenerator(GenerationWorker(UnreadyAdapter()))
        with self.assertRaises(ModelNotConfigured):
            generator.generate_scenes(payload())


if __name__ == "__main__":
    unittest.main()
