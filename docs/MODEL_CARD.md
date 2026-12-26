# Model Card

## Model Details

- **Project:** `bug-report-component-nlp-pipeline`
- **Task:** Five-component bug-report triage
- **Labels:** `checkout` (Checkout), `search` (Search), `auth` (Authentication), `notifications` (Notifications), `reporting` (Reporting)
- **Selected model:** Logistic regression (`C=4.0`, `class_weight="balanced"`, `max_iter=2000`)
- **Features:** Word TF-IDF (1-2 grams, sublinear, max 6,000) plus seven numeric signals: word count, sentence count, checkout count, search count, auth count, notification count and reporting count
- **Artifact:** `artifacts/model.joblib` with metadata in `artifacts/metadata.json`
- **License:** MIT

## Intended Use

This model is a synthetic benchmark and portfolio demonstration. It illustrates an end-to-end NLP workflow: deterministic data generation, validation, leakage-safe preprocessing, model comparison, holdout evaluation, explainability and API serving. It is intended for pipeline validation, reproducibility checks and teaching.

It is **not** intended for engineering prioritization, incident response, release gating, security triage, performance evaluation or any high-stakes assessment.

## Training Data

- 2,400 training reports and 600 holdout reports from `data/bug_reports.csv`.
- Reports are generated from component-specific template banks (five subject phrases, six issue phrases, five descriptors, six sentence templates per component; 3-4 sentences per report; optional shared closing tails).
- 3% of rows receive a random label flip to another supported component.
- After noise, the training split contains Checkout 482, Search 474, Authentication 480, Notifications 485 and Reporting 479 rows. The holdout split contains Checkout 120, Search 121, Authentication 119, Notifications 119 and Reporting 121 rows.
- Mean report length in training is 55.3 words and 3.8 sentences.

## Evaluation

Model selection uses 3-fold stratified cross-validation on the training split with mean macro F1 as the primary metric.

| Candidate | CV Accuracy | CV Macro F1 | CV ROC AUC | CV Log loss |
| --- | ---: | ---: | ---: | ---: |
| Logistic regression | 0.9704 | 0.9704 | 0.9841 | 0.1943 |
| Linear SVM (calibrated) | 0.9704 | 0.9704 | 0.9836 | 0.1809 |
| SGD log-loss | 0.9604 | 0.9604 | 0.9828 | 0.4253 |
| Multinomial NB (text only) | 0.9704 | 0.9704 | 0.9812 | 0.7509 |

Logistic regression was selected as the first registry entry among the three models tied at 0.9704 CV macro F1.

Holdout results (600 reports, scored once):

| Metric | Value |
| --- | --- |
| Accuracy | 0.9733 |
| Balanced accuracy | 0.9733 |
| Macro F1 | 0.9733 |
| Weighted F1 | 0.9733 |
| ROC AUC (OVR) | 0.9856 |
| Log loss | 0.1738 |

| Component | Precision | Recall | F1 | Support |
| --- | ---: | ---: | ---: | ---: |
| Checkout | 0.9667 | 0.9667 | 0.9667 | 120 |
| Search | 0.9833 | 0.9752 | 0.9793 | 121 |
| Authentication | 0.9750 | 0.9832 | 0.9791 | 119 |
| Notifications | 0.9583 | 0.9664 | 0.9623 | 119 |
| Reporting | 0.9833 | 0.9752 | 0.9793 | 121 |

The most frequent holdout confusions were Checkout predicted as Notifications (2), Notifications predicted as Checkout (2) and Notifications predicted as Authentication (2).

## Explainability

Grouped permutation importance on the holdout split (macro F1, four repeats):

| Group | Share |
| --- | ---: |
| Component terms | 91.45% |
| Content | 8.55% |
| Length | 0.00% |

Top individual features: `checkout_count` (0.2285), `auth_count` (0.1530), `notification_count` (0.0468), `text` (0.0448), `search_count` (0.0282), `reporting_count` (0.0229), `word_count` (0.0000) and `sentence_count` (0.0000).

Each prediction includes linear word cues (TF-IDF value times predicted-class coefficient) and rule-based profile flags. Cues are directional evidence, not causal explanations.

## Limitations

- Synthetic template reports are repetitive and cleaner than real issue-tracker reports containing stack traces, logs, code blocks, screenshots, typos and terse titles.
- The benchmark assumes one component label per report, while real reports often span several components, duplicate other issues or need reassignment.
- Component terms are strongly separable by construction, so benchmark accuracy overstates real-world triage performance.
- Label noise is uniform and random; it does not model genuinely ambiguous, cross-component or duplicate reports.
- Keyword counters are transparent English heuristics and do not cover paraphrases, code identifiers, negation or non-English reports.
- No severity, reproducibility, security, regression, ownership or effort estimation.

## Ethical Considerations

Component triage can influence issue routing, on-call workload, release timing and engineering performance metrics. This model was trained only on synthetic templates and has not been evaluated for fairness, calibration on real trackers or project bias. Any real-world use requires representative licensed issue data, human review, multi-label annotation policy, ongoing monitoring and privacy, security and legal review.
