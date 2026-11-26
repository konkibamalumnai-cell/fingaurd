"""
ui_components.py
----------------
Shared futuristic fintech & cybersecurity UI styling, HTML/CSS helpers,
and Plotly dark-theme utilities for FinGuard AI.
"""

from __future__ import annotations

import base64
import os
from functools import lru_cache

import plotly.graph_objects as go
import streamlit as st

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BACKGROUND_PATH = os.path.join(BASE_DIR, "assets", "background.png")
LOGO_PATH = os.path.join(BASE_DIR, "assets", "logo.png")


@lru_cache(maxsize=4)
def get_base64_image(image_path: str) -> str:
    """Load an image file and return its base64-encoded string."""
    if not os.path.exists(image_path):
        return ""
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def inject_global_css(is_landing: bool = False) -> None:
    """Inject FinGuard AI's futuristic dark navy & neon glassmorphism CSS."""
    bg_b64 = get_base64_image(BACKGROUND_PATH)
    overlay_alpha = "0.78" if is_landing else "0.90"
    bg_css = (
        f"""
        background-image:
            linear-gradient(125deg, rgba(5, 13, 28, 0.94) 0%, rgba(5, 13, 28, {overlay_alpha}) 55%, rgba(11, 24, 48, 0.82) 100%),
            url("data:image/png;base64,{bg_b64}");
        background-size: cover;
        background-position: center center;
        background-attachment: fixed;
        """
        if bg_b64
        else "background: radial-gradient(circle at top right, #0B1830 0%, #050D1C 65%);"
    )

    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Space+Grotesk:wght@600;700&display=swap');

        :root {{
            --fg-bg: #050D1C;
            --fg-bg-secondary: #0B1830;
            --fg-blue: #00BFFF;
            --fg-cyan: #00E5FF;
            --fg-red: #FF3155;
            --fg-green: #00D68F;
            --fg-amber: #FFB020;
            --fg-white: #FFFFFF;
            --fg-muted: #A6B8D4;
        }}

        html, body, [class*="css"] {{
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            color: var(--fg-white);
        }}

        .stApp {{
            {bg_css}
            color: #FFFFFF;
        }}

        /* Clean transparent header bar */
        header[data-testid="stHeader"] {{
            background: rgba(5, 13, 28, 0.45);
            backdrop-filter: blur(8px);
        }}

        /* Sidebar styling */
        section[data-testid="stSidebar"] {{
            background: linear-gradient(180deg, rgba(6, 16, 36, 0.96) 0%, rgba(11, 24, 48, 0.96) 100%);
            border-right: 1px solid rgba(0, 191, 255, 0.22);
        }}

        /* Glassmorphism cards */
        .fg-card {{
            background: rgba(11, 24, 48, 0.72);
            backdrop-filter: blur(14px);
            -webkit-backdrop-filter: blur(14px);
            border: 1px solid rgba(0, 191, 255, 0.24);
            border-radius: 16px;
            padding: 1.25rem 1.4rem;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.35), inset 0 0 24px rgba(0, 191, 255, 0.04);
            transition: transform 0.22s ease, border-color 0.22s ease, box-shadow 0.22s ease;
            margin-bottom: 1rem;
        }}
        .fg-card:hover {{
            transform: translateY(-2px);
            border-color: rgba(0, 229, 255, 0.55);
            box-shadow: 0 12px 36px rgba(0, 191, 255, 0.16);
        }}

        .fg-card-danger {{
            background: rgba(24, 12, 26, 0.78);
            border: 1px solid rgba(255, 49, 85, 0.42);
            box-shadow: 0 8px 28px rgba(255, 49, 85, 0.12);
        }}

        /* KPI Cards */
        .fg-kpi {{
            background: rgba(11, 24, 48, 0.76);
            backdrop-filter: blur(12px);
            border: 1px solid rgba(0, 191, 255, 0.28);
            border-radius: 14px;
            padding: 1rem 1.15rem;
            transition: all 0.22s ease;
            min-height: 112px;
        }}
        .fg-kpi:hover {{
            border-color: #00E5FF;
            box-shadow: 0 0 22px rgba(0, 229, 255, 0.22);
            transform: translateY(-2px);
        }}
        .fg-kpi-label {{
            font-size: 0.78rem;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            color: #9FB4D6;
            margin-bottom: 0.35rem;
        }}
        .fg-kpi-value {{
            font-family: 'Space Grotesk', sans-serif;
            font-size: 1.85rem;
            font-weight: 700;
            color: #FFFFFF;
            line-height: 1.15;
        }}
        .fg-kpi-sub {{
            font-size: 0.78rem;
            margin-top: 0.35rem;
        }}

        /* Hero Section */
        .fg-hero {{
            background: linear-gradient(135deg, rgba(8, 19, 40, 0.84) 0%, rgba(11, 24, 48, 0.58) 100%);
            border: 1px solid rgba(0, 229, 255, 0.32);
            border-radius: 22px;
            padding: 2.5rem 2.4rem;
            box-shadow: 0 18px 48px rgba(0, 0, 0, 0.48), 0 0 36px rgba(0, 191, 255, 0.14);
            margin-bottom: 1.5rem;
        }}
        .fg-hero-title {{
            font-family: 'Space Grotesk', sans-serif;
            font-size: clamp(2rem, 4vw, 3.1rem);
            font-weight: 700;
            line-height: 1.12;
            background: linear-gradient(90deg, #FFFFFF 0%, #00E5FF 55%, #00BFFF 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin: 0.5rem 0 0.85rem 0;
        }}
        .fg-pill {{
            display: inline-block;
            padding: 0.28rem 0.78rem;
            border-radius: 999px;
            font-size: 0.76rem;
            font-weight: 600;
            letter-spacing: 0.05em;
            text-transform: uppercase;
            background: rgba(0, 191, 255, 0.14);
            border: 1px solid rgba(0, 229, 255, 0.45);
            color: #00E5FF;
        }}

        /* Badges */
        .fg-badge {{
            display: inline-block;
            padding: 0.22rem 0.65rem;
            border-radius: 999px;
            font-size: 0.75rem;
            font-weight: 600;
            letter-spacing: 0.03em;
        }}
        .fg-badge-low, .fg-badge-approved, .fg-badge-active {{
            background: rgba(0, 214, 143, 0.15);
            border: 1px solid rgba(0, 214, 143, 0.5);
            color: #00D68F;
        }}
        .fg-badge-medium, .fg-badge-pending, .fg-badge-review {{
            background: rgba(255, 176, 32, 0.15);
            border: 1px solid rgba(255, 176, 32, 0.55);
            color: #FFB020;
        }}
        .fg-badge-high, .fg-badge-rejected, .fg-badge-frozen {{
            background: rgba(255, 49, 85, 0.16);
            border: 1px solid rgba(255, 49, 85, 0.55);
            color: #FF3155;
        }}
        .fg-badge-info {{
            background: rgba(0, 191, 255, 0.15);
            border: 1px solid rgba(0, 191, 255, 0.45);
            color: #00E5FF;
        }}

        /* Streamlit button polish */
        .stButton > button {{
            border-radius: 10px;
            font-weight: 600;
            border: 1px solid rgba(0, 191, 255, 0.42);
            transition: all 0.2s ease;
        }}
        .stButton > button:hover {{
            border-color: #00E5FF;
            box-shadow: 0 0 18px rgba(0, 229, 255, 0.32);
            transform: translateY(-1px);
        }}
        .stButton > button[kind="primary"] {{
            background: linear-gradient(90deg, #0088CC 0%, #00BFFF 55%, #00E5FF 100%);
            color: #041022;
            border: none;
        }}
        .stButton > button[kind="primary"]:hover {{
            box-shadow: 0 0 24px rgba(0, 229, 255, 0.5);
            color: #020814;
        }}

        /* Inputs & Dataframes */
        div[data-baseweb="input"] > div,
        div[data-baseweb="select"] > div,
        textarea {{
            background-color: rgba(8, 20, 42, 0.85) !important;
            border-color: rgba(0, 191, 255, 0.28) !important;
            color: #FFFFFF !important;
            border-radius: 10px !important;
        }}
        div[data-testid="stDataFrame"] {{
            background: rgba(11, 24, 48, 0.65);
            border: 1px solid rgba(0, 191, 255, 0.22);
            border-radius: 12px;
            padding: 0.35rem;
        }}

        /* Page header divider */
        .fg-page-header {{
            border-bottom: 1px solid rgba(0, 191, 255, 0.22);
            padding-bottom: 0.85rem;
            margin-bottom: 1.25rem;
        }}
        .fg-page-title {{
            font-family: 'Space Grotesk', sans-serif;
            font-size: 1.75rem;
            font-weight: 700;
            color: #FFFFFF;
            margin: 0;
        }}
        .fg-page-sub {{
            color: #9FB4D6;
            font-size: 0.95rem;
            margin-top: 0.25rem;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_page_header(title: str, subtitle: str, badge_text: str | None = None) -> None:
    """Render a consistent glowing page header."""
    badge_html = f'<span class="fg-pill">{badge_text}</span>' if badge_text else ""
    st.markdown(
        f"""
        <div class="fg-page-header">
            {badge_html}
            <h1 class="fg-page-title" style="margin-top:0.35rem;">{title}</h1>
            <div class="fg-page-sub">{subtitle}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_card(label: str, value: str, subtext: str = "", accent: str = "#00E5FF") -> None:
    """Render a glassmorphism KPI card."""
    st.markdown(
        f"""
        <div class="fg-kpi">
            <div class="fg-kpi-label">{label}</div>
            <div class="fg-kpi-value" style="color:{accent};">{value}</div>
            <div class="fg-kpi-sub" style="color:#A6B8D4;">{subtext}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def badge_html(label: str) -> str:
    """Return a styled HTML status/risk badge."""
    low = label.lower()
    if any(k in low for k in ("low", "approved", "active", "completed", "success")):
        cls = "fg-badge-low"
    elif any(k in low for k in ("medium", "pending", "review", "in progress")):
        cls = "fg-badge-medium"
    elif any(k in low for k in ("high", "rejected", "frozen", "danger", "suspicious")):
        cls = "fg-badge-high"
    else:
        cls = "fg-badge-info"
    return f'<span class="fg-badge {cls}">{label}</span>'


def apply_finguard_plotly_theme(fig: go.Figure, height: int = 340) -> go.Figure:
    """Apply consistent dark navy transparent styling to Plotly figures."""
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(11, 24, 48, 0.55)",
        plot_bgcolor="rgba(5, 13, 28, 0.45)",
        font=dict(color="#E2ECFF", family="Inter, sans-serif", size=12),
        margin=dict(l=24, r=24, t=44, b=28),
        legend=dict(
            bgcolor="rgba(5, 13, 28, 0.5)",
            bordercolor="rgba(0, 191, 255, 0.25)",
            borderwidth=1,
        ),
        xaxis=dict(gridcolor="rgba(0, 191, 255, 0.12)", zerolinecolor="rgba(0, 191, 255, 0.2)"),
        yaxis=dict(gridcolor="rgba(0, 191, 255, 0.12)", zerolinecolor="rgba(0, 191, 255, 0.2)"),
    )
    return fig


def build_risk_gauge(risk_score: int, risk_category: str) -> go.Figure:
    """Create an interactive Plotly radial gauge for the 0-100 risk score."""
    if risk_score <= 30:
        bar_color = "#00D68F"
    elif risk_score <= 60:
        bar_color = "#FFB020"
    else:
        bar_color = "#FF3155"

    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=risk_score,
            number={"suffix": " / 100", "font": {"size": 32, "color": "#FFFFFF"}},
            title={"text": f"<b>{risk_category}</b>", "font": {"size": 18, "color": bar_color}},
            gauge={
                "axis": {"range": [0, 100], "tickcolor": "#9FB4D6"},
                "bar": {"color": bar_color},
                "bgcolor": "rgba(5, 13, 28, 0.75)",
                "borderwidth": 1,
                "bordercolor": "rgba(0, 191, 255, 0.35)",
                "steps": [
                    {"range": [0, 30], "color": "rgba(0, 214, 143, 0.16)"},
                    {"range": [30, 60], "color": "rgba(255, 176, 32, 0.16)"},
                    {"range": [60, 100], "color": "rgba(255, 49, 85, 0.18)"},
                ],
            },
        )
    )
    fig.update_layout(
        height=265,
        paper_bgcolor="rgba(11, 24, 48, 0.55)",
        font=dict(color="#FFFFFF", family="Inter, sans-serif"),
        margin=dict(l=20, r=20, t=42, b=12),
    )
    return fig
