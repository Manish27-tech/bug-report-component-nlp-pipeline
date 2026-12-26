"""Deterministic synthetic bug-report corpus for five-component triage."""

from __future__ import annotations

import random

from .config import COMPONENTS, TARGET, TEXT_COLUMN
from .text import compute_report_stats

BANKS = {
    "checkout": {
        "items": [
            "the checkout page",
            "the payment form",
            "the shopping cart",
            "the order total",
            "the discount coupon",
        ],
        "issues": [
            "fails with a card error",
            "applies the coupon twice",
            "shows the wrong tax",
            "drops the basket on refresh",
            "charges the wrong total",
            "blocks payment without a receipt",
        ],
        "descriptors": ["broken", "inconsistent", "confusing", "slow", "misleading"],
        "sentences": [
            "The checkout flow broke when {item} {issue} during a purchase.",
            "A customer tried to pay for an order, but {item} {issue} before the payment completed.",
            "Our cart test shows {item} {issue}, and the order total does not match the invoice.",
            "This bug affects every buyer who adds a coupon and proceeds to checkout.",
            "The payment team reproduced {item} on staging and noticed the wrong charge on the receipt.",
            "Expected behavior: {item} keeps the cart total, discount and payment amount in sync.",
        ],
    },
    "search": {
        "items": [
            "the search bar",
            "the results page",
            "the product index",
            "the filter panel",
            "the autocomplete list",
        ],
        "issues": [
            "returns zero results for a valid query",
            "ignores the selected filter",
            "ranks out-of-stock listings first",
            "shows duplicate suggestions",
            "times out during sorting",
            "returns outdated catalog entries",
        ],
        "descriptors": ["irrelevant", "incomplete", "inconsistent", "slow", "unranked"],
        "sentences": [
            "Searching for a keyword in {item} returns broken results for every query.",
            "The search index seems outdated because {item} {issue} even after reindexing.",
            "When a shopper applies a filter, {item} {issue}, so the ranking becomes {descriptor}.",
            "The autocomplete suggestions do not match the typed query and the results page shows duplicates.",
            "A query with sorting enabled makes the catalog search time out.",
            "Expected behavior: {item} applies the filter, sorts the results and shows relevant suggestions.",
        ],
    },
    "auth": {
        "items": [
            "the login form",
            "the password reset flow",
            "the session token",
            "the OAuth callback",
            "the single sign-on redirect",
        ],
        "issues": [
            "rejects valid credentials",
            "expires immediately after login",
            "loops back to the sign-in page",
            "accepts an expired token",
            "fails two-factor verification",
            "returns a permission error for admins",
        ],
        "descriptors": ["blocked", "unstable", "insecure", "frustrating", "inconsistent"],
        "sentences": [
            "Users cannot sign in because {item} {issue} during authentication.",
            "After a password reset, {item} {issue} and the session drops.",
            "The login page shows an authorization error even when the credentials are valid.",
            "OAuth and SSO both fail: {item} {issue} before the permission check finishes.",
            "Two-factor verification is skipped, and the session token stays active after logout.",
            "Expected behavior: {item} validates credentials, refreshes the token and grants the correct permissions.",
        ],
    },
    "notifications": {
        "items": [
            "the email digest",
            "the push notification",
            "the alert webhook",
            "the reminder template",
            "the unsubscribe link",
        ],
        "issues": [
            "is sent twice for one event",
            "never arrives in the inbox",
            "contains the previous subscriber's message",
            "bounces with a delivery error",
            "fires duplicate alerts after midnight",
            "ignores the notification channel preference",
        ],
        "descriptors": ["delayed", "duplicated", "misleading", "missing", "unreliable"],
        "sentences": [
            "The notification service fails because {item} {issue}.",
            "Subscribers report that {item} {issue} after they update their alert settings.",
            "Our webhook retries trigger duplicate alerts, and the push notification arrives late.",
            "The email template renders the wrong reminder text and the unsubscribe link is missing.",
            "SMS delivery is delayed while {item} {issue}.",
            "Expected behavior: {item} sends one alert per event and respects the subscriber's channel preference.",
        ],
    },
    "reporting": {
        "items": [
            "the analytics dashboard",
            "the CSV export",
            "the scheduled report",
            "the revenue chart",
            "the summary table",
        ],
        "issues": [
            "shows numbers from the previous month",
            "exports empty rows",
            "times out on large date ranges",
            "mixes date ranges across widgets",
            "ignores the selected date range",
            "fails to paginate beyond page one",
        ],
        "descriptors": ["stale", "empty", "slow", "inaccurate", "truncated"],
        "sentences": [
            "The reporting page is broken: {item} {issue}.",
            "An analyst opened {item}, but {item} {issue} when the export runs.",
            "The dashboard metrics do not match the summary table, and the chart labels are wrong.",
            "Scheduled reports arrive with missing rows, and the CSV export cannot be downloaded.",
            "Our analytics check reproduces {item} when the date range is aggregated.",
            "Expected behavior: {item} refreshes the dashboard metrics and exports matching CSV rows.",
        ],
    },
}

TAILS = [
    "This is reproducible on staging with the latest build.",
    "Steps to reproduce are attached to the ticket.",
    "Please prioritize this fix for the next release.",
]
NOISE_RATE = 0.03


def _snippet(rng: random.Random, component: str) -> str:
    bank = BANKS[component]
    sentences = rng.sample(bank["sentences"], rng.randint(3, 4))
    values = {
        "item": rng.choice(bank["items"]),
        "issue": rng.choice(bank["issues"]),
        "descriptor": rng.choice(bank["descriptors"]) if "descriptors" in bank else "",
    }
    lines = [sentence.format(**values) for sentence in sentences]
    if rng.random() < 0.3:
        lines.append(rng.choice(TAILS))
    return " ".join(lines)


def _row(rng: random.Random, component: str, index: int) -> dict:
    text = _snippet(rng, component)
    label = component
    if rng.random() < NOISE_RATE:
        label = rng.choice([candidate for candidate in COMPONENTS if candidate != component])
    row = {"report_id": f"B{index:05d}", TEXT_COLUMN: text}
    row.update(compute_report_stats(text))
    row[TARGET] = label
    return row


def build_dataset(
    train_per_component: int = 480,
    test_per_component: int = 120,
    seed: int = 42,
) -> list[dict]:
    rng = random.Random(seed)
    rows: list[dict] = []
    for component in COMPONENTS:
        for _ in range(train_per_component):
            row = _row(rng, component, len(rows))
            row["split"] = "train"
            rows.append(row)
        for _ in range(test_per_component):
            row = _row(rng, component, len(rows))
            row["split"] = "test"
            rows.append(row)
    rng.shuffle(rows)
    for index, row in enumerate(rows):
        row["report_id"] = f"B{index:05d}"
    return rows


def label_counts(rows: list[dict], split: str | None = None) -> dict[str, int]:
    selected = [row for row in rows if split is None or row["split"] == split]
    return {
        COMPONENTS[code]: sum(row[TARGET] == code for row in selected)
        for code in COMPONENTS
    }
