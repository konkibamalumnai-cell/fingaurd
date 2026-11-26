"""
risk_engine.py
--------------
Transparent, explainable rule-based risk scoring engine for FinGuard AI.

IMPORTANT DISCLAIMER:
These scoring rules are illustrative demonstration rules designed for a
hackathon prototype. They are NOT a validated production fraud-detection
model or trained machine-learning / LLM classifier.
"""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any

HIGH_VALUE_THRESHOLD = 50_000.0
RECENT_WINDOW_HOURS = 24
MIN_HIGH_FREQUENCY_COUNT = 3
MIN_COUNTERPARTIES_COUNT = 3

RULE_DEFINITIONS = [
    {
        "rule": "HIGH_VALUE_TXN",
        "label": "Single transaction >= ₹50,000",
        "points": 35,
        "description": "Adds 35 points if any transaction is equal to or greater than ₹50,000.",
    },
    {
        "rule": "HIGH_FREQUENCY_24H",
        "label": "3+ transactions within last 24 hours",
        "points": 35,
        "description": "Adds 35 points if 3 or more transactions occurred in the last 24 hours.",
    },
    {
        "rule": "MULTI_COUNTERPARTY",
        "label": "3+ distinct counterparties",
        "points": 20,
        "description": "Adds 20 points if transactions involve 3 or more different counterparties.",
    },
    {
        "rule": "TRANSFER_PRESENT",
        "label": "Transfer transaction present",
        "points": 10,
        "description": "Adds 10 points if any transaction is of type TRANSFER.",
    },
]

DEMO_DISCLAIMER = (
    "Demonstration Notice: Risk scores are generated using transparent, illustrative "
    "rule-based heuristics (max 100 points) for hackathon demonstration and do NOT "
    "represent a validated fraud-detection model."
)


def classify_risk_score(score: int) -> str:
    """Map numeric risk score (0-100) to Low, Medium, or High Risk."""
    if score <= 30:
        return "Low Risk"
    if score <= 60:
        return "Medium Risk"
    return "High Risk"


def _parse_timestamp(ts_str: str) -> datetime | None:
    """Parse ISO-like timestamp string safely."""
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d"):
        try:
            return datetime.strptime(ts_str.strip(), fmt)
        except ValueError:
            continue
    return None


def evaluate_account_risk(
    transactions: list[dict[str, Any]],
    reference_time: datetime | None = None,
) -> dict[str, Any]:
    """
    Evaluate an account's transactions using the four demonstration risk rules.

    Returns score, category, rule breakdown, human-readable explanations,
    summary metrics, and recommended investigation steps.
    """
    now = reference_time or datetime.now()
    cutoff_24h = now - timedelta(hours=RECENT_WINDOW_HOURS)

    total_transactions = len(transactions)
    if total_transactions == 0:
        return {
            "risk_score": 0,
            "risk_category": "Low Risk",
            "triggered_rules": [
                {**rule, "triggered": False, "evidence": "No transactions found."}
                for rule in RULE_DEFINITIONS
            ],
            "reasons": ["No transaction activity recorded for this account."],
            "recommended_steps": [
                "Verify customer onboarding status and confirm account dormancy."
            ],
            "metrics": {
                "total_transactions": 0,
                "suspicious_count": 0,
                "recent_24h_count": 0,
                "distinct_counterparties": 0,
                "counterparties_list": [],
                "transfer_count": 0,
                "max_amount": 0.0,
                "avg_amount": 0.0,
                "total_volume": 0.0,
                "high_value_txns": [],
            },
            "disclaimer": DEMO_DISCLAIMER,
        }

    amounts = [float(t.get("amount", 0.0)) for t in transactions]
    max_amount = max(amounts)
    total_volume = sum(amounts)
    avg_amount = total_volume / total_transactions

    high_value_txns = [t for t in transactions if float(t.get("amount", 0.0)) >= HIGH_VALUE_THRESHOLD]

    recent_24h_txns = []
    for t in transactions:
        dt = _parse_timestamp(str(t.get("timestamp", "")))
        if dt is not None and dt >= cutoff_24h:
            recent_24h_txns.append(t)

    counterparties_list = sorted(
        {str(t.get("counterparty", "")).strip() for t in transactions if str(t.get("counterparty", "")).strip()}
    )
    transfer_txns = [
        t for t in transactions if "TRANSFER" in str(t.get("transaction_type", "")).upper()
    ]

    # Evaluate each illustrative rule
    rule_high_val = len(high_value_txns) > 0
    rule_high_freq = len(recent_24h_txns) >= MIN_HIGH_FREQUENCY_COUNT
    rule_multi_cp = len(counterparties_list) >= MIN_COUNTERPARTIES_COUNT
    rule_transfer = len(transfer_txns) > 0

    triggered_rules = [
        {
            "rule": "HIGH_VALUE_TXN",
            "label": "Single transaction >= ₹50,000",
            "points": 35,
            "triggered": rule_high_val,
            "evidence": (
                f"{len(high_value_txns)} transaction(s) >= ₹50,000 (max ₹{max_amount:,.2f})."
                if rule_high_val
                else f"Max transaction ₹{max_amount:,.2f} is below ₹50,000."
            ),
        },
        {
            "rule": "HIGH_FREQUENCY_24H",
            "label": "3+ transactions within last 24 hours",
            "points": 35,
            "triggered": rule_high_freq,
            "evidence": (
                f"{len(recent_24h_txns)} transaction(s) detected in the last 24 hours."
                if rule_high_freq
                else f"Only {len(recent_24h_txns)} transaction(s) in the last 24 hours (threshold: 3)."
            ),
        },
        {
            "rule": "MULTI_COUNTERPARTY",
            "label": "3+ distinct counterparties",
            "points": 20,
            "triggered": rule_multi_cp,
            "evidence": (
                f"{len(counterparties_list)} distinct counterparties: {', '.join(counterparties_list[:5])}."
                if rule_multi_cp
                else f"{len(counterparties_list)} distinct counterparty/counterparties (threshold: 3)."
            ),
        },
        {
            "rule": "TRANSFER_PRESENT",
            "label": "Transfer transaction present",
            "points": 10,
            "triggered": rule_transfer,
            "evidence": (
                f"{len(transfer_txns)} TRANSFER transaction(s) present."
                if rule_transfer
                else "No TRANSFER transactions detected."
            ),
        },
    ]

    raw_score = sum(r["points"] for r in triggered_rules if r["triggered"])
    risk_score = min(100, raw_score)
    risk_category = classify_risk_score(risk_score)

    reasons: list[str] = []
    if rule_high_val:
        reasons.append(
            f"High-value activity: {len(high_value_txns)} transaction(s) reached or exceeded ₹50,000 "
            f"(highest: ₹{max_amount:,.2f}) [+35 pts]."
        )
    if rule_high_freq:
        reasons.append(
            f"Unusual velocity: {len(recent_24h_txns)} transactions occurred within the last 24 hours [+35 pts]."
        )
    if rule_multi_cp:
        reasons.append(
            f"Counterparty dispersion: funds moved across {len(counterparties_list)} distinct counterparties [+20 pts]."
        )
    if rule_transfer:
        reasons.append(
            f"Transfer activity: {len(transfer_txns)} transfer transaction(s) require beneficiary verification [+10 pts]."
        )
    if not reasons:
        reasons.append(
            "No demonstration risk rules were triggered; transaction amounts, frequency, and counterparties appear routine."
        )

    # Recommended human-supervised next steps
    recommended_steps: list[str] = []
    if risk_category == "High Risk":
        if rule_high_val:
            recommended_steps.append(
                "Verify source-of-funds and supporting invoices for transactions >= ₹50,000."
            )
        if rule_high_freq:
            recommended_steps.append(
                "Review 24-hour burst timestamps and device/location channels for possible account takeover or structuring."
            )
        if rule_multi_cp:
            recommended_steps.append(
                "Screen all counterparties against internal watchlist and shell-entity indicators."
            )
        recommended_steps.append(
            "Submit a FREEZE_ACCOUNT or EXPORT_CASE_DATA request in the Approval Centre for Senior Investigator review."
        )
    elif risk_category == "Medium Risk":
        recommended_steps.append(
            "Conduct enhanced KYC verification and confirm beneficiary relationships for flagged transfers."
        )
        recommended_steps.append(
            "Keep account on 7-day monitoring watch and re-run investigation if velocity increases."
        )
    else:
        recommended_steps.append(
            "No immediate enforcement action required; archive review in routine compliance records."
        )

    suspicious_count = sum(
        1
        for t in transactions
        if int(t.get("is_flagged", 0)) == 1
        or float(t.get("amount", 0.0)) >= HIGH_VALUE_THRESHOLD
    )

    return {
        "risk_score": risk_score,
        "risk_category": risk_category,
        "triggered_rules": triggered_rules,
        "reasons": reasons,
        "recommended_steps": recommended_steps,
        "metrics": {
            "total_transactions": total_transactions,
            "suspicious_count": suspicious_count,
            "recent_24h_count": len(recent_24h_txns),
            "distinct_counterparties": len(counterparties_list),
            "counterparties_list": counterparties_list,
            "transfer_count": len(transfer_txns),
            "max_amount": max_amount,
            "avg_amount": round(avg_amount, 2),
            "total_volume": round(total_volume, 2),
            "high_value_txns": high_value_txns,
        },
        "disclaimer": DEMO_DISCLAIMER,
    }
