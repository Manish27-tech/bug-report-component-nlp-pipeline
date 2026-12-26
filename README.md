# Bug Report Component NLP Pipeline

An end-to-end, CPU-friendly NLP pipeline that routes short bug reports to **five software components**: Checkout, Search, Authentication, Notifications and Reporting. It combines word TF-IDF with report-length and component-cue signals (word count, sentence count, checkout, search, auth, notification and reporting keyword counts), compares four classifiers under stratified cross-validation, evaluates once on a holdout split, explains predictions with permutation importance and word-level evidence, and ships with a FastAPI service, browser UI, tests, CI and documentation.

This is a new portfolio project distinct from my earlier NLP work on news topics, movie sentiment, support intents, phishing email, toxic comments, language identification, resume role classification, medical specialty routing, legal contract clause classification, document type classification, support-ticket priority triage, job-posting seniority classification, emotion classification, readability-level classification, recipe cuisine classification and product-review aspect classification. Here the task is **five-component bug-report triage** from report text plus length and component-term signals.

> **Synthetic benchmark.** Bug reports are generated from component-specific templates with controlled label noise. Metrics validate pipeline mechanics, leakage control and reproducibility. They do not measure real-world bug triage and must not be used for engineering prioritization, incident response, release or hiring decisions.

## Highlights

- Five-component bug-report triage: `checkout`, `search`, `auth`, `notifications`, `reporting`
- Word TF-IDF (1-2 grams, sublinear) plus seven signals: word count, sentence count, checkout count, search count, auth count, notification count and reporting count
- Logistic regression, calibrated linear SVM, SGD log-loss and multinomial Naive Bayes
- 3-fold stratified CV scored on accuracy, balanced accuracy, macro/weighted F1, ROC AUC OVR and log loss
- Holdout evaluation with a 5x5 confusion matrix and per-component quality chart
- Permutation importance by input and by group (`content`, `length`, `component_terms`)
- Per-prediction word cues with supports/opposes direction, report flags and confidence bands
- FastAPI JSON API, batch endpoint and dependency-free browser UI ("Bug / Trace")
- Deterministic dataset builder, committed model artifact, 66 pytest tests and GitHub Actions CI
- MIT licensed

## Results (synthetic holdout, 600 bug reports)

Model selection uses mean cross-validated macro F1. Logistic regression, calibrated linear SVM and multinomial Naive Bayes tied at 0.9704 CV macro F1; `logistic_regression` was selected as the first entry in the registry and offers strong calibration and direct word-level interpretability.

| Metric | Value |
| --- | --- |
| Accuracy | 0.9733 |
| Balanced accuracy | 0.9733 |
| Macro F1 | 0.9733 |
| Weighted F1 | 0.9733 |
| ROC AUC (OVR) | 0.9856 |
| Log loss | 0.1738 |

Cross-validation (3 folds, mean scores):

| Model | Accuracy | Macro F1 | ROC AUC | Log loss |
| --- | ---: | ---: | ---: | ---: |
| Logistic regression | 0.9704 | 0.9704 | 0.9841 | 0.1943 |
| Linear SVM (calibrated) | 0.9704 | 0.9704 | 0.9836 | 0.1809 |
| SGD log-loss | 0.9604 | 0.9604 | 0.9828 | 0.4253 |
| Multinomial NB (text only) | 0.9704 | 0.9704 | 0.9812 | 0.7509 |

Per-component holdout results:

| Component | Precision | Recall | F1 | Support |
| --- | ---: | ---: | ---: | ---: |
| Checkout | 0.9667 | 0.9667 | 0.9667 | 120 |
| Search | 0.9833 | 0.9752 | 0.9793 | 121 |
| Authentication | 0.9750 | 0.9832 | 0.9791 | 119 |
| Notifications | 0.9583 | 0.9664 | 0.9623 | 119 |
| Reporting | 0.9833 | 0.9752 | 0.9793 | 121 |

Grouped permutation importance on the holdout split was **91.45% component terms**, **8.55% content** and **0.00% length**. For this synthetic benchmark, the explicit cue counters carry most of the incremental signal even alongside a 6,000-feature word TF-IDF block; the TF-IDF content block remains a meaningful second contributor and all groups are computed, validated and exposed in the API.

## Dataset

Rebuild the committed CSV deterministically:

```bash
python scripts/build_dataset.py
```

- 3,000 bug reports: 2,400 train / 600 test
- 480 train + 120 test reports generated per component before label noise
- Component-specific banks of 5 subject phrases, 6 issue phrases, 5 descriptors, 6 sentence templates and 3 shared tails
- 3-4 sentences per report sampled from a 6-sentence template bank, with optional shared closing tails
- 3% random label flips to another supported component
- Final shuffle with stable `B00000`-style report IDs

Columns: `report_id`, `text`, `word_count`, `sentence_count`, `checkout_count`, `search_count`, `auth_count`, `notification_count`, `reporting_count`, `component`, `split`.

Only the training split is used for cross-validation and model selection. The holdout split is scored once with the selected estimator.

## Pipeline

1. **Generate** a balanced, deterministic bug-report stream (`src/generator.py`).
2. **Validate** schema, supported component codes, split integrity, component coverage, feature completeness and non-empty text (`src/data.py`).
3. **Preprocess** text with word TF-IDF and median-impute, standardize numeric length and component-term signals (`src/features.py`).
4. **Compare** four classifiers with 3-fold stratified CV (`src/models.py`).
5. **Select** the best mean macro F1 and refit on the full training split.
6. **Evaluate** once on holdout; export metrics, confusion matrix, per-class chart, CV comparison and corpus chart (`src/evaluate.py`).
7. **Explain** with permutation importance and linear word-level cues (`src/explain.py`).
8. **Serve** the artifact with FastAPI and the browser UI (`src/api.py`, `web/`).

## Quickstart

```bash
python -m pip install -r requirements.txt
python scripts/build_dataset.py
python -m src.train --cv-folds 3
python -m pytest
python -m ruff check src tests scripts
```

Serve the app:

```bash
python -m uvicorn src.api:app --host 127.0.0.1 --port 8000
```

Open <http://127.0.0.1:8000>. The committed `artifacts/model.joblib` and `artifacts/metadata.json` let the API start without retraining.

CLI examples:

```bash
python scripts/predict_example.py
python scripts/predict_example.py --file examples/search_example.json
python -m src predict --text "The checkout page fails with a card error, and the discount coupon applies twice to the order total."
python -m src info
```

## API

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/api/health` | Liveness and model name |
| `GET` | `/api/components` | Supported component codes and names |
| `GET` | `/api/examples` | One reference holdout report per component |
| `GET` | `/api/model` | Metadata, metrics, importances and examples |
| `POST` | `/api/predict` | Classify one bug report |
| `POST` | `/api/predict/batch` | Classify 1-16 bug reports |
| `GET` | `/` | Browser interface |

```bash
curl -X POST http://127.0.0.1:8000/api/predict \
  -H "Content-Type: application/json" \
  -d '{"text":"The checkout page fails with a card error, and the discount coupon applies twice to the order total."}'
```

The live model returns the full probability distribution, flags, statistics, drivers and word cues.

## Project Structure

```text
.github/workflows/ci.yml    # lint, dataset rebuild, tests, train, readiness
artifacts/                  # committed model.joblib + metadata.json
data/bug_reports.csv        # committed synthetic dataset
docs/                       # architecture, model card, data card, API guide
examples/                   # checkout, search and authentication report payloads
reports/                    # metrics, JSON summaries and generated figures
scripts/                    # dataset build, readiness, example scoring
src/                        # config, generator, features, models, train, API
tests/                      # 66-test pytest suite
web/                        # browser interface
Dockerfile
Makefile
pyproject.toml
requirements.txt
```

## Docker

```bash
docker build -t bug-trace .
docker run --rm -p 8000:8000 bug-trace
```

The image rebuilds the dataset, trains the reference pipeline and serves the API with a health check.

## Engineering Notes

- **Determinism:** fixed seed, fixed split, fixed random states for CV, estimators and permutation importance.
- **Leakage control:** TF-IDF, imputer and scaler live inside the scikit-learn pipeline and are fitted inside each CV fold.
- **Model selection:** cross-validated macro F1; ROC AUC and log loss are reported as secondary checks. Holdout is untouched until final evaluation.
- **Serialization:** one joblib payload stores the model, component registry, metrics, importances, confidence bands and UI examples.
- **Tests:** 66 tests cover configuration, generator determinism, validation, features, model registry, metrics, explanations, inference, API contracts and training orchestration.
- **Lint and CI:** ruff (`E`, `F`, `I`, `B`) and GitHub Actions on Python 3.11.
- **Offline:** no network or external corpus is required.

## Limitations

- Template-generated bug reports are repetitive and cleaner than real issue trackers with stack traces, logs, code snippets, screenshots, typos and terse one-line reports.
- Real bug reports often span several components at once; the benchmark assigns exactly one noisy component label per report.
- Component vocabulary is deliberately separable, so results overstate accuracy compared with real-world bug triage.
- Random uniform label noise does not represent cross-component, ambiguous or duplicate reports.
- Checkout, search, auth, notification and reporting counters are transparent English keyword heuristics, not exhaustive software taxonomies.
- Five coarse component labels only; no severity, reproducibility, regression, security, ownership or effort estimation.
- **Not for engineering prioritization, incident response, release gating, security triage, performance review or any high-stakes assessment.**

## Ethical Use

Component predictions can affect issue routing, on-call workload, release timing and engineering metrics. This project is a synthetic benchmark and portfolio demonstration only. It has not been validated for production use, fairness, repository bias or real issue-tracker data. Any real-world deployment would require human oversight, representative licensed issue corpora across projects and languages, multi-label annotation policy, calibration monitoring and privacy, security and legal review.

## License

MIT. See [LICENSE](LICENSE).
