import httpx
from django.conf import settings

from apps.inference.feature_builder import build_inference_payload


class InferenceServiceError(Exception):
    """Raised when the FastAPI ML service is unreachable or returns an error."""


def run_inference(record):
    """POST the clinical record's feature payload to FastAPI /infer/ and
    return the parsed `diagnoses` list (top-5, ranked)."""
    payload = build_inference_payload(record)
    url = f"{settings.FASTAPI_ML_URL.rstrip('/')}/infer/"
    try:
        response = httpx.post(url, json=payload, timeout=settings.FASTAPI_ML_TIMEOUT_SECONDS)
        response.raise_for_status()
    except httpx.HTTPError as exc:
        raise InferenceServiceError(f"ML service call failed: {exc}") from exc
    return response.json()["diagnoses"]
