"""FastAPI component endpoints."""

from __future__ import annotations

from src.config import COMPONENT_CODES

REPORT_TEXT = (
    "The checkout page fails with a card error, and the login form rejects valid "
    "credentials. I cannot complete payment or refresh the session token."
)


def test_health_reports_model(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "ok"
    assert payload["model"] == "logistic_regression"


def test_components_endpoint_lists_five_components(client):
    payload = client.get("/api/components").json()
    assert len(payload["components"]) == 5
    assert payload["components"]["checkout"] == "Checkout"
    assert payload["components"]["notifications"] == "Notifications"


def test_model_endpoint_returns_metadata(client):
    payload = client.get("/api/model").json()
    for key in (
        "best_model",
        "metrics",
        "group_importance",
        "feature_importance",
        "examples",
        "components",
    ):
        assert key in payload
    assert payload["metrics"]["accuracy"] > 0


def test_examples_endpoint_returns_reference_reports(client):
    payload = client.get("/api/examples").json()
    assert len(payload["examples"]) >= 5
    assert all("profile" in example for example in payload["examples"])


def test_predict_endpoint_returns_component(client):
    response = client.post("/api/predict", json={"text": REPORT_TEXT})
    assert response.status_code == 200
    payload = response.json()
    assert payload["code"] in COMPONENT_CODES
    assert payload["component"]
    assert 0.0 <= payload["confidence"] <= 1.0
    assert isinstance(payload["probabilities"], dict)
    assert isinstance(payload["profile_flags"], list)
    assert isinstance(payload["top_tokens"], list)
    assert payload["report_stats"]["word_count"] > 0


def test_batch_endpoint_scores_multiple_reports(client):
    response = client.post(
        "/api/predict/batch",
        json={
            "texts": [
                {
                    "text": "The checkout page fails with a card error, and the discount "
                    "coupon applies twice to the order total."
                },
                {
                    "text": "The search index ignores the selected filter, so the results "
                    "page ranks out-of-stock listings first."
                },
            ]
        },
    )
    assert response.status_code == 200
    assert len(response.json()["predictions"]) == 2


def test_predict_rejects_blank_text(client):
    assert client.post("/api/predict", json={"text": ""}).status_code == 422


def test_predict_rejects_missing_text(client):
    assert client.post("/api/predict", json={}).status_code == 422


def test_batch_rejects_empty_list(client):
    assert client.post("/api/predict/batch", json={"texts": []}).status_code == 422


def test_index_serves_interface(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "Bug / Trace" in response.text
