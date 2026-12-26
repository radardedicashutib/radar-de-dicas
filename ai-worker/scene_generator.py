"""Validated bridge from durable job payloads to the local scene worker.

Expected payload shape:
{
  "product": {"name": "...", "image_url": "https://...", "notes": "..."},
  "style": "UGC",
  "format": "9:16",
  "scenes": [
    {"prompt": "...", "duration_seconds": 5,
     "reference_image_url": "https://... or null"}
  ]
}

This module performs no network or hosted inference calls. It delegates image
fetching to the configured local adapter and fails closed when the model is
not ready or the payload is malformed.
"""
from __future__ import annotations

from typing import Mapping

from scene_planner import ScenePlan
from worker import (
    GenerationWorker,
    ModelNotConfigured,
    ProductRequest,
    SceneRequest,
    VideoJobRequest,
    validate_job_request,
)


class PayloadRejected(ValueError):
    pass


def payload_from_scene_plan(plan: ScenePlan, *, product_notes: str = "") -> dict:
    """Convert the deterministic planner output into the durable worker payload."""
    if not isinstance(plan, ScenePlan):
        raise PayloadRejected("Plano de cenas inválido.")
    if not isinstance(product_notes, str):
        raise PayloadRejected("As observações do produto precisam ser texto.")
    return {
        "product": {
            "name": plan.product_name,
            "image_url": plan.reference_image_url,
            "notes": product_notes,
        },
        "style": plan.style,
        "format": plan.format,
        "scenes": [
            {
                "prompt": scene.prompt,
                "duration_seconds": scene.duration_seconds,
                "reference_image_url": plan.reference_image_url,
            }
            for scene in plan.scenes
        ],
    }


def job_request_from_payload(payload: Mapping) -> VideoJobRequest:
    if not isinstance(payload, Mapping):
        raise PayloadRejected("O conteúdo do trabalho precisa ser um objeto.")
    product_data = payload.get("product")
    scenes_data = payload.get("scenes")
    if not isinstance(product_data, Mapping):
        raise PayloadRejected("Dados do produto ausentes ou inválidos.")
    if not isinstance(scenes_data, list):
        raise PayloadRejected("A lista de cenas está ausente ou inválida.")

    name = product_data.get("name")
    image_url = product_data.get("image_url")
    notes = product_data.get("notes", "")
    if image_url is not None and not isinstance(image_url, str):
        raise PayloadRejected("A referência do produto precisa ser uma URL.")
    if not isinstance(notes, str):
        raise PayloadRejected("As observações do produto precisam ser texto.")

    scenes = []
    for index, item in enumerate(scenes_data):
        if not isinstance(item, Mapping):
            raise PayloadRejected(f"A cena {index + 1} está inválida.")
        prompt = item.get("prompt")
        duration = item.get("duration_seconds")
        reference = item.get("reference_image_url")
        if reference is not None and not isinstance(reference, str):
            raise PayloadRejected(f"A referência da cena {index + 1} é inválida.")
        if not isinstance(duration, int) or isinstance(duration, bool):
            raise PayloadRejected(f"A duração da cena {index + 1} é inválida.")
        scenes.append(SceneRequest(prompt, duration, reference))

    request = VideoJobRequest(
        product=ProductRequest(name, image_url, notes),
        style=payload.get("style"),
        format=payload.get("format"),
        scenes=scenes,
    )
    try:
        validate_job_request(request)
    except (AttributeError, TypeError, ValueError) as exc:
        raise PayloadRejected(str(exc)) from None
    return request


class WorkerSceneGenerator:
    """Pipeline SceneGenerator backed by the configured local GenerationWorker."""

    def __init__(self, worker: GenerationWorker):
        self.worker = worker

    def generate_scenes(self, payload: dict) -> list[bytes]:
        request = job_request_from_payload(payload)
        if not self.worker.ready:
            raise ModelNotConfigured("O modelo local não está pronto para gerar cenas.")
        return self.worker.generate(request)
