"""
auth.py
-------
Demonstration-only authentication, role-based access control (RBAC),
and customer PII data masking utilities for FinGuard AI.

IMPORTANT: This authentication layer uses local synthetic demo credentials
for a hackathon prototype and is NOT intended for production security.
"""

from __future__ import annotations

import hashlib
import hmac
import secrets
from datetime import datetime
from typing import Any

from database import get_connection

ROLE_INVESTIGATOR = "Investigator"
ROLE_SENIOR = "Senior Investigator"
ROLE_ADMIN = "Administrator"

VALID_ROLES = [ROLE_INVESTIGATOR, ROLE_SENIOR, ROLE_ADMIN]

DEMO_CREDENTIALS_INFO = [
    {
        "role": ROLE_INVESTIGATOR,
        "username": "investigator",
        "password": "invest123",
        "capabilities": "Investigate accounts, view masked customer data, generate reports, request approvals.",
    },
    {
        "role": ROLE_SENIOR,
        "username": "senior",
        "password": "senior123",
        "capabilities": "Full investigation access, view authorized PII, approve or reject sensitive actions, view audit logs.",
    },
    {
        "role": ROLE_ADMIN,
        "username": "admin",
        "password": "admin123",
        "capabilities": "System oversight, full audit logs, approval reviews, manage demo users, reset demo data.",
    },
]


def hash_password(password: str) -> str:
    """Generate a salted PBKDF2-HMAC-SHA256 password hash."""
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt.encode("utf-8"), 100_000
    ).hex()
    return f"{salt}${digest}"


def verify_password(password: str, stored_hash: str) -> bool:
    """Verify a plaintext password against a stored salt$hash value."""
    if "$" not in stored_hash:
        return False
    salt, expected_digest = stored_hash.split("$", 1)
    computed_digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt.encode("utf-8"), 100_000
    ).hex()
    return hmac.compare_digest(computed_digest, expected_digest)


def authenticate_user(username: str, password: str) -> dict[str, Any] | None:
    """Validate demo user credentials against the SQLite users table."""
    clean_username = username.strip()
    if not clean_username or not password:
        return None

    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT user_id, username, full_name, role, password_hash, is_active, created_at
            FROM users
            WHERE LOWER(username) = LOWER(?);
            """,
            (clean_username,),
        ).fetchone()

    if not row or not row["is_active"]:
        return None

    if not verify_password(password, row["password_hash"]):
        return None

    return {
        "user_id": row["user_id"],
        "username": row["username"],
        "full_name": row["full_name"],
        "role": row["role"],
        "created_at": row["created_at"],
    }


def list_demo_users() -> list[dict[str, Any]]:
    """Return all demo user accounts (excluding password hashes)."""
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT user_id, username, full_name, role, is_active, created_at
            FROM users
            ORDER BY user_id ASC;
            """
        ).fetchall()
    return [dict(r) for r in rows]


def create_demo_user(username: str, full_name: str, role: str, password: str) -> tuple[bool, str]:
    """Create a new demo user account (Administrator action)."""
    clean_user = username.strip().lower()
    clean_name = full_name.strip()
    if not clean_user or not clean_name or not password:
        return False, "Username, full name, and password are required."
    if role not in VALID_ROLES:
        return False, f"Invalid role. Must be one of: {', '.join(VALID_ROLES)}."
    if len(password) < 6:
        return False, "Demo password should be at least 6 characters."

    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        with get_connection() as conn:
            conn.execute(
                """
                INSERT INTO users (username, full_name, role, password_hash, is_active, created_at)
                VALUES (?, ?, ?, ?, 1, ?)
                """,
                (clean_user, clean_name, role, hash_password(password), now_str),
            )
            conn.commit()
        return True, f"Demo user '{clean_user}' ({role}) created."
    except Exception as exc:
        return False, f"Could not create user: {exc}"


def toggle_demo_user_status(user_id: int, is_active: bool) -> bool:
    """Enable or disable a demo user account."""
    with get_connection() as conn:
        cursor = conn.execute(
            "UPDATE users SET is_active = ? WHERE user_id = ?;",
            (1 if is_active else 0, user_id),
        )
        conn.commit()
        return cursor.rowcount > 0


# ---------- Role-Based Access Control (RBAC) Helpers ----------

def can_run_investigation(role: str) -> bool:
    return role in (ROLE_INVESTIGATOR, ROLE_SENIOR, ROLE_ADMIN)


def can_view_unmasked_pii(role: str) -> bool:
    return role in (ROLE_SENIOR, ROLE_ADMIN)


def can_approve_actions(role: str) -> bool:
    return role in (ROLE_SENIOR, ROLE_ADMIN)


def can_view_audit_logs(role: str) -> bool:
    return role in (ROLE_SENIOR, ROLE_ADMIN)


def can_manage_system(role: str) -> bool:
    return role == ROLE_ADMIN


# ---------- Customer Data Privacy / Masking Utilities ----------

def mask_phone(phone: str) -> str:
    """Mask middle digits of a phone number, preserving country prefix and last 4 digits."""
    if not phone:
        return "****"
    digits_only = [ch for ch in phone if ch.isdigit()]
    if len(digits_only) <= 4:
        return "*" * len(phone)
    last_four = "".join(digits_only[-4:])
    if phone.startswith("+") and " " in phone:
        prefix = phone.split(" ", 1)[0]
        return f"{prefix} ******{last_four}"
    return f"******{last_four}"


def mask_email(email: str) -> str:
    """Mask local part of an email address (e.g., k***@demo-mail.org)."""
    if not email or "@" not in email:
        return "***@***"
    local, domain = email.split("@", 1)
    first_char = local[0] if local else "*"
    return f"{first_char}***@{domain}"


def mask_national_id(national_id: str) -> str:
    """Mask middle characters of a synthetic national/tax identifier."""
    if not national_id or len(national_id) < 5:
        return "****"
    return f"{national_id[:4]}***{national_id[-3:]}"


def apply_customer_privacy(customer: dict[str, Any], role: str) -> dict[str, Any]:
    """Return a copy of the customer record with PII masked unless authorized by role."""
    safe_record = dict(customer)
    if can_view_unmasked_pii(role):
        safe_record["pii_access"] = "Authorized (Unmasked)"
        return safe_record

    safe_record["phone"] = mask_phone(str(customer.get("phone", "")))
    safe_record["email"] = mask_email(str(customer.get("email", "")))
    safe_record["national_id"] = mask_national_id(str(customer.get("national_id", "")))
    safe_record["pii_access"] = "Masked (Investigator Privacy Policy)"
    return safe_record
