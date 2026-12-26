"""Bug-report statistics and component keyword signals shared by data and inference."""

from __future__ import annotations

import re

WORD_RE = re.compile(r"[A-Za-z0-9$%.,'!?/-]+")
SENTENCE_RE = re.compile(r"[.!?]+")
CHECKOUT_RE = re.compile(
    r"\b(?:checkout|cart|basket|payment|pay|paid|card|order|orders|coupon|promo|"
    r"purchase|buy|buyer|total|tax|invoice|charge|charged|refund|discount|wallet|"
    r"billing|receipt)\b",
    re.IGNORECASE,
)
SEARCH_RE = re.compile(
    r"\b(?:search|searches|searched|searching|query|queries|index|indexing|reindexing|"
    r"results?|filter|filters|filtering|ranking|rank|ranks|autocomplete|suggestions?|"
    r"relevance|facet|facets|sort|sorting|elasticsearch|opensearch|keyword|keywords|"
    r"catalog|listings?)\b",
    re.IGNORECASE,
)
AUTH_RE = re.compile(
    r"\b(?:login|logout|signin|sign-in|signup|sign-up|sign in|sign up|password|passwords|"
    r"token|tokens|oauth|sso|session|sessions|mfa|2fa|two-factor|credential|credentials|"
    r"authentication|authenticate|authorization|permission|permissions|role|roles|captcha|"
    r"verify|verification)\b",
    re.IGNORECASE,
)
NOTIFICATION_RE = re.compile(
    r"\b(?:notification|notifications|email|emails|push|alert|alerts|digest|reminder|"
    r"reminders|webhook|webhooks|sms|unsubscribe|subscriber|subscribers|template|templates|"
    r"delivery|bounce|bounced|inbox|newsletter|channel)\b",
    re.IGNORECASE,
)
REPORTING_RE = re.compile(
    r"\b(?:report|reports|reporting|dashboard|dashboards|export|exports|exported|exporting|"
    r"csv|spreadsheet|chart|charts|analytics|metric|metrics|summary|summaries|download|"
    r"downloads|scheduled|aggregate|aggregation|pagination|paginate|widgets?)\b",
    re.IGNORECASE,
)

CUE_FIELDS = (
    ("checkout_count", "checkout cues present"),
    ("search_count", "search cues present"),
    ("auth_count", "auth cues present"),
    ("notification_count", "notification cues present"),
    ("reporting_count", "reporting cues present"),
)


def compute_report_stats(text: str) -> dict:
    return {
        "word_count": len(WORD_RE.findall(text)),
        "sentence_count": len([part for part in SENTENCE_RE.split(text) if part.strip()]),
        "checkout_count": len(CHECKOUT_RE.findall(text)),
        "search_count": len(SEARCH_RE.findall(text)),
        "auth_count": len(AUTH_RE.findall(text)),
        "notification_count": len(NOTIFICATION_RE.findall(text)),
        "reporting_count": len(REPORTING_RE.findall(text)),
    }


def profile_flags(text: str) -> list[str]:
    stats = compute_report_stats(text)
    flags = [label for field, label in CUE_FIELDS if stats[field] > 0]
    if sum(stats[field] > 0 for field, _ in CUE_FIELDS) >= 2:
        flags.append("multiple component cues present")
    if stats["word_count"] < 25:
        flags.append("short report")
    if stats["word_count"] > 75:
        flags.append("long report")
    return flags


def confidence_band(confidence: float, bands) -> str:
    for threshold, label in bands:
        if confidence < threshold:
            return label
    return bands[-1][1]
