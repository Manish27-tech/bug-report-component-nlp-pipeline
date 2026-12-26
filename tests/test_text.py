"""Report statistics, component flags and confidence bands."""

from __future__ import annotations

from src.config import CONFIDENCE_BANDS
from src.text import compute_report_stats, confidence_band, profile_flags


def test_stats_count_checkout_cues():
    stats = compute_report_stats(
        "The checkout page fails with a card error, and the discount coupon applies "
        "twice to the order total. A buyer cannot complete payment because the cart "
        "drops the basket on refresh."
    )
    assert stats["word_count"] >= 20
    assert stats["sentence_count"] == 2
    assert stats["checkout_count"] == 10
    assert stats["search_count"] == 0
    assert stats["auth_count"] == 0


def test_stats_count_search_and_auth_cues():
    search_stats = compute_report_stats(
        "The search index ignores the selected filter, so the results page ranks "
        "out-of-stock listings first. Autocomplete suggestions do not match the query, "
        "and sorting the catalog times out."
    )
    assert search_stats["sentence_count"] == 2
    assert search_stats["search_count"] == 11
    auth_stats = compute_report_stats(
        "Users cannot sign in because the login form rejects valid credentials after "
        "a password reset. The session token expires immediately, and two-factor "
        "verification loops back to the sign-in page."
    )
    assert auth_stats["sentence_count"] == 2
    assert auth_stats["auth_count"] == 9
    assert auth_stats["checkout_count"] == 0


def test_stats_count_notification_and_reporting_cues():
    notification_stats = compute_report_stats(
        "The email digest is sent twice for one event, and the push notification never "
        "arrives in the inbox. Subscribers say the alert webhook ignores the "
        "notification channel preference."
    )
    assert notification_stats["notification_count"] == 10
    reporting_stats = compute_report_stats(
        "The analytics dashboard shows numbers from the previous month, and the CSV "
        "export fails to paginate beyond page one. Scheduled reports arrive with empty "
        "rows, so the summary table and revenue chart are inaccurate."
    )
    assert reporting_stats["reporting_count"] == 9
    assert reporting_stats["notification_count"] == 0


def test_stats_are_non_negative_for_plain_text():
    stats = compute_report_stats("The cat sat on the mat.")
    assert all(value >= 0 for value in stats.values())
    assert stats["word_count"] == 6
    assert stats["checkout_count"] == 0
    assert stats["search_count"] == 0
    assert stats["auth_count"] == 0
    assert stats["notification_count"] == 0
    assert stats["reporting_count"] == 0


def test_profile_flags_describe_report_signals():
    flags = profile_flags(
        "The checkout page fails with a card error, and the discount coupon applies "
        "twice to the order total. A buyer cannot complete payment, and the analytics "
        "dashboard export shows the wrong invoice summary."
    )
    assert "checkout cues present" in flags
    assert "reporting cues present" in flags
    assert "multiple component cues present" in flags
    assert "search cues present" not in flags
    assert "short report" not in flags


def test_profile_flags_warn_about_short_report():
    assert "short report" in profile_flags("The cat sat on the mat.")


def test_confidence_bands_map_boundaries():
    assert confidence_band(0.49, CONFIDENCE_BANDS) == "low"
    assert confidence_band(0.50, CONFIDENCE_BANDS) == "moderate"
    assert confidence_band(0.70, CONFIDENCE_BANDS) == "high"
    assert confidence_band(0.90, CONFIDENCE_BANDS) == "very high"
