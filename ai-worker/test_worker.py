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
        product=ProductRequest(
            name="Produto de teste",
            image_url="https://cdn.example.com/product.jpg",
        ),
        style="UGC",
        format="9:16",
        scenes=[SceneRequest("Pessoa apresenta o produto fiel à referência.", 5)],
    )


class WorkerContractTests(unittest.TestCase):
    def test_valid_job_is_accepted(self):
        validate_job_request(valid_job())

    def test_invalid_format_is_rejected(self):
        job = valid_job()
        invalid = VideoJobRequest(job.product, job.style, "16:9", job.scenes)
        with self.assertRaises(ValueError):
            validate_job_request(invalid)

    def test_invalid_scene_duration_is_rejected(self):
        job = valid_job()
        invalid = VideoJobRequest(
            job.product, job.style, job.format,
            [SceneRequest("Cena", 30)],
        )
        with self.assertRaises(ValueError):
            validate_job_request(invalid)

    def test_private_or_plain_http_reference_is_rejected(self):
        job = valid_job()
        invalid = VideoJobRequest(
            ProductRequest("Produto", "http://127.0.0.1/secret"),
            job.style, job.format, job.scenes,
        )
        with self.assertRaises(ValueError):
            validate_job_request(invalid)

    def test_worker_does_not_fake_generation_without_model(self):
        worker = GenerationWorker()
        self.assertFalse(worker.ready)
        with self.assertRaises(ModelNotConfigured):
            worker.generate(valid_job())


if __name__ == "__main__":
    unittest.main()
