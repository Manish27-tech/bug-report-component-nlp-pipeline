# Data Card

## Dataset Summary

- **File:** `data/bug_reports.csv` (committed, deterministic)
- **Rows:** 3,000 synthetic bug reports
- **Splits:** 2,400 train / 600 test
- **Task:** Five-component bug-report triage
- **Labels:** `checkout`, `search`, `auth`, `notifications`, `reporting`
- **Generation script:** `scripts/build_dataset.py` (seed `42`)

## Collection and Generation

The corpus is fully synthetic and offline. For each component, `src/generator.py` creates 480 training rows and 120 test rows before label noise. Each row samples 3-4 sentences from a six-template bank for the component, fills placeholders from subject, issue and descriptor banks, and appends a shared closing tail with 30% probability.

Before shuffling, 3% of rows are assigned a random different component label to simulate label noise. Rows are shuffled with a fixed seed and assigned stable IDs `B00000` through `B02999`.

## Label Distribution

| Component code | Display name | Generated train | Train after noise | Generated test | Test after noise |
| --- | --- | ---: | ---: | ---: | ---: |
| `checkout` | Checkout | 480 | 482 | 120 | 120 |
| `search` | Search | 480 | 474 | 120 | 121 |
| `auth` | Authentication | 480 | 480 | 120 | 119 |
| `notifications` | Notifications | 480 | 485 | 120 | 119 |
| `reporting` | Reporting | 480 | 479 | 120 | 121 |
| **Total** | | **2,400** | **2,400** | **600** | **600** |

## Schema

| Column | Type | Description |
| --- | --- | --- |
| `report_id` | string | Stable row identifier (`B00000` style) |
| `text` | string | Synthetic bug-report text (3-4 sentences plus optional tail) |
| `word_count` | integer | Word-token count from `src/text.py` |
| `sentence_count` | integer | Sentence count split on `.`, `!`, `?` |
| `checkout_count` | integer | Checkout/cart/payment/order keyword matches |
| `search_count` | integer | Search/query/index/filter/sort keyword matches |
| `auth_count` | integer | Login/password/token/OAuth/session keyword matches |
| `notification_count` | integer | Email/push/alert/webhook/SMS keyword matches |
| `reporting_count` | integer | Report/dashboard/CSV/export/metric keyword matches |
| `component` | string | Target component code |
| `split` | string | `train` or `test` |

## Preprocessing

- Text: lowercase word TF-IDF with unigrams and bigrams, unicode accent stripping, sublinear TF, at most 6,000 features. Fitted inside each CV fold.
- Numeric signals: median imputation and standard scaling inside the pipeline. Fitted inside each CV fold.
- No external corpus, pretrained embeddings or network access is required.

## Quality Checks

`src/data.py` enforces:

- required columns are present;
- `split` contains only `train` and `test`;
- `component` contains only supported codes;
- no missing feature values;
- no empty report text;
- both splits are non-empty;
- every component appears in each split.

`scripts/check_ready.py` additionally verifies the committed split sizes (2,400 / 600), component count, preprocessed matrix shape and model artifact loadability.

## Descriptive Statistics

- Mean training report length: 55.3 words, 3.8 sentences.
- Training rows containing at least one cue from each family: Checkout 20.0%, Search 20.0%, Authentication 20.0%, Notifications 20.0%, Reporting 31.62%.
- The Reporting counter is slightly broader because the verb "report" also appears in notification templates ("Subscribers report that..."); this is expected overlap for a transparent keyword heuristic and is visible in the generated metrics.

## Intended Use and Limitations

This dataset exists to validate pipeline mechanics, leakage control, reproducibility and API behavior. It is not a sample of real issue-tracker reports. Template repetition, deliberate component separability, uniform random label noise and English-only keyword heuristics all limit real-world validity. Do not use it to make claims about actual software defects, team ownership, incident severity or release readiness, or as a substitute for licensed, consented, representative issue data.
