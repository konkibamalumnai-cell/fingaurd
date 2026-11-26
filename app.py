"""
app.py
------
Main Streamlit entry point for FinGuard AI:
"Supervised Financial Investigation Agent with Human Approval"

Handles database auto-initialization, futuristic landing homepage,
demonstration-only role-based login, sidebar navigation, and page routing.
"""

from __future__ import annotations

import streamlit as st

from approval import get_approval_requests
from audit import log_event
from auth import DEMO_CREDENTIALS_INFO, authenticate_user
from database import init_database
from pages import (
    approval_centre,
    audit_logs,
    customer_records,
    dashboard,
    investigation_page,
    reports,
    settings_page,
    transaction_monitoring,
)
from ui_components import LOGO_PATH, get_base64_image, inject_global_css

st.set_page_config(
    page_title="FinGuard AI — Supervised Financial Investigation Agent",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)


def _init_session_state() -> None:
    """Initialize Streamlit session state keys safely."""
    defaults = {
        "authenticated": False,
        "user": None,
        "public_view": "home",  # 'home' | 'login'
        "nav_page": "Dashboard",
        "selected_account_id": "ACC1002",
        "demo_fill_user": "",
        "demo_fill_pass": "",
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


def _render_top_navbar() -> None:
    """Render the public homepage top navigation bar."""
    logo_b64 = get_base64_image(LOGO_PATH)
    logo_img = (
        f'<img src="data:image/png;base64,{logo_b64}" '
        f'style="height:40px;width:40px;border-radius:10px;border:1px solid rgba(0,229,255,0.45);vertical-align:middle;margin-right:10px;">'
        if logo_b64
        else "🛡️ "
    )

    col_brand, col_nav1, col_nav2, col_nav3 = st.columns([4.5, 1.3, 1.6, 1.4])
    with col_brand:
        st.markdown(
            f"""
            <div style="display:flex;align-items:center;padding:0.25rem 0;">
                {logo_img}
                <div>
                    <div style="font-family:'Space Grotesk',sans-serif;font-size:1.3rem;font-weight:700;color:#FFFFFF;line-height:1.1;">
                        FinGuard <span style="color:#00E5FF;">AI</span>
                    </div>
                    <div style="font-size:0.72rem;color:#9FB4D6;letter-spacing:0.04em;">
                        Intelligent Financial Investigation. Human-Controlled Decisions.
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col_nav1:
        if st.button("🏠 Home", use_container_width=True):
            st.session_state["public_view"] = "home"
            st.rerun()
    with col_nav2:
        if st.button("⚡ Features", use_container_width=True):
            st.session_state["public_view"] = "home"
            st.session_state["scroll_features"] = True
            st.rerun()
    with col_nav3:
        if st.button("🔐 Sign In", type="primary", use_container_width=True):
            st.session_state["public_view"] = "login"
            st.rerun()


def _render_homepage() -> None:
    """Render the futuristic FinGuard AI landing page."""
    _render_top_navbar()
    st.markdown("<div style='height:0.6rem;'></div>", unsafe_allow_html=True)

    # Hero Showcase with left headline & right visual telemetry panel
    col_hero_left, col_hero_right = st.columns([1.35, 1.0], gap="large")
    with col_hero_left:
        st.markdown(
            """
            <div class="fg-hero">
                <span class="fg-pill">Hackathon Prototype • Supervised AI Security</span>
                <h1 class="fg-hero-title">Secure Finance. Smarter Investigations.</h1>
                <p style="font-size:1.08rem;color:#D6E4FF;line-height:1.65;margin-bottom:1.25rem;">
                    <strong>FinGuard AI</strong> empowers financial compliance teams to rapidly detect
                    suspicious transaction patterns, compute transparent 0–100 risk scores, and generate
                    structured case reports — while keeping customer PII masked and ensuring every
                    high-risk action requires explicit <strong>human approval</strong>.
                </p>
                <div style="display:flex;gap:1.2rem;flex-wrap:wrap;margin-top:0.5rem;font-size:0.9rem;color:#00E5FF;">
                    <span>✔ Explainable Rule Engine</span>
                    <span>✔ Role-Based PII Masking</span>
                    <span>✔ Full Audit Accountability</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        btn_c1, btn_c2, _ = st.columns([1.15, 1.25, 1.0])
        with btn_c1:
            if st.button("🚀 Get Started", type="primary", use_container_width=True):
                st.session_state["public_view"] = "login"
                st.rerun()
        with btn_c2:
            if st.button("🔍 Explore Features", use_container_width=True):
                st.session_state["scroll_features"] = True
                st.info("Explore the core AI Investigation & Human Approval capabilities below.")

    with col_hero_right:
        logo_b64 = get_base64_image(LOGO_PATH)
        logo_preview = (
            f'<img src="data:image/png;base64,{logo_b64}" style="width:76px;height:76px;border-radius:16px;border:1px solid rgba(0,229,255,0.5);box-shadow:0 0 24px rgba(0,191,255,0.35);">'
            if logo_b64
            else "🛡️"
        )
        st.markdown(
            f"""
            <div class="fg-card" style="padding:1.6rem;">
                <div style="display:flex;align-items:center;gap:1rem;margin-bottom:1rem;">
                    {logo_preview}
                    <div>
                        <div style="font-size:0.78rem;text-transform:uppercase;color:#00E5FF;letter-spacing:0.08em;">
                            Live Governance Loop
                        </div>
                        <div style="font-family:'Space Grotesk',sans-serif;font-size:1.25rem;font-weight:700;">
                            Supervised Investigation Engine
                        </div>
                    </div>
                </div>
                <div style="background:rgba(5,13,28,0.72);border:1px solid rgba(0,191,255,0.22);border-radius:12px;padding:0.9rem 1rem;margin-bottom:0.75rem;">
                    <div style="font-size:0.8rem;color:#9FB4D6;">Example Target: <strong style="color:#FFFFFF;">ACC1002</strong></div>
                    <div style="display:flex;justify-content:space-between;align-items:center;margin-top:0.4rem;">
                        <span style="font-size:1.4rem;font-weight:700;color:#FF3155;">Risk Score: 100 / 100</span>
                        <span class="fg-badge fg-badge-high">HIGH RISK</span>
                    </div>
                    <div style="font-size:0.82rem;color:#C9DAFA;margin-top:0.45rem;">
                        • ₹74,000 transfer &ge; ₹50,000 (+35)<br>
                        • 4 transactions in 24 hours (+35)<br>
                        • 4 distinct counterparties (+20) • Transfer (+10)
                    </div>
                </div>
                <div style="background:rgba(0,214,143,0.08);border:1px solid rgba(0,214,143,0.35);border-radius:10px;padding:0.75rem 1rem;font-size:0.86rem;color:#D6FFF0;">
                    🛡️ <strong>Human Gate Active:</strong> Account freeze &amp; case exports remain blocked until approved by a Senior Investigator.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Core Capabilities Feature Grid
    st.markdown(
        """
        <div style="margin-top:1.4rem;margin-bottom:0.8rem;">
            <span class="fg-pill">Platform Capabilities</span>
            <h2 style="font-family:'Space Grotesk',sans-serif;margin-top:0.4rem;">Built for Speed, Transparency &amp; Human Control</h2>
        </div>
        """,
        unsafe_allow_html=True,
    )

    f1, f2, f3 = st.columns(3)
    with f1:
        st.markdown(
            """
            <div class="fg-card">
                <h4 style="color:#00E5FF;margin-top:0;">🕵️ AI Investigation Agent</h4>
                <p style="color:#C6D6F0;font-size:0.92rem;">
                    Instantly scans synthetic account histories, detects rapid 24-hour bursts,
                    unusual counterparties, and high-value transfers with clear reasoning.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with f2:
        st.markdown(
            """
            <div class="fg-card">
                <h4 style="color:#00E5FF;margin-top:0;">📊 Explainable Risk Scoring</h4>
                <p style="color:#C6D6F0;font-size:0.92rem;">
                    Transparent 0–100 point rule engine (+35 High Value, +35 24h Velocity,
                    +20 Counterparties, +10 Transfer) with zero black-box guesswork.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with f3:
        st.markdown(
            """
            <div class="fg-card">
                <h4 style="color:#00E5FF;margin-top:0;">🔒 Customer Data Privacy</h4>
                <p style="color:#C6D6F0;font-size:0.92rem;">
                    Automatic PII masking hides customer phone numbers, emails, and IDs from
                    standard Investigators while authorizing Senior compliance reviewers.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    f4, f5, f6 = st.columns(3)
    with f4:
        st.markdown(
            """
            <div class="fg-card">
                <h4 style="color:#FF3155;margin-top:0;">🛡️ Human Approval Gate</h4>
                <p style="color:#C6D6F0;font-size:0.92rem;">
                    High-risk actions like <code>FREEZE_ACCOUNT</code> and <code>EXPORT_CASE_DATA</code>
                    cannot execute automatically and require Senior Investigator sign-off.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with f5:
        st.markdown(
            """
            <div class="fg-card">
                <h4 style="color:#00D68F;margin-top:0;">📄 Structured Case Reports</h4>
                <p style="color:#C6D6F0;font-size:0.92rem;">
                    Generates audit-ready reports with flagged transactions, risk breakdown,
                    recommended next steps, and role-safe downloadable exports.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with f6:
        st.markdown(
            """
            <div class="fg-card">
                <h4 style="color:#00BFFF;margin-top:0;">📜 Complete Audit Trail</h4>
                <p style="color:#C6D6F0;font-size:0.92rem;">
                    Tracks every login, investigation, risk score, approval request, and
                    freeze decision in SQLite for full regulatory accountability.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Human-in-the-Loop Explainer Section
    st.markdown(
        """
        <div class="fg-card" style="margin-top:0.8rem;border-color:rgba(0,229,255,0.4);">
            <div style="text-align:center;margin-bottom:1rem;">
                <span class="fg-pill">Human-in-the-Loop Governance</span>
                <h2 style="font-family:'Space Grotesk',sans-serif;margin:0.45rem 0 0.25rem 0;">
                    "AI investigates. Humans decide. Every action is accountable."
                </h2>
            </div>
        """,
        unsafe_allow_html=True,
    )
    h1, h2, h3 = st.columns(3)
    with h1:
        st.markdown(
            """
            <div style="padding:0.75rem;border-left:3px solid #00BFFF;background:rgba(5,13,28,0.6);border-radius:8px;">
                <strong style="color:#00E5FF;">Step 1 — AI Triage &amp; Scoring</strong>
                <p style="color:#C6D6F0;font-size:0.88rem;margin:0.35rem 0 0 0;">
                    The rule-based agent analyzes transaction patterns, computes a 0–100 score,
                    and prepares an explainable report.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with h2:
        st.markdown(
            """
            <div style="padding:0.75rem;border-left:3px solid #FFB020;background:rgba(5,13,28,0.6);border-radius:8px;">
                <strong style="color:#FFB020;">Step 2 — Action Request</strong>
                <p style="color:#C6D6F0;font-size:0.88rem;margin:0.35rem 0 0 0;">
                    An Investigator reviews masked customer details and submits a
                    <code>FREEZE_ACCOUNT</code> or <code>EXPORT_CASE_DATA</code> request.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with h3:
        st.markdown(
            """
            <div style="padding:0.75rem;border-left:3px solid #00D68F;background:rgba(5,13,28,0.6);border-radius:8px;">
                <strong style="color:#00D68F;">Step 3 — Senior Human Decision</strong>
                <p style="color:#C6D6F0;font-size:0.88rem;margin:0.35rem 0 0 0;">
                    A Senior Investigator or Administrator verifies the case in the Approval Centre
                    and explicitly approves or rejects the action.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    st.markdown("</div>", unsafe_allow_html=True)

    # Footer
    st.markdown(
        """
        <div style="text-align:center;padding:1.25rem 0 0.5rem 0;color:#8CA3C7;font-size:0.84rem;border-top:1px solid rgba(0,191,255,0.18);margin-top:1.5rem;">
            <strong>FinGuard AI</strong> • Supervised Financial Investigation Agent with Human Approval (Hackathon Prototype)<br>
            All customer accounts, balances, transactions, and account freezes are 100% synthetic local demonstrations.
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_login_page() -> None:
    """Render the demonstration-only role-based login screen."""
    _render_top_navbar()
    st.markdown("<div style='height:0.8rem;'></div>", unsafe_allow_html=True)

    col_form, col_demo = st.columns([1.05, 1.15], gap="large")

    with col_form:
        st.markdown(
            """
            <div class="fg-card">
                <span class="fg-pill">Demonstration Authentication</span>
                <h2 style="font-family:'Space Grotesk',sans-serif;margin:0.5rem 0 0.25rem 0;">
                    Sign In to FinGuard AI
                </h2>
                <p style="color:#A6B8D4;font-size:0.9rem;margin-bottom:0.5rem;">
                    Enter a demo account below or click a role card on the right to auto-fill.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        with st.form("login_form", clear_on_submit=False):
            username = st.text_input(
                "Username",
                value=st.session_state.get("demo_fill_user", ""),
                placeholder="e.g., investigator, senior, or admin",
            )
            password = st.text_input(
                "Password",
                value=st.session_state.get("demo_fill_pass", ""),
                type="password",
                placeholder="Enter demo password",
            )
            submitted = st.form_submit_button("🔐 Sign In", type="primary", use_container_width=True)

        if submitted:
            user = authenticate_user(username, password)
            if user:
                st.session_state["authenticated"] = True
                st.session_state["user"] = user
                st.session_state["nav_page"] = "Dashboard"
                st.session_state["demo_fill_user"] = ""
                st.session_state["demo_fill_pass"] = ""
                log_event(
                    username=user["username"],
                    user_role=user["role"],
                    action="USER_LOGIN",
                    target_id=user["username"],
                    status="Success",
                    details=f"Logged in via demonstration portal as {user['role']}.",
                )
                st.success(f"Welcome back, {user['full_name']} ({user['role']})!")
                st.rerun()
            else:
                st.error("Invalid demo credentials or inactive account. Please check username and password.")

        st.warning(
            "**Prototype Notice:** Authentication uses local synthetic demonstration credentials "
            "stored in SQLite. Do not deploy as production authentication."
        )

    with col_demo:
        st.markdown(
            """
            <div class="fg-card">
                <h3 style="font-family:'Space Grotesk',sans-serif;margin-top:0;color:#00E5FF;">
                    🎭 Hackathon Demo Roles (Quick Access)
                </h3>
                <p style="color:#C6D6F0;font-size:0.9rem;">
                    Test how FinGuard AI enforces data privacy and human-in-the-loop approvals across three roles:
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        for item in DEMO_CREDENTIALS_INFO:
            with st.container():
                st.markdown(
                    f"""
                    <div class="fg-card" style="padding:0.95rem 1.15rem;margin-bottom:0.65rem;">
                        <div style="display:flex;justify-content:space-between;align-items:center;">
                            <strong style="font-size:1.02rem;color:#FFFFFF;">{item['role']}</strong>
                            <span class="fg-badge fg-badge-info"><code>{item['username']}</code> / <code>{item['password']}</code></span>
                        </div>
                        <div style="color:#A6B8D4;font-size:0.85rem;margin-top:0.35rem;">
                            {item['capabilities']}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                if st.button(f"Use {item['role']} Credentials", key=f"fill_{item['username']}", use_container_width=True):
                    st.session_state["demo_fill_user"] = item["username"]
                    st.session_state["demo_fill_pass"] = item["password"]
                    st.rerun()


def _render_sidebar_and_route() -> None:
    """Render authenticated role-aware sidebar navigation and route to selected page."""
    user = st.session_state["user"]
    role = user["role"]
    pending_count = len(get_approval_requests(status_filter="Pending"))

    with st.sidebar:
        logo_b64 = get_base64_image(LOGO_PATH)
        if logo_b64:
            st.markdown(
                f"""
                <div style="display:flex;align-items:center;gap:0.75rem;padding:0.4rem 0 0.85rem 0;border-bottom:1px solid rgba(0,191,255,0.2);">
                    <img src="data:image/png;base64,{logo_b64}" style="width:44px;height:44px;border-radius:10px;border:1px solid rgba(0,229,255,0.45);">
                    <div>
                        <div style="font-family:'Space Grotesk',sans-serif;font-size:1.15rem;font-weight:700;color:#FFFFFF;">
                            FinGuard <span style="color:#00E5FF;">AI</span>
                        </div>
                        <div style="font-size:0.72rem;color:#9FB4D6;">Supervised Investigation</div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.markdown(
            f"""
            <div class="fg-card" style="padding:0.8rem 0.95rem;margin-top:0.85rem;margin-bottom:0.9rem;">
                <div style="font-size:0.72rem;text-transform:uppercase;color:#00E5FF;letter-spacing:0.06em;">Signed In As</div>
                <div style="font-weight:700;font-size:1rem;color:#FFFFFF;">{user['full_name']}</div>
                <div style="margin-top:0.25rem;">
                    <span class="fg-badge fg-badge-info">{role}</span>
                    <span style="font-size:0.78rem;color:#9FB4D6;margin-left:0.35rem;">@{user['username']}</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.caption("NAVIGATION")

        nav_items = [
            ("Dashboard", "📊 Dashboard"),
            ("AI Investigation", "🕵️ AI Investigation"),
            ("Customer Records", "👥 Customer Records"),
            ("Transaction Monitoring", "💳 Transaction Monitoring"),
            ("Investigation Reports", "📄 Investigation Reports"),
            ("Approval Centre", f"🛡️ Approval Centre ({pending_count})" if pending_count else "🛡️ Approval Centre"),
            ("Audit Logs", "📜 Audit Logs" if role != "Investigator" else "📜 Audit Logs 🔒"),
            ("Settings", "⚙️ Settings"),
        ]

        for page_key, label in nav_items:
            is_active = st.session_state.get("nav_page") == page_key
            if st.button(
                label,
                key=f"nav_{page_key}",
                type="primary" if is_active else "secondary",
                use_container_width=True,
            ):
                st.session_state["nav_page"] = page_key
                st.rerun()

        st.markdown("<hr style='border-color:rgba(0,191,255,0.2);margin:0.85rem 0;'>", unsafe_allow_html=True)
        if st.button("🚪 Logout", key="nav_logout", use_container_width=True):
            log_event(
                username=user["username"],
                user_role=user["role"],
                action="USER_LOGOUT",
                target_id=user["username"],
                status="Success",
                details="User logged out of FinGuard AI session.",
            )
            st.session_state["authenticated"] = False
            st.session_state["user"] = None
            st.session_state["public_view"] = "home"
            st.rerun()

    # Route to selected page module
    current_page = st.session_state.get("nav_page", "Dashboard")
    if current_page == "Dashboard":
        dashboard.render(user)
    elif current_page == "AI Investigation":
        investigation_page.render(user)
    elif current_page == "Customer Records":
        customer_records.render(user)
    elif current_page == "Transaction Monitoring":
        transaction_monitoring.render(user)
    elif current_page == "Investigation Reports":
        reports.render(user)
    elif current_page == "Approval Centre":
        approval_centre.render(user)
    elif current_page == "Audit Logs":
        audit_logs.render(user)
    elif current_page == "Settings":
        settings_page.render(user)


def main() -> None:
    """Application bootstrap."""
    init_database()
    _init_session_state()

    is_landing = not st.session_state["authenticated"] and st.session_state["public_view"] == "home"
    inject_global_css(is_landing=is_landing)

    if not st.session_state["authenticated"]:
        if st.session_state["public_view"] == "login":
            _render_login_page()
        else:
            _render_homepage()
    else:
        _render_sidebar_and_route()


if __name__ == "__main__":
    main()
