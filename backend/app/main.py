import os
import time

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest

from app.data.mock_dataset import ALL_CONDITIONS, KNOWN_SYMPTOMS
from app.metrics import (
    HTTP_REQUEST_DURATION_SECONDS,
    HTTP_REQUESTS_TOTAL,
    PREDICT_REQUESTS_TOTAL,
    PREDICTION_CONFIDENCE,
    PREDICTIONS_BY_CONDITION_TOTAL,
)
from app.model import predict_conditions
from app.schemas import PredictResponse, SymptomRequest

NO_SYMPTOMS_MESSAGE = "Please enter at least one symptom"
NO_PREDICTION_MESSAGE = "Unable to predict conditions at this time"

app = FastAPI(
    title="WellSense AI - Symptom Checker API",
    description=(
        "Predicts potential health conditions from user-reported symptoms "
        "using a model trained on a mock dataset. For demonstration "
        "purposes only; not a real medical diagnosis."
    ),
    version="1.0.0",
)

# Frontend origin(s) allowed to call this API. Set FRONTEND_ORIGIN as a
# comma-separated env var in production (e.g. your Vercel URL); defaults
# to "*" so local development and the assessment demo just work.
_origins = os.environ.get("FRONTEND_ORIGIN", "*")
allow_origins = ["*"] if _origins == "*" else [o.strip() for o in _origins.split(",")]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allow_origins,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def record_request_metrics(request: Request, call_next):
    # All routes on this API are fixed (no path params), so the raw
    # path is safe to use as a label without a label-cardinality blowup.
    path = request.url.path
    start = time.perf_counter()
    response = await call_next(request)
    duration = time.perf_counter() - start

    if path != "/metrics":
        HTTP_REQUESTS_TOTAL.labels(
            method=request.method, path=path, status_code=response.status_code
        ).inc()
        HTTP_REQUEST_DURATION_SECONDS.labels(method=request.method, path=path).observe(
            duration
        )
    return response


@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/symptoms")
def list_known_symptoms():
    """Known symptom vocabulary, for the frontend to offer as suggestions."""
    return {"symptoms": KNOWN_SYMPTOMS, "conditions": ALL_CONDITIONS}


@app.post("/predict", response_model=PredictResponse)
def predict(payload: SymptomRequest):
    symptoms = [s for s in (payload.symptoms or []) if s and s.strip()]

    if not symptoms:
        PREDICT_REQUESTS_TOTAL.labels(outcome="validation_error").inc()
        raise HTTPException(status_code=400, detail=NO_SYMPTOMS_MESSAGE)

    predictions = predict_conditions(symptoms)

    if not predictions:
        PREDICT_REQUESTS_TOTAL.labels(outcome="no_match").inc()
        return PredictResponse(conditions=[], message=NO_PREDICTION_MESSAGE)

    PREDICT_REQUESTS_TOTAL.labels(outcome="matched").inc()
    PREDICTION_CONFIDENCE.observe(predictions[0].confidence)
    PREDICTIONS_BY_CONDITION_TOTAL.labels(condition=predictions[0].condition).inc()

    return PredictResponse(
        conditions=[
            {"condition": p.condition, "confidence": p.confidence} for p in predictions
        ],
        message=None,
    )
