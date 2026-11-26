"""
audit.py
--------
Centralized audit logging service for FinGuard AI.
Every sensitive read, investigation, approval decision, and simulated
account action is recorded with actor, timestamp, target, and status.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any

from database import get_connection


def log_event(
    username: str,
    user_role: str,
    action: str,
    target_id: str | None = None,
    status: str = "Success",
    details: str = "",
) -> None:
    """Insert an audit trail entry into SQLite."""
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO audit_logs (timestamp, username, user_role, action, target_id, status, details)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (now_str, username, user_role, action, target_id or "-", status, details),
        )
        conn.commit()


def get_audit_logs(
    action_filter: str | None = None,
    role_filter: str | None = None,
    search_query: str | None = None,
    limit: int = 500,
) -> list[dict[str, Any]]:
    """Retrieve audit logs ordered newest first with optional filters."""
    query = "SELECT * FROM audit_logs WHERE 1=1"
    params: list[Any] = []

    if action_filter and action_filter != "All":
        query += " AND action = ?"
        params.append(action_filter)

    if role_filter and role_filter != "All":
        query += " AND user_role = ?"
        params.append(role_filter)

    if search_query and search_query.strip():
        like = f"%{search_query.strip()}%"
        query += " AND (username LIKE ? OR target_id LIKE ? OR details LIKE ? OR action LIKE ?)"
        params.extend([like, like, like, like])

    query += " ORDER BY log_id DESC LIMIT ?"
    params.append(limit)

    with get_connection() as conn:
        rows = conn.execute(query, params).fetchall()
    return [dict(r) for r in rows]


def get_distinct_audit_actions() -> list[str]:
    """Return all distinct action types currently recorded in audit logs."""
    with get_connection() as conn:
        rows = conn.execute("SELECT DISTINCT action FROM audit_logs ORDER BY action ASC;").fetchall()
    return [str(r["action"]) for r in rows]
