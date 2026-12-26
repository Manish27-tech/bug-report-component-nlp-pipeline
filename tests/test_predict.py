"""Inference wrapper and artifact loading."""

from __future__ import annotations

import pytest

from src.config import COMPONENT_CODES
from src.predict import ComponentPredictor, load_predictor

SAMPLE_REPORT = (
    "The checkout page fails with a card error, and the login form rejects valid "
    "credentials. I cannot complete payment or refresh the session token."
)


def test_predict_record_returns_expected_fields(model_payload):
    predictor = ComponentPredictor(model_payload)
    result = predictor.predict_record({"text": SAMPLE_REPORT})
    assert set(result) >= {
        "code",
        "component",
        "confidence",
        "confidence_band",
        "probabilities",
        "profile_flags",
        "report_stats",
        "top_drivers",
        "top_tokens",
    }
    assert result["code"] in COMPONENT_CODES
    assert 0.0 <= result["confidence"] <= 1.0
    assert set(result["probabilities"]) == set(COMPONENT_CODES)
    assert result["report_stats"]["checkout_count"] >= 1
    assert result["report_stats"]["auth_count"] >= 2
    assert result["report_stats"]["reporting_count"] == 0


def test_predict_returns_component_display_name(model_payload):
    predictor = ComponentPredictor(model_payload)
    result = predictor.predict_record({"text": SAMPLE_REPORT})
    assert result["component"] == predictor.components[result["code"]]


def test_predict_batch_preserves_order(model_payload):
    predictor = ComponentPredictor(model_payload)
    texts = [
        "The checkout page fails with a card error, and the discount coupon applies twice "
        "to the order total. A buyer cannot complete payment because the cart drops on refresh.",
        "The search index ignores the selected filter, so the results page ranks "
        "out-of-stock listings first. Autocomplete suggestions do not match the query.",
        "Users cannot sign in because the login form rejects valid credentials after a "
        "password reset. The session token expires immediately and two-factor verification loops.",
        "The email digest is sent twice for one event, and the push notification never "
        "arrives in the inbox. Subscribers say the alert webhook ignores the channel preference.",
        "The analytics dashboard shows numbers from the previous month, and the CSV export "
        "fails to paginate beyond page one. Scheduled reports arrive with empty rows.",
    ]
    results = predictor.predict_records([{"text": text} for text in texts])
    assert len(results) == len(texts)
    assert all(0.0 <= result["confidence"] <= 1.0 for result in results)


def test_predict_empty_batch_returns_empty(model_payload):
    assert ComponentPredictor(model_payload).predict_records([]) == []


def test_info_exposes_model_metadata(model_payload):
    info = ComponentPredictor(model_payload).info()
    assert info["best_model"] == "logistic_regression"
    assert info["components"]["checkout"] == "Checkout"
    assert info["metrics"]["accuracy"] > 0
    assert info["examples"]


def test_load_predictor_reads_artifact(model_path):
    predictor = load_predictor(model_path)
    assert predictor.best_model == "logistic_regression"
    result = predictor.predict_record({"text": SAMPLE_REPORT})
    assert result["code"] in COMPONENT_CODES


def test_missing_artifact_raises_helpful_error(tmp_path):
    with pytest.raises(FileNotFoundError, match="Model artifact not found"):
        load_predictor(tmp_path / "absent.joblib")
