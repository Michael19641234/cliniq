from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException

from schemas.input_schema import ClinicalInputSchema
from schemas.output_schema import DiagnosisItem, DiagnosisResponseSchema
from services.inference_service import DEFAULT_MODEL_DIR, encode_input, load_model_bundle, predict_top5
from services.shap_service import compute_shap_raw, top5_from_raw
from services.treatment_service import get_treatment

model_bundle = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        model_bundle["bundle"] = load_model_bundle(DEFAULT_MODEL_DIR)
    except FileNotFoundError:
        # Model artefacts not trained yet -- /infer/ will 503 until
        # `python training/train.py` has been run to produce them.
        model_bundle["bundle"] = None
    yield


app = FastAPI(title="ClinIQ ML Service", lifespan=lifespan)


@app.get("/health")
def health():
    return {"status": "ok", "model_loaded": model_bundle.get("bundle") is not None}


@app.post("/infer/", response_model=DiagnosisResponseSchema)
def infer(clinical_input: ClinicalInputSchema):
    bundle = model_bundle.get("bundle")
    if bundle is None:
        raise HTTPException(status_code=503, detail="Model artefacts not loaded. Run training/train.py first.")

    feature_vector = encode_input(bundle, clinical_input)
    top5 = predict_top5(bundle, feature_vector)
    raw_shap = compute_shap_raw(bundle, feature_vector)

    diagnoses = []
    for rank, (class_index, probability) in enumerate(top5, start=1):
        class_info = bundle.class_vocabulary[str(class_index)]
        disease_label = class_info["disease_label"]
        shap_top5 = top5_from_raw(bundle, raw_shap, class_index)
        diagnoses.append(
            DiagnosisItem(
                rank=rank,
                disease_label=disease_label,
                icd10_code=class_info["icd10_code"],
                probability=probability,
                shap_top5=shap_top5,
                treatment=get_treatment(bundle, disease_label),
            )
        )

    return DiagnosisResponseSchema(diagnoses=diagnoses)
