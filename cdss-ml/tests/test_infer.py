import sys
from pathlib import Path

from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import main as main_module
from services.inference_service import load_model_bundle

VALID_PAYLOAD = {
    "symptoms": ["fever", "cough", "fatigue"],
    "lab_values": {"wbc": 11.5, "crp": 8.0},
    "vital_signs": {"temp_c": 38.5},
    "age": 34,
    "gender": "FEMALE",
    "chronic_flags": [],
}


def _client(small_model_dir):
    main_module.model_bundle["bundle"] = load_model_bundle(small_model_dir)
    return TestClient(main_module.app)


def test_infer_returns_five_ranked_diagnoses(small_model_dir):
    client = _client(small_model_dir)
    response = client.post("/infer/", json=VALID_PAYLOAD)
    assert response.status_code == 200

    body = response.json()
    diagnoses = body["diagnoses"]
    assert len(diagnoses) == 5
    assert [d["rank"] for d in diagnoses] == [1, 2, 3, 4, 5]

    probabilities = [d["probability"] for d in diagnoses]
    assert probabilities == sorted(probabilities, reverse=True)
    for d in diagnoses:
        assert d["disease_label"]
        assert d["icd10_code"]
        assert d["treatment"]
        assert len(d["shap_top5"]) == 5
        for contribution in d["shap_top5"]:
            assert "feature" in contribution and "value" in contribution


def test_infer_rejects_invalid_age(small_model_dir):
    client = _client(small_model_dir)
    payload = {**VALID_PAYLOAD, "age": -5}
    response = client.post("/infer/", json=payload)
    assert response.status_code == 422


def test_health_endpoint_reports_model_loaded(small_model_dir):
    client = _client(small_model_dir)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["model_loaded"] is True


def test_infer_returns_503_when_model_not_loaded():
    main_module.model_bundle["bundle"] = None
    client = TestClient(main_module.app)
    response = client.post("/infer/", json=VALID_PAYLOAD)
    assert response.status_code == 503
