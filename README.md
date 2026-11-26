# FinGuard AI — Supervised Financial Investigation Agent with Human Approval

> **Intelligent Financial Investigation. Human-Controlled Decisions.**  
> *"AI investigates. Humans decide. Every action is accountable."*

**FinGuard AI** is a hackathon prototype demonstrating how an explainable AI-assisted financial investigation system can help compliance teams detect suspicious transaction patterns, score risk transparently, protect sensitive customer PII via role-based masking, and enforce **Human-in-the-Loop (HITL)** approval before executing sensitive actions.

> **Prototype Disclaimer:** All customer records, balances, transactions, credentials, and account freezes in this repository are **100% synthetic local demonstration data**. The scoring engine uses transparent illustrative rules—not a validated production fraud-detection model—and the login system is for local demonstration only.

---

## Key Features

- **Futuristic Fintech & Cybersecurity UI:** Dark navy (`#050D1C`) and glassmorphism interface with glowing cyan/blue accents, neon red risk alerts, custom cybersecurity shield artwork, and interactive Plotly charts.
- **Role-Based Demo Authentication:**
  - `investigator` / `invest123` (**Investigator**): Investigate accounts, view masked customer PII, generate reports, and request approvals.
  - `senior` / `senior123` (**Senior Investigator**): Full investigations, view authorized unmasked PII, inspect case reports, approve/reject sensitive actions, and view audit logs.
  - `admin` / `admin123` (**Administrator**): System oversight, full audit trail export, demo user management, and database reset.
- **AI Investigation Agent & Explainable Risk Scoring (0–100):**
  - `+35 pts` if any transaction is `>= ₹50,000`
  - `+35 pts` if `3+` transactions occurred within the last 24 hours
  - `+20 pts` if `3+` distinct counterparties are present
  - `+10 pts` if any `TRANSFER` transaction is present
  - Risk Bands: `0–30` Low Risk | `31–60` Medium Risk | `61–100` High Risk
- **Customer Data Privacy:** Automatic masking of phone numbers, emails, and national IDs for the `Investigator` role.
- **Human-in-the-Loop Approval Centre:** `FREEZE_ACCOUNT` and `EXPORT_CASE_DATA` can only be requested by investigators and must be explicitly approved or rejected by a `Senior Investigator` or `Administrator`.
- **Structured Investigation Reports & Audit Trail:** Downloadable Markdown/JSON dossiers and filterable SQLite audit logs.

---

## Project Structure

```text
FinGaurd/
├── app.py                        # Main Streamlit app, landing page, login & sidebar router
├── database.py                   # SQLite setup, auto-init, and 12 synthetic customer accounts
├── auth.py                       # Demo authentication, RBAC permissions, and PII masking
├── risk_engine.py                # Transparent 0-100 rule-based risk scoring engine
├── investigation.py              # Investigation orchestration & persistence
├── approval.py                   # Human-in-the-Loop approval workflow
├── audit.py                      # Chronological audit logging & filters
├── report_generator.py           # Markdown & JSON case report builder
├── ui_components.py              # Glassmorphism CSS, KPI cards, and Plotly dark theme
├── requirements.txt              # Python dependencies
├── README.md                     # Setup & demo guide
├── .streamlit/
│   └── config.toml               # Dark theme & custom sidebar navigation config
├── assets/
│   ├── background.png            # Futuristic cybersecurity shield hero background
│   └── logo.png                  # FinGuard AI emblem logo
├── pages/
│   ├── dashboard.py              # KPIs & interactive Plotly charts
│   ├── investigation_page.py     # AI Financial Investigation workspace
│   ├── customer_records.py       # Privacy-masked customer directory
│   ├── transaction_monitoring.py # Filterable transaction feed & scatter plot
│   ├── reports.py                # Investigation dossiers & authorized exports
│   ├── approval_centre.py        # Human approval queue & decision history
│   ├── audit_logs.py             # Role-restricted system audit trail
│   └── settings_page.py          # Rules, role matrix, demo users & DB reset
└── tests/
    └── test_core.py              # Automated tests for core workflows
```

---

## Installation & Setup (Windows)

### 1. Open PowerShell in the project folder
```powershell
cd C:\Users\likhi\OneDrive\Desktop\FinGaurd
```

### 2. (Recommended) Create and activate a virtual environment
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```
*(If `python` opens the Microsoft Store alias on your PC, use the full Python path: `C:\Users\likhi\AppData\Local\Python\pythoncore-3.14-64\python.exe`)*

### 3. Install dependencies
```powershell
pip install -r requirements.txt
```

### 4. Run FinGuard AI
```powershell
streamlit run app.py
```
*(Or using the explicit Python path if needed:)*
```powershell
C:\Users\likhi\AppData\Local\Python\pythoncore-3.14-64\python.exe -m streamlit run app.py
```

The SQLite database (`finguard.db`) is automatically created and seeded with 12 synthetic accounts and transactions on first launch.

---

## Running Automated Tests

```powershell
C:\Users\likhi\AppData\Local\Python\pythoncore-3.14-64\python.exe -m unittest tests\test_core.py -v
```

---

## Suggested Hackathon Demo Walkthrough

1. **Homepage:** Showcase `"Secure Finance. Smarter Investigations."` and click **Get Started**.
2. **Sign in as `investigator` (`invest123`):**
   - View **Customer Records** to demonstrate masked phone numbers and emails.
   - Open **AI Investigation** and analyze **`ACC1002`** (scores **100 / 100 High Risk** with all 4 rules clearly explained).
   - Submit a **`FREEZE_ACCOUNT`** approval request for `ACC1002`.
3. **Logout & Sign in as `senior` (`senior123`):**
   - View **Customer Records** to show authorized unmasked details.
   - Open **Approval Centre**, expand the case details, and **Approve** the freeze on `ACC1002` (updating its synthetic status to `Frozen`).
   - Open **Audit Logs** to show the complete, accountable trail from login to investigation to freeze approval.
