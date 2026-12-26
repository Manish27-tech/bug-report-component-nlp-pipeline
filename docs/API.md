# API Guide

Start the service from the repository root after installing dependencies:

```bash
python -m uvicorn src.api:app --host 127.0.0.1 --port 8000
```

The committed `artifacts/model.joblib` is loaded at startup. Interactive OpenAPI docs are available at <http://127.0.0.1:8000/docs>.

## Endpoints

| Method | Path | Description |
| --- | --- | --- |
| `GET` | `/api/health` | Liveness check and selected model name |
| `GET` | `/api/components` | Supported component codes mapped to display names |
| `GET` | `/api/examples` | One reference holdout report per component |
| `GET` | `/api/model` | Model metadata, metrics, group and feature importances, examples |
| `POST` | `/api/predict` | Classify one bug report |
| `POST` | `/api/predict/batch` | Classify 1-16 bug reports |
| `GET` | `/` | Bug / Trace browser interface |

## Classify One Report

```bash
curl -X POST http://127.0.0.1:8000/api/predict \
  -H "Content-Type: application/json" \
  -d '{"text":"The checkout page fails with a card error, and the discount coupon applies twice to the order total."}'
```

Request schema:

```json
{"text": "string, 1 to 12000 characters"}
```

Illustrative response shape:

```json
{
  "code": "checkout",
  "component": "Checkout",
  "confidence": 0.94,
  "confidence_band": "very high",
  "probabilities": {"checkout": 0.94, "search": 0.01, "auth": 0.02, "notifications": 0.02, "reporting": 0.01},
  "profile_flags": ["checkout cues present"],
  "report_stats": {
    "word_count": 17,
    "sentence_count": 1,
    "checkout_count": 6,
    "search_count": 0,
    "auth_count": 0,
    "notification_count": 0,
    "reporting_count": 0
  },
  "top_drivers": [
    {"feature": "checkout_count", "group": "component_terms", "importance": 0.2285}
  ],
  "top_tokens": [
    {"token": "checkout", "weight": 1.2345, "direction": "supports"}
  ]
}
```

Field notes:

- `code` is one of `checkout`, `search`, `auth`, `notifications`, `reporting`.
- `component` is the human-readable display name; `auth` maps to `Authentication`.
- `confidence` is the maximum class probability; `confidence_band` maps it to `low` (< 0.50), `moderate` (< 0.70), `high` (< 0.90) or `very high`.
- `profile_flags` lists detected cue families, `multiple component cues present` when two or more families appear, and `short report` (< 25 words) or `long report` (> 75 words).
- `top_drivers` echoes the five highest holdout permutation importances from the training artifact.
- `top_tokens` lists TF-IDF tokens ranked by absolute linear contribution to the predicted class.

## Batch Classification

```bash
curl -X POST http://127.0.0.1:8000/api/predict/batch \
  -H "Content-Type: application/json" \
  -d '{"texts":[{"text":"The checkout page fails with a card error and the cart drops on refresh."},{"text":"The search index ignores the selected filter and returns zero results."}]}'
```

The request accepts 1-16 objects with a `text` field. Predictions are returned in the same order as `predictions`.

## Other Endpoints

```bash
curl http://127.0.0.1:8000/api/health
curl http://127.0.0.1:8000/api/components
curl http://127.0.0.1:8000/api/examples
curl http://127.0.0.1:8000/api/model
```

## Validation and Errors

| Condition | Status |
| --- | --- |
| Empty or missing `text` | 422 |
| Text longer than 12,000 characters | 422 |
| Empty `texts` list or more than 16 items | 422 |
| Model artifact missing at startup | `/api/health` returns 503 with training hint |

## Browser UI

Open <http://127.0.0.1:8000>. Bug / Trace loads model metrics and reference reports from the API, classifies text on submit, and renders component probabilities, confidence band, report statistics, flags and word evidence.
