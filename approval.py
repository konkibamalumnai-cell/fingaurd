"""
approval.py
-----------
Human-in-the-Loop (HITL) approval workflow for sensitive FinGuard AI actions.
The AI agent can NEVER execute high-risk actions independently; investigators
submit requests and Senior Investigators or Administrators approve or reject them.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any

from audit import log_event
from auth import can_approve_actions
from database import get_connection, get_customer_by_id, get_next_sequence_id, update_customer_status

ACTION_FREEZE_ACCOUNT = "FREEZE_ACCOUNT"
ACTION_EXPORT_CASE_DATA = "EXPORT_CASE_DATA"
SUPPORTED_ACTIONS = [ACTION_FREEZE_ACCOUNT, ACTION_EXPORT_CASE_DATA]


def create_approval_request(
    account_id: str,
    action_type: str,
    requested_by: str,
    requester_role: str,
    request_reason: str,
    investigation_id: str | None = None,
) -> tuple[bool, str, str | None]:
    """Submit a new Pending human approval request."""
    clean_id = account_id.strip().upper()
    if action_type not in SUPPORTED_ACTIONS:
        return False, f"Unsupported action type: {action_type}", None

    customer = get_customer_by_id(clean_id)
    if not customer:
        return False, f"Account {clean_id} was not found.", None

    if not request_reason.strip():
        return False, "Please provide a brief justification reason for the reviewer.", None

    with get_connection() as conn:
        existing = conn.execute(
            """
            SELECT request_id FROM approval_requests
            WHERE account_id = ? AND action_type = ? AND status = 'Pending';
            """,
            (clean_id, action_type),
        ).fetchone()
        if existing:
            return (
                False,
                f"A Pending {action_type} request ({existing['request_id']}) already exists for {clean_id}.",
                existing["request_id"],
            )

        request_id = get_next_sequence_id("approval_requests", "request_id", "APR-", width=4)
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        conn.execute(
            """
            INSERT INTO approval_requests (
                request_id, investigation_id, account_id, action_type,
                requested_by, requester_role, request_reason, status, requested_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, 'Pending', ?)
            """,
            (
                request_id,
                investigation_id,
                clean_id,
                action_type,
                requested_by,
                requester_role,
                request_reason.strip(),
                now_str,
            ),
        )
        conn.commit()

    log_event(
        username=requested_by,
        user_role=requester_role,
        action="APPROVAL_REQUESTED",
        target_id=clean_id,
        status="Pending",
        details=f"Submitted {action_type} request {request_id}. Reason: {request_reason.strip()}",
    )
    if action_type == ACTION_EXPORT_CASE_DATA:
        log_event(
            username=requested_by,
            user_role=requester_role,
            action="CASE_DATA_EXPORT_REQUESTED",
            target_id=clean_id,
            status="Pending",
            details=f"Case data export requested under {request_id}.",
        )

    return True, f"Approval request {request_id} ({action_type}) submitted and marked Pending.", request_id


def review_approval_request(
    request_id: str,
    decision: str,
    reviewer_username: str,
    reviewer_role: str,
    reviewer_notes: str = "",
) -> tuple[bool, str]:
    """Approve or Reject a Pending approval request (Senior Investigator or Admin only)."""
    if not can_approve_actions(reviewer_role):
        return False, "Access denied: Only Senior Investigators or Administrators can approve or reject requests."

    if decision not in ("Approved", "Rejected"):
        return False, "Decision must be 'Approved' or 'Rejected'."

    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM approval_requests WHERE request_id = ?;",
            (request_id,),
        ).fetchone()
        if not row:
            return False, f"Approval request {request_id} not found."
        if row["status"] != "Pending":
            return False, f"Request {request_id} has already been {row['status']}."

        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        notes = reviewer_notes.strip() or f"{decision} by {reviewer_username} ({reviewer_role})."

        conn.execute(
            """
            UPDATE approval_requests
            SET status = ?, reviewed_by = ?, reviewer_role = ?, reviewer_notes = ?, reviewed_at = ?
            WHERE request_id = ?;
            """,
            (decision, reviewer_username, reviewer_role, notes, now_str, request_id),
        )
        conn.commit()

    account_id = row["account_id"]
    action_type = row["action_type"]

    if decision == "Approved":
        log_event(
            username=reviewer_username,
            user_role=reviewer_role,
            action="APPROVAL_GRANTED",
            target_id=account_id,
            status="Approved",
            details=f"Approved {action_type} ({request_id}). Notes: {notes}",
        )
        if action_type == ACTION_FREEZE_ACCOUNT:
            update_customer_status(account_id, "Frozen")
            log_event(
                username=reviewer_username,
                user_role=reviewer_role,
                action="ACCOUNT_FROZEN",
                target_id=account_id,
                status="Simulated Freeze Active",
                details=f"Synthetic account {account_id} status updated to Frozen via {request_id}.",
            )
            return True, f"Request {request_id} Approved. Synthetic account {account_id} status is now Frozen."
        if action_type == ACTION_EXPORT_CASE_DATA:
            log_event(
                username=reviewer_username,
                user_role=reviewer_role,
                action="CASE_DATA_EXPORTED",
                target_id=account_id,
                status="Export Authorized",
                details=f"Case data export authorized under {request_id}.",
            )
            return True, f"Request {request_id} Approved. Case data export is now unlocked for {account_id}."

    log_event(
        username=reviewer_username,
        user_role=reviewer_role,
        action="APPROVAL_REJECTED",
        target_id=account_id,
        status="Rejected",
        details=f"Rejected {action_type} ({request_id}). Notes: {notes}",
    )
    return True, f"Request {request_id} Rejected and logged in the audit trail."


def get_approval_requests(
    status_filter: str | None = None,
    account_id: str | None = None,
) -> list[dict[str, Any]]:
    """Retrieve approval requests with customer name and latest linked risk info."""
    query = """
        SELECT ar.*, c.full_name AS customer_name, c.account_status,
               i.risk_score, i.risk_category
        FROM approval_requests ar
        JOIN customers c ON ar.account_id = c.account_id
        LEFT JOIN investigations i ON ar.investigation_id = i.investigation_id
        WHERE 1=1
    """
    params: list[Any] = []

    if status_filter and status_filter != "All":
        query += " AND ar.status = ?"
        params.append(status_filter)

    if account_id:
        query += " AND UPPER(ar.account_id) = UPPER(?)"
        params.append(account_id.strip())

    query += " ORDER BY ar.requested_at DESC, ar.request_id DESC;"
    with get_connection() as conn:
        rows = conn.execute(query, params).fetchall()
    return [dict(r) for r in rows]


def has_approved_export(account_id: str) -> bool:
    """Check whether EXPORT_CASE_DATA has been approved for a given account."""
    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT 1 FROM approval_requests
            WHERE UPPER(account_id) = UPPER(?)
              AND action_type = 'EXPORT_CASE_DATA'
              AND status = 'Approved'
            LIMIT 1;
            """,
            (account_id.strip(),),
        ).fetchone()
    return row is not None
