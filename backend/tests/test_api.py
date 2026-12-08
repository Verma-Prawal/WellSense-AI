from fastapi.testclient import TestClient

from app.main import NO_PREDICTION_MESSAGE, NO_SYMPTOMS_MESSAGE, app

client = TestClient(app)


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_predict_with_valid_symptoms_returns_conditions_and_confidence():
    response = client.post("/predict", json={"symptoms": ["fever", "cough", "fatigue"]})
    assert response.status_code == 200

    body = response.json()
    assert body["message"] is None
    assert len(body["conditions"]) >= 1
    assert body["conditions"][0]["condition"] == "Flu"
    assert isinstance(body["conditions"][0]["confidence"], (int, float))


def test_predict_returns_at_least_three_conditions_for_a_clear_match():
    response = client.post(
        "/predict", json={"symptoms": ["headache", "nausea", "light sensitivity"]}
    )
    assert response.status_code == 200
    assert len(response.json()["conditions"]) >= 3


def test_predict_with_empty_symptoms_is_rejected():
    response = client.post("/predict", json={"symptoms": []})
    assert response.status_code == 400
    assert response.json()["detail"] == NO_SYMPTOMS_MESSAGE


def test_predict_with_missing_symptoms_field_is_rejected():
    response = client.post("/predict", json={})
    assert response.status_code == 400
    assert response.json()["detail"] == NO_SYMPTOMS_MESSAGE


def test_predict_with_only_blank_symptoms_is_rejected():
    response = client.post("/predict", json={"symptoms": ["   ", ""]})
    assert response.status_code == 400
    assert response.json()["detail"] == NO_SYMPTOMS_MESSAGE


def test_predict_with_unrecognised_symptoms_returns_fallback_message():
    response = client.post(
        "/predict", json={"symptoms": ["purple elephants", "time travel"]}
    )
    assert response.status_code == 200
    body = response.json()
    assert body["conditions"] == []
    assert body["message"] == NO_PREDICTION_MESSAGE


def test_list_known_symptoms():
    response = client.get("/symptoms")
    assert response.status_code == 200
    body = response.json()
    assert "Flu" in body["conditions"]
    assert "fever" in body["symptoms"]


def test_metrics_endpoint_exposes_prometheus_format():
    client.post("/predict", json={"symptoms": ["fever", "cough", "fatigue"]})

    response = client.get("/metrics")
    assert response.status_code == 200
    assert "text/plain" in response.headers["content-type"]

    body = response.text
    assert "predict_requests_total" in body
    assert "prediction_confidence_percent" in body
    assert "predictions_by_condition_total" in body
    assert "http_requests_total" in body
