"""
report_generator.py
-------------------
Builds structured, privacy-aware investigation reports in Markdown and JSON
formats for download and reviewer inspection.
"""

from __future__ import annotations

import json
from typing import Any

from approval import get_approval_requests, has_approved_export
from auth import apply_customer_privacy, can_view_unmasked_pii
from database import get_customer_by_id, get_transactions_for_account


def build_structured_report(
    investigation: dict[str, Any],
    viewer_role: str,
) -> dict[str, Any]:
    """Assemble a complete structured investigation report respecting role privacy."""
    account_id = investigation["account_id"]
    raw_customer = get_customer_by_id(account_id) or {}
    export_approved = has_approved_export(account_id)

    # Unmask only if viewer role is authorized; otherwise mask PII in reports
    safe_customer = apply_customer_privacy(raw_customer, viewer_role)
    transactions = get_transactions_for_account(account_id)
    suspicious_txns = [
        t
        for t in transactions
        if int(t.get("is_flagged", 0)) == 1
        or float(t.get("amount", 0.0)) >= 50_000.0
        or "TRANSFER" in str(t.get("transaction_type", "")).upper()
    ]

    approvals = get_approval_requests(account_id=account_id)
    latest_approval = approvals[0] if approvals else None
    approval_status = (
        f"{latest_approval['action_type']} ({latest_approval['status']})"
        if latest_approval
        else "No sensitive action requested"
    )

    return {
        "investigation_id": investigation["investigation_id"],
        "account_id": account_id,
        "investigation_datetime": investigation["created_at"],
        "investigator": f"{investigation['investigator_username']} ({investigation['investigator_role']})",
        "customer": safe_customer,
        "total_transactions_analyzed": investigation["total_transactions"],
        "total_volume": investigation["total_volume"],
        "suspicious_transactions": suspicious_txns,
        "risk_score": investigation["risk_score"],
        "risk_category": investigation["risk_category"],
        "triggered_rules": investigation["triggered_rules"],
        "reasons": investigation["reasons"],
        "recommended_steps": investigation["recommended_steps"],
        "approval_status": approval_status,
        "approvals": approvals,
        "export_approved": export_approved or can_view_unmasked_pii(viewer_role),
        "summary": investigation["summary"],
    }


def render_report_markdown(report: dict[str, Any]) -> str:
    """Render a structured investigation report into clean Markdown for download."""
    cust = report["customer"]
    lines = [
        f"# FinGuard AI — Investigation Report ({report['investigation_id']})",
        "",
        "> **Prototype Notice:** Generated using synthetic demonstration data and transparent rule-based heuristics.",
        "",
        "## 1. Case Metadata",
        f"- **Investigation ID:** `{report['investigation_id']}`",
        f"- **Account ID:** `{report['account_id']}`",
        f"- **Investigation Date & Time:** {report['investigation_datetime']}",
        f"- **Investigated By:** {report['investigator']}",
        f"- **Approval Status:** {report['approval_status']}",
        "",
        "## 2. Customer Profile (Privacy-Enforced)",
        f"- **Account Holder:** {cust.get('full_name', 'N/A')}",
        f"- **Account Status:** {cust.get('account_status', 'N/A')}",
        f"- **Account Type / Tier:** {cust.get('account_type', 'N/A')} ({cust.get('kyc_tier', 'N/A')})",
        f"- **City:** {cust.get('city', 'N/A')}",
        f"- **Email:** {cust.get('email', 'N/A')}",
        f"- **Phone:** {cust.get('phone', 'N/A')}",
        f"- **Privacy Policy:** {cust.get('pii_access', 'Masked')}",
        "",
        "## 3. Risk Assessment",
        f"- **Risk Score:** **{report['risk_score']} / 100**",
        f"- **Risk Category:** **{report['risk_category']}**",
        f"- **Total Transactions Analyzed:** {report['total_transactions_analyzed']}",
        f"- **Total Analyzed Volume:** ₹{float(report['total_volume']):,.2f}",
        "",
        "### Reasons for Suspicious Activity",
    ]
    for reason in report["reasons"]:
        lines.append(f"- {reason}")

    lines.extend(["", "## 4. Suspicious / Flagged Transaction Details"])
    if report["suspicious_transactions"]:
        lines.append("| Transaction ID | Timestamp | Type | Amount (₹) | Counterparty | Channel | Location |")
        lines.append("|---|---|---|---|---|---|---|")
        for t in report["suspicious_transactions"]:
            lines.append(
                f"| {t['transaction_id']} | {t['timestamp']} | {t['transaction_type']} | "
                f"₹{float(t['amount']):,.2f} | {t['counterparty']} | {t['channel']} | {t['location']} |"
            )
    else:
        lines.append("- No suspicious transactions flagged for this account.")

    lines.extend(["", "## 5. Recommended Next Investigation Steps"])
    for idx, step in enumerate(report["recommended_steps"], start=1):
        lines.append(f"{idx}. {step}")

    lines.extend([
        "",
        "---",
        "*FinGuard AI — Intelligent Financial Investigation. Human-Controlled Decisions.*",
    ])
    return "\n".join(lines)


def render_report_json(report: dict[str, Any]) -> str:
    """Serialize structured report as pretty JSON for authorized case export."""
    return json.dumps(report, indent=2, default=str)
