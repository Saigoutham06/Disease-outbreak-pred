"""Aeon-inspired visual design tokens and CSS styles for Streamlit."""

import streamlit as st


# Aeon Design Tokens from Smart_Disease_Outbreak_Design_Doc_Aeon_Inspired.docx
COLOR_INK_BLACK = "#01040F"
COLOR_DEEP_NAVY = "#061955"
COLOR_ANALYTICS_BLUE = "#2C59A3"
COLOR_SOFT_BLUE = "#6392CD"
COLOR_LIME_ACCENT = "#A0E312"
COLOR_OFF_WHITE = "#F1F4F3"
COLOR_TEXT_GRAY = "#5B5F62"
COLOR_WHITE = "#FFFFFF"

# Semantic Status Tokens
STATUS_LOW = "#2E7D5B"       # Green/Teal
STATUS_CAUTION = "#B27A1F"   # Amber/Gold
STATUS_ALERT = "#B34343"     # Crimson
STATUS_NEUTRAL = "#7A848A"   # Slate Gray


def apply_theme():
    """Injects custom CSS to achieve the Aeon-inspired typography, contrast, and cards."""
    custom_css = f"""
    <style>
    /* Global Background and Typography */
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
    
    html, body, [class*="css"] {{
        font-family: 'Plus Jakarta Sans', sans-serif;
    }}
    
    /* Main App Header */
    .stApp {{
        background-color: {COLOR_OFF_WHITE};
    }}
    
    /* Sidebar styling */
    [data-testid="stSidebar"] {{
        background-color: {COLOR_DEEP_NAVY};
        color: {COLOR_OFF_WHITE};
        border-right: 1px solid rgba(255, 255, 255, 0.1);
    }}
    
    [data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3,
    [data-testid="stSidebar"] p, [data-testid="stSidebar"] label {{
        color: {COLOR_OFF_WHITE} !important;
    }}
    
    /* Custom Card */
    .smop-card {{
        background: {COLOR_WHITE};
        border-radius: 12px;
        padding: 20px;
        border: 1px solid #E2E8F0;
        box-shadow: 0 2px 6px rgba(1, 4, 15, 0.04);
        margin-bottom: 16px;
    }}
    
    /* Hero Banner */
    .smop-hero-banner {{
        background: linear-gradient(135deg, {COLOR_INK_BLACK} 0%, {COLOR_DEEP_NAVY} 100%);
        border-radius: 14px;
        padding: 24px 28px;
        color: {COLOR_WHITE};
        border-left: 6px solid {COLOR_LIME_ACCENT};
        margin-bottom: 24px;
        box-shadow: 0 4px 14px rgba(6, 25, 85, 0.12);
    }}
    
    .smop-hero-title {{
        font-size: 24px;
        font-weight: 800;
        letter-spacing: -0.02em;
        margin-bottom: 6px;
    }}
    
    .smop-hero-subtitle {{
        color: {COLOR_SOFT_BLUE};
        font-size: 14px;
        font-weight: 400;
        line-height: 1.5;
    }}
    
    /* KPI Card */
    .smop-kpi-card {{
        background: {COLOR_WHITE};
        border-radius: 12px;
        padding: 18px 20px;
        border: 1px solid #E2E8F0;
        box-shadow: 0 2px 4px rgba(1, 4, 15, 0.03);
    }}
    
    .smop-kpi-label {{
        font-size: 11px;
        font-weight: 700;
        color: {COLOR_TEXT_GRAY};
        text-transform: uppercase;
        letter-spacing: 0.08em;
        margin-bottom: 4px;
    }}
    
    .smop-kpi-value {{
        font-size: 30px;
        font-weight: 800;
        color: {COLOR_INK_BLACK};
        line-height: 1.1;
    }}
    
    .smop-kpi-subtext {{
        font-size: 12px;
        color: {COLOR_ANALYTICS_BLUE};
        margin-top: 4px;
        font-weight: 500;
    }}
    
    /* Source Status Badges */
    .source-badge-dynamic {{
        display: inline-block;
        background-color: #EBF8E1;
        color: #2F6308;
        border: 1px solid {COLOR_LIME_ACCENT};
        padding: 4px 10px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 700;
    }}
    
    .source-badge-mock {{
        display: inline-block;
        background-color: #EFF6FF;
        color: {COLOR_ANALYTICS_BLUE};
        border: 1px solid #BFDBFE;
        padding: 4px 10px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 700;
    }}
    
    .source-badge-fallback {{
        display: inline-block;
        background-color: #FEF3C7;
        color: #92400E;
        border: 1px solid #FCD34D;
        padding: 4px 10px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 700;
    }}
    
    /* Primary Action Buttons */
    div.stButton > button:first-child {{
        background-color: {COLOR_LIME_ACCENT} !important;
        color: {COLOR_INK_BLACK} !important;
        font-weight: 700 !important;
        border-radius: 8px !important;
        border: none !important;
        padding: 10px 24px !important;
        transition: all 0.2s ease-in-out !important;
    }}
    
    div.stButton > button:first-child:hover {{
        background-color: #8FD600 !important;
        box-shadow: 0 4px 12px rgba(160, 227, 18, 0.4) !important;
        transform: translateY(-1px);
    }}
    
    /* Academic Disclaimer Block */
    .smop-disclaimer {{
        background-color: #F8FAFC;
        border-left: 4px solid {COLOR_ANALYTICS_BLUE};
        padding: 14px 18px;
        border-radius: 6px;
        font-size: 12px;
        color: {COLOR_TEXT_GRAY};
        margin-top: 24px;
        line-height: 1.5;
    }}
    </style>
    """
    st.markdown(custom_css, unsafe_allow_html=True)
