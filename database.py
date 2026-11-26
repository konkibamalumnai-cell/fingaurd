"""
database.py
-----------
SQLite database setup, synthetic sample data generator, and reusable query helpers
for FinGuard AI (Hackathon Prototype).

All customer records, accounts, and transactions stored here are 100% fictional
and synthetic for demonstration purposes only.
"""

from __future__ import annotations

import hashlib
import json
import os
import secrets
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timedelta
from typing import Any, Iterator

# Store the SQLite database in the project root directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "finguard.db")


@contextmanager
def get_connection() -> Iterator[sqlite3.Connection]:
    """Yield a SQLite connection with row dictionary access and automatic close."""
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    try:
        yield conn
    finally:
        conn.close()


def _hash_demo_password(password: str) -> str:
    """Hash a demo password using PBKDF2-HMAC-SHA256 with a random salt."""
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt.encode("utf-8"), 100_000
    ).hex()
    return f"{salt}${digest}"


def create_tables() -> None:
    """Create all FinGuard AI database tables if they do not already exist."""
    with get_connection() as conn:
        cursor = conn.cursor()

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                full_name TEXT NOT NULL,
                role TEXT NOT NULL CHECK(role IN ('Investigator', 'Senior Investigator', 'Administrator')),
                password_hash TEXT NOT NULL,
                is_active INTEGER NOT NULL DEFAULT 1,
                created_at TEXT NOT NULL
            );
            """
        )

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS customers (
                account_id TEXT PRIMARY KEY,
                full_name TEXT NOT NULL,
                email TEXT NOT NULL,
                phone TEXT NOT NULL,
                national_id TEXT NOT NULL,
                city TEXT NOT NULL,
                account_type TEXT NOT NULL,
                account_status TEXT NOT NULL DEFAULT 'Active',
                balance REAL NOT NULL,
                kyc_tier TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            """
        )

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS transactions (
                transaction_id TEXT PRIMARY KEY,
                account_id TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                amount REAL NOT NULL,
                transaction_type TEXT NOT NULL,
                counterparty TEXT NOT NULL,
                channel TEXT NOT NULL,
                location TEXT NOT NULL,
                notes TEXT,
                is_flagged INTEGER NOT NULL DEFAULT 0,
                FOREIGN KEY (account_id) REFERENCES customers(account_id)
            );
            """
        )

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS investigations (
                investigation_id TEXT PRIMARY KEY,
                account_id TEXT NOT NULL,
                investigator_username TEXT NOT NULL,
                investigator_role TEXT NOT NULL,
                created_at TEXT NOT NULL,
                total_transactions INTEGER NOT NULL,
                suspicious_count INTEGER NOT NULL,
                total_volume REAL NOT NULL,
                max_amount REAL NOT NULL,
                risk_score INTEGER NOT NULL,
                risk_category TEXT NOT NULL,
                triggered_rules_json TEXT NOT NULL,
                reasons_json TEXT NOT NULL,
                recommended_steps_json TEXT NOT NULL,
                summary TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Completed',
                FOREIGN KEY (account_id) REFERENCES customers(account_id)
            );
            """
        )

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS approval_requests (
                request_id TEXT PRIMARY KEY,
                investigation_id TEXT,
                account_id TEXT NOT NULL,
                action_type TEXT NOT NULL CHECK(action_type IN ('FREEZE_ACCOUNT', 'EXPORT_CASE_DATA')),
                requested_by TEXT NOT NULL,
                requester_role TEXT NOT NULL,
                request_reason TEXT NOT NULL,
                status TEXT NOT NULL CHECK(status IN ('Pending', 'Approved', 'Rejected')) DEFAULT 'Pending',
                requested_at TEXT NOT NULL,
                reviewed_by TEXT,
                reviewer_role TEXT,
                reviewer_notes TEXT,
                reviewed_at TEXT,
                FOREIGN KEY (investigation_id) REFERENCES investigations(investigation_id),
                FOREIGN KEY (account_id) REFERENCES customers(account_id)
            );
            """
        )

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS audit_logs (
                log_id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                username TEXT NOT NULL,
                user_role TEXT NOT NULL,
                action TEXT NOT NULL,
                target_id TEXT,
                status TEXT NOT NULL,
                details TEXT
            );
            """
        )

        conn.commit()


def _seed_demo_users(conn: sqlite3.Connection, now_str: str) -> None:
    """Seed the three demonstration user accounts if the users table is empty."""
    existing = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    if existing > 0:
        return

    demo_users = [
        ("investigator", "Riya Kapoor", "Investigator", _hash_demo_password("invest123"), 1, now_str),
        ("senior", "Arjun Mehta", "Senior Investigator", _hash_demo_password("senior123"), 1, now_str),
        ("admin", "Vikram Nair", "Administrator", _hash_demo_password("admin123"), 1, now_str),
    ]
    conn.executemany(
        """
        INSERT INTO users (username, full_name, role, password_hash, is_active, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        demo_users,
    )


def _seed_synthetic_customers_and_transactions(conn: sqlite3.Connection, now: datetime) -> None:
    """Seed 12 synthetic customers and realistic normal + suspicious transaction patterns."""
    existing = conn.execute("SELECT COUNT(*) FROM customers").fetchone()[0]
    if existing > 0:
        return

    customers = [
        ("ACC1001", "Aarav Deshmukh", "aarav.deshmukh@demo-mail.org", "+91 9820112233", "SYN-ID-1042A", "Mumbai", "Savings", "Active", 142500.00, "Tier 2", (now - timedelta(days=340)).strftime("%Y-%m-%d %H:%M:%S")),
        ("ACC1002", "Karan Malhotra", "karan.malhotra@demo-mail.org", "+91 9811445566", "SYN-ID-2091K", "Delhi", "Current", "Under Review", 489200.00, "Tier 3", (now - timedelta(days=120)).strftime("%Y-%m-%d %H:%M:%S")),
        ("ACC1003", "Neha Kulkarni", "neha.kulkarni@demo-mail.org", "+91 9765432109", "SYN-ID-3318M", "Pune", "Savings", "Active", 93400.00, "Tier 2", (now - timedelta(days=280)).strftime("%Y-%m-%d %H:%M:%S")),
        ("ACC1004", "Siddharth Iyer", "siddharth.iyer@demo-mail.org", "+91 9845098765", "SYN-ID-4470P", "Bengaluru", "Savings", "Active", 215000.00, "Tier 3", (now - timedelta(days=410)).strftime("%Y-%m-%d %H:%M:%S")),
        ("ACC1005", "Zoya Merchant", "zoya.merchant@demo-mail.org", "+91 9930118899", "SYN-ID-5582Z", "Hyderabad", "Business", "Under Review", 612000.00, "Tier 2", (now - timedelta(days=95)).strftime("%Y-%m-%d %H:%M:%S")),
        ("ACC1006", "Rohan Chatterjee", "rohan.chatterjee@demo-mail.org", "+91 9830077123", "SYN-ID-6619R", "Kolkata", "Savings", "Active", 68900.00, "Tier 1", (now - timedelta(days=210)).strftime("%Y-%m-%d %H:%M:%S")),
        ("ACC1007", "Meera Krishnan", "meera.krishnan@demo-mail.org", "+91 9444123456", "SYN-ID-7724N", "Chennai", "Current", "Active", 174800.00, "Tier 2", (now - timedelta(days=190)).strftime("%Y-%m-%d %H:%M:%S")),
        ("ACC1008", "Devansh Joshi", "devansh.joshi@demo-mail.org", "+91 9898114422", "SYN-ID-8835D", "Ahmedabad", "Savings", "Active", 54200.00, "Tier 1", (now - timedelta(days=300)).strftime("%Y-%m-%d %H:%M:%S")),
        ("ACC1009", "Tanvi Bansal", "tanvi.bansal@demo-mail.org", "+91 9810998877", "SYN-ID-9946T", "Gurugram", "Business", "Under Review", 785000.00, "Tier 3", (now - timedelta(days=60)).strftime("%Y-%m-%d %H:%M:%S")),
        ("ACC1010", "Kabir Verma", "kabir.verma@demo-mail.org", "+91 9711223344", "SYN-ID-1157V", "Jaipur", "Savings", "Active", 118300.00, "Tier 2", (now - timedelta(days=260)).strftime("%Y-%m-%d %H:%M:%S")),
        ("ACC1011", "Ananya Rao", "ananya.rao@demo-mail.org", "+91 9900554433", "SYN-ID-2268B", "Bengaluru", "Current", "Active", 243600.00, "Tier 2", (now - timedelta(days=150)).strftime("%Y-%m-%d %H:%M:%S")),
        ("ACC1012", "Pranav Nambiar", "pranav.nambiar@demo-mail.org", "+91 9447112299", "SYN-ID-3379L", "Kochi", "Savings", "Frozen", 19500.00, "Tier 1", (now - timedelta(days=500)).strftime("%Y-%m-%d %H:%M:%S")),
    ]

    conn.executemany(
        """
        INSERT INTO customers (
            account_id, full_name, email, phone, national_id, city,
            account_type, account_status, balance, kyc_tier, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        customers,
    )

    def ts(days_ago: int = 0, hours_ago: int = 0) -> str:
        return (now - timedelta(days=days_ago, hours=hours_ago)).strftime("%Y-%m-%d %H:%M:%S")

    # Synthetic transactions crafted so risk rules produce Low, Medium, and High Risk accounts
    transactions = [
        # ACC1001 - Low Risk (normal routine payments, 2 counterparties, < 50k, spread out)
        ("TXN20001", "ACC1001", ts(days_ago=6), 4200.00, "PAYMENT", "FreshMart Superstore", "UPI", "Mumbai", "Weekly groceries", 0),
        ("TXN20002", "ACC1001", ts(days_ago=4), 12500.00, "PAYMENT", "Metro Power Utility", "Card", "Mumbai", "Monthly electricity bill", 0),
        ("TXN20003", "ACC1001", ts(days_ago=2), 18500.00, "DEPOSIT", "TechNova Payroll", "NEFT", "Mumbai", "Salary credit", 0),

        # ACC1002 - High Risk (Score 100): >=50k (+35), >=3 txns in last 24h (+35), >=3 counterparties (+20), TRANSFER present (+10)
        ("TXN20004", "ACC1002", ts(days_ago=5), 14000.00, "PAYMENT", "Apex Cloud Services", "Card", "Delhi", "Hosting invoice", 0),
        ("TXN20005", "ACC1002", ts(hours_ago=18), 58500.00, "TRANSFER", "ShellVentures LLP", "RTGS", "Delhi", "Urgent vendor settlement", 1),
        ("TXN20006", "ACC1002", ts(hours_ago=11), 74000.00, "TRANSFER", "Offshore Holdings X9", "NEFT", "Mumbai", "Cross-region wire transfer", 1),
        ("TXN20007", "ACC1002", ts(hours_ago=6), 52000.00, "TRANSFER", "CryptoBridge India", "IMPS", "Unknown VPN", "Rapid split transfer", 1),
        ("TXN20008", "ACC1002", ts(hours_ago=2), 31500.00, "WITHDRAWAL", "ATM Terminal 884", "Card", "Noida", "Late-night cash withdrawal", 1),

        # ACC1003 - Medium Risk (Score 30->45 if transfer + >=3 counterparties + >=50k? Let's make it Score 30 or 45: >=3 counterparties +20, TRANSFER +10 = 30, plus let's add 1 >=50k for 65? No, keep Medium: 3 counterparties (+20) + TRANSFER (+10) + >=3 in 24h? Wait 35+10=45!)
        ("TXN20009", "ACC1003", ts(hours_ago=20), 12000.00, "TRANSFER", "Asha Enterprises", "IMPS", "Pune", "Vendor advance", 0),
        ("TXN20010", "ACC1003", ts(hours_ago=14), 8500.00, "PAYMENT", "BlueSky Travels", "UPI", "Pune", "Flight booking", 0),
        ("TXN20011", "ACC1003", ts(hours_ago=5), 9200.00, "PAYMENT", "Asha Enterprises", "UPI", "Pune", "Balance payment", 0),

        # ACC1004 - Low Risk (Score 10: 1 transfer, 2 counterparties, < 50k, spread days)
        ("TXN20012", "ACC1004", ts(days_ago=7), 35000.00, "DEPOSIT", "CloudPeak Systems", "NEFT", "Bengaluru", "Consulting payout", 0),
        ("TXN20013", "ACC1004", ts(days_ago=3), 15000.00, "TRANSFER", "Nandini Iyer", "UPI", "Bengaluru", "Family transfer", 0),

        # ACC1005 - High Risk (Score 100): >=50k, >=3 txns in 24h, >=3 counterparties, TRANSFER present
        ("TXN20014", "ACC1005", ts(days_ago=4), 22000.00, "PAYMENT", "Deccan Logistics", "NEFT", "Hyderabad", "Freight payment", 0),
        ("TXN20015", "ACC1005", ts(hours_ago=19), 96000.00, "TRANSFER", "Vertex Bullion Trade", "RTGS", "Hyderabad", "High-value bullion order", 1),
        ("TXN20016", "ACC1005", ts(hours_ago=10), 64000.00, "TRANSFER", "Horizon Exports FZ", "NEFT", "Mumbai", "Unverified export invoice", 1),
        ("TXN20017", "ACC1005", ts(hours_ago=3), 51500.00, "TRANSFER", "Prime FX Brokers", "IMPS", "Hyderabad", "Rapid liquidity transfer", 1),

        # ACC1006 - Low Risk (Score 0)
        ("TXN20018", "ACC1006", ts(days_ago=5), 2400.00, "PAYMENT", "City Metro Rail", "UPI", "Kolkata", "Commute card top-up", 0),
        ("TXN20019", "ACC1006", ts(days_ago=2), 6800.00, "PAYMENT", "BookHaven Retail", "Card", "Kolkata", "Books & supplies", 0),

        # ACC1007 - Medium Risk (Score 55: >=50k (+35) + >=3 counterparties (+20) = 55)
        ("TXN20020", "ACC1007", ts(days_ago=6), 54000.00, "PAYMENT", "Southern Motors", "NEFT", "Chennai", "Vehicle service & parts", 1),
        ("TXN20021", "ACC1007", ts(days_ago=4), 11200.00, "PAYMENT", "GreenLeaf Organics", "UPI", "Chennai", "Monthly supplies", 0),
        ("TXN20022", "ACC1007", ts(days_ago=2), 7500.00, "WITHDRAWAL", "Chennai Branch ATM", "Card", "Chennai", "Cash withdrawal", 0),

        # ACC1008 - Low Risk (Score 10)
        ("TXN20023", "ACC1008", ts(days_ago=8), 19000.00, "DEPOSIT", "Western Textiles", "NEFT", "Ahmedabad", "Salary deposit", 0),
        ("TXN20024", "ACC1008", ts(days_ago=3), 4500.00, "TRANSFER", "Riya Joshi", "UPI", "Ahmedabad", "Rent split", 0),

        # ACC1009 - High Risk (Score 100): high-value rapid transfers across 4 counterparties
        ("TXN20025", "ACC1009", ts(hours_ago=22), 115000.00, "TRANSFER", "GlobalLink Holdings", "RTGS", "Gurugram", "Unusual late transfer", 1),
        ("TXN20026", "ACC1009", ts(hours_ago=15), 88000.00, "TRANSFER", "Delta Shell Corp", "NEFT", "Delhi", "Structured payout 1", 1),
        ("TXN20027", "ACC1009", ts(hours_ago=8), 79500.00, "TRANSFER", "OmniPay Escrow", "IMPS", "Gurugram", "Structured payout 2", 1),
        ("TXN20028", "ACC1009", ts(hours_ago=1), 49500.00, "WITHDRAWAL", "CyberHub ATM 04", "Card", "Gurugram", "Just below 50k cashout", 1),

        # ACC1010 - Low Risk (Score 20: 3 counterparties, no transfer, <50k, >24h)
        ("TXN20029", "ACC1010", ts(days_ago=7), 3200.00, "PAYMENT", "PinkCity Cafe", "UPI", "Jaipur", "Dining", 0),
        ("TXN20030", "ACC1010", ts(days_ago=4), 9800.00, "PAYMENT", "Jaipur Telecom", "UPI", "Jaipur", "Broadband annual plan", 0),
        ("TXN20031", "ACC1010", ts(days_ago=2), 15000.00, "DEPOSIT", "Artisan Guild", "NEFT", "Jaipur", "Design freelance payment", 0),

        # ACC1011 - Medium Risk (Score 45: >=50k (+35) + TRANSFER (+10) = 45)
        ("TXN20032", "ACC1011", ts(days_ago=5), 67000.00, "TRANSFER", "Vertex Design Studio", "NEFT", "Bengaluru", "Quarterly contractor fee", 1),
        ("TXN20033", "ACC1011", ts(days_ago=2), 14500.00, "PAYMENT", "Vertex Design Studio", "UPI", "Bengaluru", "Software reimbursement", 0),

        # ACC1012 - Low/Frozen historical demo account (Score 30: >=3 counterparties +20, TRANSFER +10)
        ("TXN20034", "ACC1012", ts(days_ago=9), 28000.00, "TRANSFER", "Kochi Marine Traders", "IMPS", "Kochi", "Prior disputed transfer", 1),
        ("TXN20035", "ACC1012", ts(days_ago=7), 11000.00, "PAYMENT", "Harbor Supplies", "Card", "Kochi", "Equipment order", 0),
        ("TXN20036", "ACC1012", ts(days_ago=6), 6000.00, "WITHDRAWAL", "MG Road ATM", "Card", "Kochi", "Cash withdrawal", 0),
    ]

    conn.executemany(
        """
        INSERT INTO transactions (
            transaction_id, account_id, timestamp, amount, transaction_type,
            counterparty, channel, location, notes, is_flagged
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        transactions,
    )


def _seed_initial_investigations_approvals_audits(conn: sqlite3.Connection, now: datetime) -> None:
    """Seed initial investigations, approval requests, and audit log entries."""
    inv_count = conn.execute("SELECT COUNT(*) FROM investigations").fetchone()[0]
    if inv_count > 0:
        return

    t1 = (now - timedelta(hours=5)).strftime("%Y-%m-%d %H:%M:%S")
    t2 = (now - timedelta(hours=2)).strftime("%Y-%m-%d %H:%M:%S")
    t3 = (now - timedelta(hours=1)).strftime("%Y-%m-%d %H:%M:%S")

    inv1_rules = [
        {"rule": "HIGH_VALUE_TXN", "label": "Single transaction >= ₹50,000", "points": 35, "triggered": True},
        {"rule": "HIGH_FREQUENCY_24H", "label": "3 or more transactions in last 24h", "points": 35, "triggered": True},
        {"rule": "MULTI_COUNTERPARTY", "label": "3 or more distinct counterparties", "points": 20, "triggered": True},
        {"rule": "TRANSFER_PRESENT", "label": "Transfer transaction detected", "points": 10, "triggered": True},
    ]
    inv1_reasons = [
        "High-value activity detected: maximum transaction of ₹115,000.00 exceeds the ₹50,000 demonstration threshold (+35 pts).",
        "Velocity spike detected: 4 transactions occurred within the last 24 hours (+35 pts).",
        "Network dispersion: funds interacted with 4 distinct counterparties (+20 pts).",
        "Transfer activity: 3 outgoing transfer transactions identified (+10 pts).",
    ]
    inv1_steps = [
        "Verify source-of-funds documentation for GlobalLink Holdings and Delta Shell Corp.",
        "Contact business account holder through verified KYC channel to confirm rapid transfers.",
        "Submit a FREEZE_ACCOUNT approval request to a Senior Investigator if transfers remain unexplained.",
    ]

    inv2_rules = [
        {"rule": "HIGH_VALUE_TXN", "label": "Single transaction >= ₹50,000", "points": 35, "triggered": True},
        {"rule": "HIGH_FREQUENCY_24H", "label": "3 or more transactions in last 24h", "points": 35, "triggered": True},
        {"rule": "MULTI_COUNTERPARTY", "label": "3 or more distinct counterparties", "points": 20, "triggered": True},
        {"rule": "TRANSFER_PRESENT", "label": "Transfer transaction detected", "points": 10, "triggered": True},
    ]
    inv2_reasons = [
        "High-value activity detected: maximum transaction of ₹96,000.00 exceeds the ₹50,000 demonstration threshold (+35 pts).",
        "Velocity spike detected: 3 transactions occurred within the last 24 hours (+35 pts).",
        "Network dispersion: funds interacted with 4 distinct counterparties (+20 pts).",
        "Transfer activity: 3 transfer transactions identified (+10 pts).",
    ]
    inv2_steps = [
        "Cross-check export invoice references against Horizon Exports FZ trade records.",
        "Request Senior Investigator review for EXPORT_CASE_DATA before external escalation.",
    ]

    investigations = [
        (
            "INV-2026-0001", "ACC1009", "investigator", "Investigator", t1,
            4, 4, 332000.00, 115000.00, 100, "High Risk",
            json.dumps(inv1_rules), json.dumps(inv1_reasons), json.dumps(inv1_steps),
            "High-velocity structured transfers totaling ₹332,000.00 across 4 counterparties within 24 hours.",
            "Completed",
        ),
        (
            "INV-2026-0002", "ACC1005", "senior", "Senior Investigator", t2,
            4, 3, 233500.00, 96000.00, 100, "High Risk",
            json.dumps(inv2_rules), json.dumps(inv2_reasons), json.dumps(inv2_steps),
            "Repeated high-value bullion and export transfers within a 19-hour window.",
            "Completed",
        ),
    ]

    conn.executemany(
        """
        INSERT INTO investigations (
            investigation_id, account_id, investigator_username, investigator_role,
            created_at, total_transactions, suspicious_count, total_volume, max_amount,
            risk_score, risk_category, triggered_rules_json, reasons_json,
            recommended_steps_json, summary, status
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        investigations,
    )

    approvals = [
        (
            "APR-0001", "INV-2026-0001", "ACC1009", "FREEZE_ACCOUNT",
            "investigator", "Investigator",
            "Rapid structured transfers totaling ₹282,500 across shell counterparties within 24 hours; awaiting Senior decision.",
            "Pending", t1, None, None, None, None,
        ),
        (
            "APR-0002", "INV-2026-0002", "ACC1005", "EXPORT_CASE_DATA",
            "investigator", "Investigator",
            "Compliance archival export requested for Horizon Exports FZ invoice review.",
            "Approved", t2, "senior", "Senior Investigator",
            "Approved for internal compliance dossier review.", t3,
        ),
    ]

    conn.executemany(
        """
        INSERT INTO approval_requests (
            request_id, investigation_id, account_id, action_type, requested_by,
            requester_role, request_reason, status, requested_at,
            reviewed_by, reviewer_role, reviewer_notes, reviewed_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        approvals,
    )

    audits = [
        (t1, "investigator", "Investigator", "INVESTIGATION_STARTED", "ACC1009", "Completed", "Initiated rule-based scan on ACC1009."),
        (t1, "investigator", "Investigator", "RISK_SCORE_GENERATED", "ACC1009", "High Risk (100)", "Generated demonstration risk score 100/100."),
        (t1, "investigator", "Investigator", "APPROVAL_REQUESTED", "ACC1009", "Pending", "Requested FREEZE_ACCOUNT (APR-0001)."),
        (t2, "senior", "Senior Investigator", "INVESTIGATION_COMPLETED", "ACC1005", "Completed", "Completed investigation INV-2026-0002."),
        (t3, "senior", "Senior Investigator", "APPROVAL_GRANTED", "ACC1005", "Approved", "Approved EXPORT_CASE_DATA (APR-0002)."),
    ]

    conn.executemany(
        """
        INSERT INTO audit_logs (timestamp, username, user_role, action, target_id, status, details)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        audits,
    )


def init_database() -> None:
    """Initialize SQLite tables and seed synthetic demo data on first startup."""
    create_tables()
    now = datetime.now()
    now_str = now.strftime("%Y-%m-%d %H:%M:%S")
    with get_connection() as conn:
        _seed_demo_users(conn, now_str)
        _seed_synthetic_customers_and_transactions(conn, now)
        _seed_initial_investigations_approvals_audits(conn, now)
        conn.commit()


def reset_demo_database() -> None:
    """Reset synthetic demo tables back to clean initial state (Admin demo utility)."""
    create_tables()
    with get_connection() as conn:
        conn.execute("DELETE FROM approval_requests;")
        conn.execute("DELETE FROM investigations;")
        conn.execute("DELETE FROM transactions;")
        conn.execute("DELETE FROM customers;")
        conn.execute("DELETE FROM audit_logs;")
        conn.execute("DELETE FROM users;")
        conn.commit()
    init_database()


# ---------- Reusable Query Helpers ----------

def get_all_customers() -> list[dict[str, Any]]:
    """Return all synthetic customer records sorted by account_id."""
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM customers ORDER BY account_id ASC;").fetchall()
    return [dict(r) for r in rows]


def get_customer_by_id(account_id: str) -> dict[str, Any] | None:
    """Fetch a single synthetic customer account by account_id."""
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM customers WHERE UPPER(account_id) = UPPER(?);",
            (account_id.strip(),),
        ).fetchone()
    return dict(row) if row else None


def get_transactions_for_account(account_id: str) -> list[dict[str, Any]]:
    """Fetch all transactions for a given account_id ordered newest first."""
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT * FROM transactions
            WHERE UPPER(account_id) = UPPER(?)
            ORDER BY timestamp DESC;
            """,
            (account_id.strip(),),
        ).fetchall()
    return [dict(r) for r in rows]


def get_all_transactions() -> list[dict[str, Any]]:
    """Fetch all synthetic transactions across accounts ordered newest first."""
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT t.*, c.full_name AS customer_name, c.account_status
            FROM transactions t
            JOIN customers c ON t.account_id = c.account_id
            ORDER BY t.timestamp DESC;
            """
        ).fetchall()
    return [dict(r) for r in rows]


def update_customer_status(account_id: str, new_status: str) -> bool:
    """Update a synthetic customer's account status (e.g., to 'Frozen')."""
    with get_connection() as conn:
        cursor = conn.execute(
            "UPDATE customers SET account_status = ? WHERE UPPER(account_id) = UPPER(?);",
            (new_status, account_id.strip()),
        )
        conn.commit()
        return cursor.rowcount > 0


def get_next_sequence_id(table: str, column: str, prefix: str, width: int = 4) -> str:
    """Generate sequential readable IDs like INV-2026-0003 or APR-0003."""
    with get_connection() as conn:
        rows = conn.execute(f"SELECT {column} FROM {table};").fetchall()
    max_num = 0
    for row in rows:
        val = str(row[0] or "")
        if val.startswith(prefix):
            tail = val[len(prefix):]
            if tail.isdigit():
                max_num = max(max_num, int(tail))
    return f"{prefix}{max_num + 1:0{width}d}"
