import unittest
from types import SimpleNamespace

from local_model_adapter import LocalVideoModelAdapter
from worker import GenerationWorker, ModelNotConfigured, ProductRequest, SceneRequest, VideoJobRequest


class FakeDownloader:
    def __init__(self, content=b"reference-bytes"):
        self.content = content
        self.urls = []

    def download(self, url):
        self.urls.append(url)
        return SimpleNamespace(content=self.content)


class FakeRuntime:
    def __init__(self, ready=True, output=b"scene-video"):
        self.health = SimpleNamespace(ready=ready)
        self.calls = []
        self.output = output

    def generate_scene(self, scene, product, reference_image, *, seed=None):
        self.calls.append((scene, product, reference_image, seed))
        return self.output


class LocalModelAdapterTests(unittest.TestCase):
    def setUp(self):
        self.product = ProductRequest("Produto", "https://cdn.example.com/product.jpg")
        self.scene = SceneRequest("Pessoa demonstra o produto", 5)

    def test_downloads_product_image_and_sends_bytes_to_local_runtime(self):
        downloader = FakeDownloader()
        runtime = FakeRuntime()
        adapter = LocalVideoModelAdapter(runtime, downloader, base_seed=77)

        result = adapter.generate_scene(self.scene, self.product)

        self.assertEqual(result, b"scene-video")
        self.assertEqual(downloader.urls, [self.product.image_url])
        self.assertEqual(runtime.calls[0][2], b"reference-bytes")
        self.assertIsInstance(runtime.calls[0][3], int)
        self.assertGreaterEqual(runtime.calls[0][3], 0)

    def test_acceptance_can_supply_local_reference_image_without_downloading(self):
        downloader = FakeDownloader()
        runtime = FakeRuntime()
        adapter = LocalVideoModelAdapter(runtime, downloader)
        result = adapter.generate_scene(
            self.scene, ProductRequest("Produto", None), b"local-image-bytes", seed=42
        )
        self.assertEqual(result, b"scene-video")
        self.assertEqual(downloader.urls, [])
        self.assertEqual(runtime.calls[0][2], b"local-image-bytes")
        self.assertEqual(runtime.calls[0][3], 42)

    def test_invalid_explicit_seed_is_rejected(self):
        adapter = LocalVideoModelAdapter(FakeRuntime(), FakeDownloader())
        with self.assertRaises(ValueError):
            adapter.generate_scene(self.scene, self.product, seed=True)

    def test_scene_seed_is_reproducible_for_same_scene(self):
        first = FakeRuntime()
        second = FakeRuntime()
        LocalVideoModelAdapter(first, FakeDownloader(), base_seed=321).generate_scene(
            self.scene, self.product
        )
        LocalVideoModelAdapter(second, FakeDownloader(), base_seed=321).generate_scene(
            self.scene, self.product
        )
        self.assertEqual(first.calls[0][3], second.calls[0][3])

    def test_scene_reference_overrides_product_reference(self):
        scene = SceneRequest(
            "Close do produto", 4, "https://cdn.example.com/scene-reference.jpg"
        )
        downloader = FakeDownloader()
        adapter = LocalVideoModelAdapter(FakeRuntime(), downloader)
        adapter.generate_scene(scene, self.product)
        self.assertEqual(downloader.urls, [scene.reference_image_url])

    def test_missing_reference_is_rejected(self):
        with self.assertRaises(ValueError):
            LocalVideoModelAdapter(FakeRuntime(), FakeDownloader()).generate_scene(
                self.scene, ProductRequest("Produto", None)
            )

    def test_unready_runtime_does_not_download_or_generate(self):
        downloader = FakeDownloader()
        adapter = LocalVideoModelAdapter(FakeRuntime(ready=False), downloader)
        with self.assertRaises(RuntimeError):
            adapter.generate_scene(self.scene, self.product)
        self.assertEqual(downloader.urls, [])

    def test_rejects_empty_download_and_empty_model_output(self):
        with self.assertRaises(ValueError):
            LocalVideoModelAdapter(FakeRuntime(), FakeDownloader(b"")).generate_scene(
                self.scene, self.product
            )
        with self.assertRaises(RuntimeError):
            LocalVideoModelAdapter(
                FakeRuntime(output=b""), FakeDownloader()
            ).generate_scene(self.scene, self.product)


    def test_local_adapter_connects_to_generation_worker_contract(self):
        downloader = FakeDownloader()
        runtime = FakeRuntime()
        adapter = LocalVideoModelAdapter(runtime, downloader, base_seed=909)
        worker = GenerationWorker(adapter)
        job = VideoJobRequest(
            product=self.product,
            style="UGC",
            format="9:16",
            scenes=[
                SceneRequest("Apresentar o produto", 4),
                SceneRequest("Mostrar detalhe do produto", 4),
            ],
        )

        self.assertTrue(worker.ready)
        outputs = worker.generate(job)

        self.assertEqual(outputs, [b"scene-video", b"scene-video"])
        self.assertEqual(downloader.urls, [self.product.image_url, self.product.image_url])
        seeds = [call[3] for call in runtime.calls]
        self.assertEqual(len(set(seeds)), 2)
        self.assertTrue(all(isinstance(seed, int) and 0 <= seed <= 0x7FFFFFFF for seed in seeds))

    def test_worker_blocks_local_adapter_when_runtime_is_not_ready(self):
        downloader = FakeDownloader()
        adapter = LocalVideoModelAdapter(FakeRuntime(ready=False), downloader)
        worker = GenerationWorker(adapter)

        self.assertFalse(worker.ready)
        with self.assertRaises(ModelNotConfigured):
            worker.generate(VideoJobRequest(
                product=self.product,
                style="UGC",
                format="9:16",
                scenes=[self.scene],
            ))
        self.assertEqual(downloader.urls, [])

    def test_rejects_invalid_seed(self):
        with self.assertRaises(ValueError):
            LocalVideoModelAdapter(FakeRuntime(), FakeDownloader(), base_seed=-1)


if __name__ == "__main__":
    unittest.main()
