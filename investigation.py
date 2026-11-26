"""
investigation.py
----------------
AI Financial Investigation Agent orchestration layer.
Retrieves account transaction history, invokes the transparent rule-based
risk engine, saves structured investigation records, and logs audit events.
"""

from __future__ import annotations

import json
from datetime import datetime
from typing import Any

from audit import log_event
from auth import apply_customer_privacy
from database import (
    get_all_customers,
    get_connection,
    get_customer_by_id,
    get_next_sequence_id,
    get_transactions_for_account,
)
from risk_engine import evaluate_account_risk


def run_account_investigation(
    account_id: str,
    username: str,
    user_role: str,
    save_to_db: bool = True,
) -> dict[str, Any] | None:
    """
    Execute a full rule-based investigation on a synthetic customer account.
    Returns None if the account ID does not exist.
    """
    clean_id = account_id.strip().upper()
    customer = get_customer_by_id(clean_id)
    if not customer:
        return None

    log_event(
        username=username,
        user_role=user_role,
        action="INVESTIGATION_STARTED",
        target_id=clean_id,
        status="In Progress",
        details=f"Started rule-based investigation for account {clean_id}.",
    )

    transactions = get_transactions_for_account(clean_id)
    risk_result = evaluate_account_risk(transactions)
    metrics = risk_result["metrics"]

    # Highlight transactions contributing to risk
    suspicious_txns = [
        t
        for t in transactions
        if int(t.get("is_flagged", 0)) == 1
        or float(t.get("amount", 0.0)) >= 50_000.0
        or "TRANSFER" in str(t.get("transaction_type", "")).upper()
    ]

    summary = (
        f"Analyzed {metrics['total_transactions']} transaction(s) totaling "
        f"₹{metrics['total_volume']:,.2f} across {metrics['distinct_counterparties']} "
        f"counterparty/counterparties. Computed {risk_result['risk_category']} "
        f"({risk_result['risk_score']}/100)."
    )

    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    investigation_id = get_next_sequence_id("investigations", "investigation_id", "INV-2026-", width=4)

    if save_to_db:
        with get_connection() as conn:
            conn.execute(
                """
                INSERT INTO investigations (
                    investigation_id, account_id, investigator_username, investigator_role,
                    created_at, total_transactions, suspicious_count, total_volume, max_amount,
                    risk_score, risk_category, triggered_rules_json, reasons_json,
                    recommended_steps_json, summary, status
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    investigation_id,
                    clean_id,
                    username,
                    user_role,
                    now_str,
                    metrics["total_transactions"],
                    len(suspicious_txns),
                    metrics["total_volume"],
                    metrics["max_amount"],
                    risk_result["risk_score"],
                    risk_result["risk_category"],
                    json.dumps(risk_result["triggered_rules"]),
                    json.dumps(risk_result["reasons"]),
                    json.dumps(risk_result["recommended_steps"]),
                    summary,
                    "Completed",
                ),
            )
            conn.commit()

        log_event(
            username=username,
            user_role=user_role,
            action="RISK_SCORE_GENERATED",
            target_id=clean_id,
            status=f"{risk_result['risk_category']} ({risk_result['risk_score']})",
            details=f"Assigned score {risk_result['risk_score']}/100 in {investigation_id}.",
        )
        log_event(
            username=username,
            user_role=user_role,
            action="INVESTIGATION_COMPLETED",
            target_id=clean_id,
            status="Completed",
            details=f"Completed investigation {investigation_id} for {clean_id}.",
        )

    safe_customer = apply_customer_privacy(customer, user_role)

    return {
        "investigation_id": investigation_id,
        "account_id": clean_id,
        "created_at": now_str,
        "investigator_username": username,
        "investigator_role": user_role,
        "customer": safe_customer,
        "transactions": transactions,
        "suspicious_transactions": suspicious_txns,
        "risk_score": risk_result["risk_score"],
        "risk_category": risk_result["risk_category"],
        "triggered_rules": risk_result["triggered_rules"],
        "reasons": risk_result["reasons"],
        "recommended_steps": risk_result["recommended_steps"],
        "metrics": metrics,
        "summary": summary,
        "disclaimer": risk_result["disclaimer"],
        "status": "Completed",
    }


def _deserialize_investigation(row: dict[str, Any]) -> dict[str, Any]:
    """Parse JSON columns on an investigation row into Python lists."""
    item = dict(row)
    item["triggered_rules"] = json.loads(item.get("triggered_rules_json", "[]"))
    item["reasons"] = json.loads(item.get("reasons_json", "[]"))
    item["recommended_steps"] = json.loads(item.get("recommended_steps_json", "[]"))
    return item


def get_all_investigations() -> list[dict[str, Any]]:
    """Return all saved investigation records ordered newest first."""
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT i.*, c.full_name AS customer_name, c.account_status
            FROM investigations i
            JOIN customers c ON i.account_id = c.account_id
            ORDER BY i.created_at DESC, i.investigation_id DESC;
            """
        ).fetchall()
    return [_deserialize_investigation(dict(r)) for r in rows]


def get_investigation_by_id(investigation_id: str) -> dict[str, Any] | None:
    """Fetch a single saved investigation record by ID."""
    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT i.*, c.full_name AS customer_name, c.account_status
            FROM investigations i
            JOIN customers c ON i.account_id = c.account_id
            WHERE i.investigation_id = ?;
            """,
            (investigation_id,),
        ).fetchone()
    return _deserialize_investigation(dict(row)) if row else None


def preview_all_account_risks() -> list[dict[str, Any]]:
    """
    Evaluate current rule-based risk scores across all synthetic accounts
    for live dashboard analytics without writing new investigation records.
    """
    customers = get_all_customers()
    results = []
    for cust in customers:
        txns = get_transactions_for_account(cust["account_id"])
        risk = evaluate_account_risk(txns)
        results.append(
            {
                "account_id": cust["account_id"],
                "full_name": cust["full_name"],
                "city": cust["city"],
                "account_type": cust["account_type"],
                "account_status": cust["account_status"],
                "balance": cust["balance"],
                "risk_score": risk["risk_score"],
                "risk_category": risk["risk_category"],
                "total_transactions": risk["metrics"]["total_transactions"],
                "suspicious_count": risk["metrics"]["suspicious_count"],
                "total_volume": risk["metrics"]["total_volume"],
            }
        )
    return sorted(results, key=lambda x: x["risk_score"], reverse=True)
