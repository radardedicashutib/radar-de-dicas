import unittest

from worker import (
    GenerationWorker,
    ModelNotConfigured,
    ProductRequest,
    SceneRequest,
    VideoJobRequest,
    validate_job_request,
)


def valid_job():
    return VideoJobRequest(
        product=ProductRequest("Produto de teste", "https://cdn.example.com/product.jpg"),
        style="UGC",
        format="9:16",
        scenes=[SceneRequest("Pessoa apresenta o produto fiel à referência.", 5)],
    )


class WorkerContractTests(unittest.TestCase):
    def test_valid_job_is_accepted(self):
        validate_job_request(valid_job())

    def test_invalid_format_is_rejected(self):
        job = valid_job()
        with self.assertRaises(ValueError):
            validate_job_request(VideoJobRequest(job.product, job.style, "16:9", job.scenes))

    def test_invalid_scene_duration_is_rejected(self):
        job = valid_job()
        with self.assertRaises(ValueError):
            validate_job_request(VideoJobRequest(
                job.product, job.style, job.format, [SceneRequest("Cena", 30)]
            ))

    def test_private_or_plain_http_reference_is_rejected(self):
        job = valid_job()
        with self.assertRaises(ValueError):
            validate_job_request(VideoJobRequest(
                ProductRequest("Produto", "http://127.0.0.1/secret"),
                job.style, job.format, job.scenes,
            ))

    def test_invalid_style_is_rejected(self):
        job = valid_job()
        with self.assertRaises(ValueError):
            validate_job_request(VideoJobRequest(job.product, "Unknown", job.format, job.scenes))

    def test_oversized_prompt_is_rejected(self):
        job = valid_job()
        with self.assertRaises(ValueError):
            validate_job_request(VideoJobRequest(
                job.product, job.style, job.format,
                [SceneRequest("x" * 2401, 5)],
            ))

    def test_worker_reports_local_adapter_not_ready(self):
        class UnreadyAdapter:
            ready = False

            def generate_scene(self, scene, product):
                raise AssertionError("generation must not start")

        worker = GenerationWorker(UnreadyAdapter())
        self.assertFalse(worker.ready)
        with self.assertRaises(ModelNotConfigured):
            worker.generate(valid_job())

    def test_worker_reports_ready_adapter(self):
        class ReadyAdapter:
            ready = True

            def generate_scene(self, scene, product):
                return b"scene-video"

        worker = GenerationWorker(ReadyAdapter())
        self.assertTrue(worker.ready)
        self.assertEqual(worker.generate(valid_job()), [b"scene-video"])

    def test_worker_does_not_fake_generation_without_model(self):
        worker = GenerationWorker()
        self.assertFalse(worker.ready)
        with self.assertRaises(ModelNotConfigured):
            worker.generate(valid_job())


if __name__ == "__main__":
    unittest.main()
