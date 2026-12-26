"""Project paths and bug-report component classification settings."""

from __future__ import annotations

from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
ARTIFACTS_DIR = ROOT_DIR / "artifacts"
REPORTS_DIR = ROOT_DIR / "reports"
DATA_DIR = ROOT_DIR / "data"
WEB_DIR = ROOT_DIR / "web"
MODEL_PATH = ARTIFACTS_DIR / "model.joblib"
METADATA_PATH = ARTIFACTS_DIR / "metadata.json"
DATASET_PATH = DATA_DIR / "bug_reports.csv"

RANDOM_STATE = 42
DEFAULT_CV_FOLDS = 3

TARGET = "component"
TEXT_COLUMN = "text"
COMPONENTS = {
    "checkout": "Checkout",
    "search": "Search",
    "auth": "Authentication",
    "notifications": "Notifications",
    "reporting": "Reporting",
}
COMPONENT_CODES = list(COMPONENTS)

STAT_FEATURES = [
    "word_count",
    "sentence_count",
    "checkout_count",
    "search_count",
    "auth_count",
    "notification_count",
    "reporting_count",
]
FEATURE_NAMES = [TEXT_COLUMN] + STAT_FEATURES
FEATURE_GROUPS = {
    "content": [TEXT_COLUMN],
    "length": ["word_count", "sentence_count"],
    "component_terms": [
        "checkout_count",
        "search_count",
        "auth_count",
        "notification_count",
        "reporting_count",
    ],
}

CONFIDENCE_BANDS = (
    (0.50, "low"),
    (0.70, "moderate"),
    (0.90, "high"),
    (1.01, "very high"),
)
