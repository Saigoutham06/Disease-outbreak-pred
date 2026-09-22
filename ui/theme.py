"""Design Doc V2 — Epidemiological Intelligence Console Theme & Visual Tokens."""

import streamlit as st


# Base Color System from Design Doc V2 (Section 5)
COLOR_BG_PRIMARY = "#0A0F14"       # Primary background
COLOR_BG_WORKSPACE = "#0E151D"     # Secondary workspace / sidebar
COLOR_BG_PANEL = "#131C25"         # Surface panel
COLOR_BG_ELEVATED = "#17212B"      # Elevated panel
COLOR_TEXT_PRIMARY = "#F3F7FA"     # Primary text
COLOR_TEXT_SECONDARY = "#98A7B5"   # Secondary text
COLOR_TEXT_MUTED = "#647381"       # Muted text
COLOR_BORDER = "rgba(255, 255, 255, 0.08)"

# Primary Accent (Section 5)
COLOR_ACCENT = "#54E6C1"           # Analytical Mint / Cyan accent
COLOR_ACCENT_HOVER = "#3DD9B2"
COLOR_ACCENT_MUTED = "rgba(84, 230, 193, 0.12)"

# Semantic Status Tokens (Section 5)
STATUS_HEALTHY = "#54E6C1"         # Success / healthy (Mint)
STATUS_WARNING = "#F4B942"         # Warning / Moderate (Amber)
STATUS_ALERT = "#FF5E5B"           # High Risk / Alert (Crimson)
STATUS_INFO = "#70A7FF"            # Information (Blue)
STATUS_MUTED = "#647381"           # Neutral / Slate


def apply_theme():
    """Injects Design Doc V2 CSS: Mission-control dark workspace with Inter typography."""
    custom_css = f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;600&display=swap');
    
    html, body, [class*="css"], [class*="st-"] {{
        font-family: 'Inter', system-ui, -apple-system, sans-serif !important;
        color: {COLOR_TEXT_PRIMARY};
    }}

    /* Global App Canvas */
    .stApp {{
        background-color: {COLOR_BG_PRIMARY};
        color: {COLOR_TEXT_PRIMARY};
    }}

    /* Sidebar - Secondary Workspace */
    [data-testid="stSidebar"] {{
        background-color: {COLOR_BG_WORKSPACE} !important;
        border-right: 1px solid {COLOR_BORDER} !important;
    }}

    [data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3,
    [data-testid="stSidebar"] p, [data-testid="stSidebar"] span, [data-testid="stSidebar"] label {{
        color: {COLOR_TEXT_PRIMARY} !important;
    }}

    /* Top Status Bar Container */
    .smop-status-strip {{
        background: {COLOR_BG_WORKSPACE};
        border-bottom: 1px solid {COLOR_BORDER};
        padding: 10px 20px;
        margin: -4rem -4rem 1.5rem -4rem;
        display: flex;
        align-items: center;
        justify-content: space-between;
        font-size: 12px;
        color: {COLOR_TEXT_SECONDARY};
    }}

    .smop-status-item {{
        display: inline-flex;
        align-items: center;
        gap: 6px;
        padding: 0 12px;
        border-right: 1px solid {COLOR_BORDER};
    }}
    .smop-status-item:last-child {{
        border-right: none;
    }}

    /* Console Panel Canvas */
    .console-panel {{
        background-color: {COLOR_BG_PANEL};
        border: 1px solid {COLOR_BORDER};
        border-radius: 8px;
        padding: 18px 22px;
        margin-bottom: 16px;
    }}

    .console-panel-elevated {{
        background-color: {COLOR_BG_ELEVATED};
        border: 1px solid {COLOR_BORDER};
        border-radius: 8px;
        padding: 20px 24px;
        margin-bottom: 18px;
    }}

    /* Primary Outbreak Signal Anchor */
    .outbreak-signal-anchor {{
        background: linear-gradient(135deg, {COLOR_BG_ELEVATED} 0%, {COLOR_BG_PANEL} 100%);
        border: 1px solid {COLOR_BORDER};
        border-left: 4px solid {COLOR_ACCENT};
        border-radius: 8px;
        padding: 22px 26px;
        margin-bottom: 22px;
    }}

    /* Metric Item */
    .console-metric-cell {{
        background-color: {COLOR_BG_PANEL};
        border: 1px solid {COLOR_BORDER};
        border-radius: 6px;
        padding: 14px 18px;
    }}
    .console-metric-label {{
        font-size: 11px;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        color: {COLOR_TEXT_SECONDARY};
        margin-bottom: 4px;
    }}
    .console-metric-value {{
        font-size: 26px;
        font-weight: 700;
        color: {COLOR_TEXT_PRIMARY};
        line-height: 1.1;
    }}
    .console-metric-subtext {{
        font-size: 11px;
        color: {COLOR_TEXT_MUTED};
        margin-top: 4px;
    }}

    /* Status Badges */
    .badge-dynamic {{
        display: inline-flex;
        align-items: center;
        gap: 6px;
        background: {COLOR_ACCENT_MUTED};
        color: {COLOR_ACCENT};
        border: 1px solid rgba(84, 230, 193, 0.3);
        padding: 3px 10px;
        border-radius: 4px;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 0.04em;
    }}

    .badge-mock {{
        display: inline-flex;
        align-items: center;
        gap: 6px;
        background: rgba(112, 167, 255, 0.12);
        color: {STATUS_INFO};
        border: 1px solid rgba(112, 167, 255, 0.3);
        padding: 3px 10px;
        border-radius: 4px;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 0.04em;
    }}

    .badge-fallback {{
        display: inline-flex;
        align-items: center;
        gap: 6px;
        background: rgba(244, 185, 66, 0.12);
        color: {STATUS_WARNING};
        border: 1px solid rgba(244, 185, 66, 0.3);
        padding: 3px 10px;
        border-radius: 4px;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 0.04em;
    }}

    /* Academic Disclaimer Footer */
    .console-disclaimer {{
        background: {COLOR_BG_WORKSPACE};
        border: 1px solid {COLOR_BORDER};
        border-radius: 6px;
        padding: 14px 18px;
        font-size: 11px;
        color: {COLOR_TEXT_MUTED};
        line-height: 1.6;
        margin-top: 32px;
    }}

    /* Streamlit Widget Overrides */
    div[data-baseweb="select"] > div {{
        background-color: {COLOR_BG_WORKSPACE} !important;
        border: 1px solid {COLOR_BORDER} !important;
        color: {COLOR_TEXT_PRIMARY} !important;
    }}

    .stTextInput input, .stNumberInput input, .stDateInput input {{
        background-color: {COLOR_BG_WORKSPACE} !important;
        border: 1px solid {COLOR_BORDER} !important;
        color: {COLOR_TEXT_PRIMARY} !important;
        border-radius: 4px !important;
    }}

    .stButton button {{
        background-color: {COLOR_BG_ELEVATED} !important;
        color: {COLOR_TEXT_PRIMARY} !important;
        border: 1px solid {COLOR_BORDER} !important;
        border-radius: 4px !important;
        font-weight: 600 !important;
        font-size: 12px !important;
        transition: all 0.15s ease-in-out;
    }}
    .stButton button:hover {{
        border-color: {COLOR_ACCENT} !important;
        color: {COLOR_ACCENT} !important;
    }}

    /* Monospace Code & Diagnostics */
    code, pre {{
        font-family: 'JetBrains Mono', monospace !important;
        background-color: {COLOR_BG_WORKSPACE} !important;
        color: {COLOR_ACCENT} !important;
        border: 1px solid {COLOR_BORDER} !important;
    }}
    </style>
    """
    st.markdown(custom_css, unsafe_allow_html=True)
