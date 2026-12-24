import html
import inspect
import os
import subprocess
import tempfile
import time
import streamlit as st
from engine import run_forensic_analysis

# ─── Page Config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="VocalGuard · Voice Forensics",
    page_icon="🛡️",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ─── App Constants ────────────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SAMPLE_DIR = os.path.join(BASE_DIR, "VOICE TEST FOLDER")
REPO_URL = "https://github.com/satyamkumarmishra2023-coder/Vocal_Guard"
ENGINE_GITHUB_URL = f"{REPO_URL}/blob/main/engine.py"

SAMPLES = {
    "Real Human (.mp3)": ("HUMAN_01.mp3", "audio/mpeg"),
    "AI Clone (.mp3)": ("AI_CLONE.mp3", "audio/mpeg"),
    "WhatsApp Real (.opus)": ("HUMAN_WHATSAPP.opus", "audio/ogg"),
    "WhatsApp AI (.opus)": ("AI_WHATSAPP.opus", "audio/ogg"),
}

# Compatible with older and newer Streamlit button APIs
_BTN_FULL = (
    {"width": "stretch"}
    if "width" in inspect.signature(st.button).parameters
    else {"use_container_width": True}
)
_DL_FULL = (
    {"width": "stretch"}
    if "width" in inspect.signature(st.download_button).parameters
    else {"use_container_width": True}
)

# ─── Session State Defaults (Light Mode + Welcome Entry Screen) ───────────────
if "theme" not in st.session_state:
    st.session_state["theme"] = "light"
if "page" not in st.session_state:
    st.session_state["page"] = "welcome"


# ─── Callbacks ────────────────────────────────────────────────────────────────
def toggle_theme():
    st.session_state["theme"] = "dark" if st.session_state["theme"] == "light" else "light"


def start_testing():
    st.session_state["page"] = "scanner"


def open_welcome():
    st.session_state["page"] = "welcome"


def use_upload():
    st.session_state["active_source"] = "upload"
    st.session_state.pop("sample_label", None)


def use_sample(label: str):
    st.session_state["page"] = "scanner"
    st.session_state["active_source"] = "sample"
    st.session_state["sample_label"] = label


def clear_sample():
    st.session_state["active_source"] = "cleared"
    st.session_state.pop("sample_label", None)


def _clamp_pct(val) -> float:
    try:
        return max(0.0, min(100.0, float(val)))
    except Exception:
        return 0.0


# ─── Theme Palettes (High-Contrast Light & Dark Modes) ────────────────────────
LIGHT_TOKENS = """
:root, html, body {
  color-scheme: light;
  --bg-primary: #f3f6fb; --bg-surface: #ffffff; --bg-surface-alt: #e8eef6;
  --border: #cbd5e1; --border-strong: #94a3b8;
  --text-primary: #0f172a; --text-secondary: #334155; --text-muted: #475569;
  --accent: #0369a1; --accent-soft: rgba(2,132,199,0.10); --accent-border: #0284c7;
  --green: #047857; --green-bg: #ecfdf5; --green-border: #6ee7b7;
  --red: #b91c1c; --red-bg: #fef2f2; --red-border: #fca5a5;
  --yellow: #92400e; --yellow-bg: #fffbeb; --yellow-border: #fcd34d;
  --blue-text: #1d4ed8; --blue-bg: #eff6ff; --blue-border: #93c5fd;
  --warn-box-bg: #f1f5f9; --warn-box-text: #0f172a;
  --btn-primary-bg: #0369a1; --btn-primary-hover: #075985; --btn-primary-text: #ffffff;
  --btn-sec-bg: #ffffff; --btn-sec-hover: #e8eef6; --btn-sec-text: #0f172a; --btn-sec-border: #94a3b8;
  --code-bg: #e2e8f0; --code-text: #0f172a;
  --shadow-card: 0 2px 10px rgba(15,23,42,0.06); --shadow-hero: 0 10px 30px rgba(15,23,42,0.09);
  --logo-grad: linear-gradient(135deg, #0369a1 0%, #4f46e5 58%, #0284c7 100%);
  --bar-track: #cbd5e1; --scanline: transparent; --native-scheme: light;
}
"""

DARK_TOKENS = """
:root, html, body {
  color-scheme: dark;
  --bg-primary: #070d18; --bg-surface: #0f182a; --bg-surface-alt: #16233b;
  --border: #243554; --border-strong: #3b5582;
  --text-primary: #f1f5f9; --text-secondary: #cbd5e1; --text-muted: #94a3b8;
  --accent: #38bdf8; --accent-soft: rgba(56,189,248,0.14); --accent-border: #38bdf8;
  --green: #34d399; --green-bg: rgba(16,185,129,0.14); --green-border: rgba(52,211,153,0.48);
  --red: #fb7185; --red-bg: rgba(244,63,94,0.15); --red-border: rgba(251,113,133,0.50);
  --yellow: #fbbf24; --yellow-bg: rgba(245,158,11,0.14); --yellow-border: rgba(251,191,36,0.48);
  --blue-text: #7dd3fc; --blue-bg: rgba(56,189,248,0.14); --blue-border: rgba(56,189,248,0.48);
  --warn-box-bg: rgba(15,23,42,0.72); --warn-box-text: #f1f5f9;
  --btn-primary-bg: #0ea5e9; --btn-primary-hover: #38bdf8; --btn-primary-text: #04101d;
  --btn-sec-bg: #121d33; --btn-sec-hover: #1a2a47; --btn-sec-text: #f1f5f9; --btn-sec-border: #36507d;
  --code-bg: #1e293b; --code-text: #e2e8f0;
  --shadow-card: 0 4px 16px rgba(0,0,0,0.32); --shadow-hero: 0 12px 34px rgba(0,0,0,0.48);
  --logo-grad: linear-gradient(135deg, #38bdf8 0%, #a78bfa 55%, #22d3ee 100%);
  --bar-track: #253757; --scanline: rgba(56,189,248,0.015); --native-scheme: dark;
}
"""

active_tokens = LIGHT_TOKENS if st.session_state["theme"] == "light" else DARK_TOKENS

SHARED_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600;700&family=Orbitron:wght@700;900&display=swap');

html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stApp"], [data-testid="stMain"], section.main {
  background: var(--bg-primary) !important; color: var(--text-primary) !important;
  font-family: 'Inter', system-ui, -apple-system, sans-serif !important;
  font-size: 16px !important; color-scheme: var(--native-scheme) !important;
}
[data-testid="stApp"]::before {
  content: ''; position: fixed; inset: 0; pointer-events: none; z-index: 0;
  background: repeating-linear-gradient(0deg, transparent 0px, transparent 2px, var(--scanline) 2px, var(--scanline) 4px);
}
#MainMenu, footer, .stDeployButton, [data-testid="stToolbarActions"] { display: none !important; visibility: hidden !important; }
header[data-testid="stHeader"] { background: transparent !important; box-shadow: none !important; visibility: visible !important; pointer-events: auto !important; }

[data-testid="collapsedControl"], [data-testid="stSidebarCollapsedControl"], [data-testid="stExpandSidebarButton"], [data-testid="stSidebarCollapseButton"] {
  display: flex !important; visibility: visible !important; opacity: 1 !important; pointer-events: auto !important; z-index: 10000 !important;
}
[data-testid="collapsedControl"] button, [data-testid="stSidebarCollapsedControl"] button, [data-testid="stExpandSidebarButton"] button, [data-testid="stSidebarCollapseButton"] button {
  background: var(--bg-surface) !important; border: 1px solid var(--border-strong) !important; border-radius: 8px !important;
  color: var(--accent) !important; min-width: 38px !important; min-height: 38px !important; box-shadow: var(--shadow-card) !important;
}
[data-testid="collapsedControl"] svg, [data-testid="stSidebarCollapsedControl"] svg, [data-testid="stExpandSidebarButton"] svg, [data-testid="stSidebarCollapseButton"] svg {
  fill: var(--accent) !important; stroke: var(--accent) !important; color: var(--accent) !important;
}

.block-container { max-width: 900px !important; padding: 3rem 1.4rem 3.5rem !important; margin: 0 auto !important; position: relative; z-index: 1; }
@media (max-width: 640px) { .block-container { padding: 3.4rem 0.9rem 2.8rem !important; } }

[data-testid="stMarkdownContainer"] h1, [data-testid="stMarkdownContainer"] h2, [data-testid="stMarkdownContainer"] h3, [data-testid="stMarkdownContainer"] h4, [data-testid="stMarkdownContainer"] strong { color: var(--text-primary) !important; }
[data-testid="stMarkdownContainer"] p, [data-testid="stMarkdownContainer"] li, [data-testid="stCaptionContainer"] p { color: var(--text-secondary) !important; font-family: 'Inter', system-ui, sans-serif !important; font-size: 0.98rem !important; line-height: 1.6 !important; }
[data-testid="stMarkdownContainer"] code, .welcome-desc code, .w-step-desc code { background: var(--code-bg) !important; color: var(--code-text) !important; font-family: 'JetBrains Mono', monospace !important; font-size: 0.86em !important; font-weight: 500; padding: 2px 6px !important; border-radius: 4px !important; }
[data-testid="stMarkdownContainer"] a { color: var(--accent) !important; font-weight: 600; text-decoration: underline; text-underline-offset: 3px; }

/* Sidebar */
[data-testid="stSidebar"], [data-testid="stSidebarContent"] { background: var(--bg-surface) !important; border-right: 1px solid var(--border) !important; min-width: 260px !important; }
[data-testid="stSidebar"] p, [data-testid="stSidebar"] li, [data-testid="stSidebar"] label { color: var(--text-primary) !important; font-family: 'Inter', system-ui, sans-serif !important; font-size: 0.94rem !important; }
.sb-title { font-family: 'JetBrains Mono', monospace; font-size: 0.84rem; font-weight: 700; letter-spacing: 0.1em; color: var(--accent); text-transform: uppercase; margin-bottom: 0.75rem; padding-bottom: 0.45rem; border-bottom: 1px solid var(--border); }
.sb-badge { display: flex; align-items: center; gap: 0.6rem; padding: 0.58rem 0.78rem; background: var(--bg-surface-alt); border: 1px solid var(--border); border-radius: 8px; margin-bottom: 0.48rem; font-size: 0.9rem; color: var(--text-primary); font-weight: 500; }
.sb-dot-green { color: var(--green); } .sb-dot-yellow { color: var(--yellow); } .sb-dot-blue { color: var(--blue-text); }
.sb-info { font-size: 0.9rem; color: var(--text-secondary); line-height: 1.68; padding-top: 0.75rem; border-top: 1px solid var(--border); margin-top: 0.75rem; }
.sb-info strong { color: var(--text-primary); }
.sb-target { font-family: 'JetBrains Mono', monospace; font-size: 0.84rem; font-weight: 600; color: var(--accent); letter-spacing: 0.05em; padding: 0.45rem 0 0.75rem; }

/* Selectbox & dropdown menus */
.stSelectbox label, .stSelectbox label p { color: var(--text-primary) !important; font-size: 0.95rem !important; font-weight: 600 !important; }
div[data-baseweb="select"] > div { background: var(--bg-surface-alt) !important; border: 1px solid var(--border-strong) !important; color: var(--text-primary) !important; border-radius: 8px !important; font-size: 0.95rem !important; }
div[data-baseweb="select"] *, div[data-baseweb="select"] svg { color: var(--text-primary) !important; fill: var(--text-primary) !important; }
div[data-baseweb="popover"], div[data-baseweb="popover"] > div, div[data-baseweb="menu"], ul[role="listbox"] { background: var(--bg-surface) !important; border: 1px solid var(--border-strong) !important; border-radius: 8px !important; }
div[data-baseweb="menu"] li, li[role="option"] { background: var(--bg-surface) !important; color: var(--text-primary) !important; font-size: 0.95rem !important; }
div[data-baseweb="menu"] li:hover, li[role="option"]:hover, li[role="option"][aria-selected="true"] { background: var(--bg-surface-alt) !important; color: var(--accent) !important; }

/* Buttons */
div[data-testid="stButton"] button, div[data-testid="stDownloadButton"] button { min-height: 2.85rem !important; border-radius: 10px !important; padding: 0.45rem 0.95rem !important; transition: all 0.18s ease !important; font-family: 'Inter', system-ui, sans-serif !important; font-weight: 600 !important; font-size: 0.95rem !important; }
div[data-testid="stButton"] button[kind="secondary"], div[data-testid="stButton"] button[data-testid="stBaseButton-secondary"], div[data-testid="stDownloadButton"] button { background: var(--btn-sec-bg) !important; border: 1px solid var(--btn-sec-border) !important; color: var(--btn-sec-text) !important; box-shadow: var(--shadow-card) !important; }
div[data-testid="stButton"] button[kind="secondary"] p, div[data-testid="stButton"] button[data-testid="stBaseButton-secondary"] p, div[data-testid="stButton"] button[kind="secondary"] span, div[data-testid="stButton"] button[data-testid="stBaseButton-secondary"] span, div[data-testid="stDownloadButton"] button p, div[data-testid="stDownloadButton"] button span { color: var(--btn-sec-text) !important; font-family: 'Inter', system-ui, sans-serif !important; font-size: 0.94rem !important; font-weight: 600 !important; line-height: 1.25 !important; }
div[data-testid="stButton"] button[kind="secondary"]:hover, div[data-testid="stButton"] button[data-testid="stBaseButton-secondary"]:hover, div[data-testid="stDownloadButton"] button:hover { background: var(--btn-sec-hover) !important; border-color: var(--accent) !important; }
div[data-testid="stButton"] button[kind="primary"], div[data-testid="stButton"] button[data-testid="stBaseButton-primary"] { background: var(--btn-primary-bg) !important; border: 1px solid var(--btn-primary-bg) !important; color: var(--btn-primary-text) !important; box-shadow: var(--shadow-card) !important; min-height: 3.15rem !important; }
div[data-testid="stButton"] button[kind="primary"] p, div[data-testid="stButton"] button[data-testid="stBaseButton-primary"] p, div[data-testid="stButton"] button[kind="primary"] span, div[data-testid="stButton"] button[data-testid="stBaseButton-primary"] span { color: var(--btn-primary-text) !important; font-family: 'Inter', system-ui, sans-serif !important; font-size: 1rem !important; font-weight: 700 !important; letter-spacing: 0.02em !important; line-height: 1.25 !important; }
div[data-testid="stButton"] button[kind="primary"]:hover, div[data-testid="stButton"] button[data-testid="stBaseButton-primary"]:hover { background: var(--btn-primary-hover) !important; border-color: var(--btn-primary-hover) !important; }
div[data-testid="stButton"] button:focus-visible, div[data-testid="stDownloadButton"] button:focus-visible { outline: 2px solid var(--accent) !important; outline-offset: 2px !important; }

/* Welcome entry card */
.top-pill-wrap { display: flex; align-items: center; min-height: 2.85rem; }
.vg-status-pill { display: inline-flex; align-items: center; gap: 0.45rem; font-family: 'JetBrains Mono', monospace; font-size: 0.8rem; font-weight: 600; color: var(--accent); background: var(--accent-soft); border: 1px solid var(--accent-border); border-radius: 999px; padding: 5px 12px; letter-spacing: 0.05em; }
.pill-dot { width: 7px; height: 7px; border-radius: 50%; background: var(--green); }

.welcome-card { background: var(--bg-surface); border: 1px solid var(--border); border-top: 4px solid var(--accent); border-radius: 18px; padding: 2rem 1.85rem 1.6rem; margin: 0.65rem 0 1rem; text-align: center; box-shadow: var(--shadow-hero); }
.welcome-eyebrow { display: inline-block; font-family: 'JetBrains Mono', monospace; font-size: 0.78rem; font-weight: 600; color: var(--accent); background: var(--accent-soft); border: 1px solid var(--accent-border); border-radius: 999px; padding: 4px 12px; letter-spacing: 0.06em; text-transform: uppercase; margin-bottom: 0.8rem; }
.welcome-logo { font-family: 'Orbitron', sans-serif; font-size: clamp(2rem, 5.8vw, 3.05rem); font-weight: 900; letter-spacing: 0.1em; background: var(--logo-grad); -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text; line-height: 1.15; margin-bottom: 0.55rem; }
.welcome-headline { font-size: clamp(1.18rem, 3vw, 1.48rem); font-weight: 700; color: var(--text-primary); line-height: 1.32; max-width: 650px; margin: 0 auto 0.6rem; }
.welcome-desc { font-size: clamp(0.96rem, 2.2vw, 1.03rem); color: var(--text-secondary); line-height: 1.56; max-width: 630px; margin: 0 auto 1.25rem; }
.w-stat-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 0.7rem; margin: 0 0 1.05rem; }
.w-stat { background: var(--bg-surface-alt); border: 1px solid var(--border); border-radius: 10px; padding: 0.75rem 0.55rem; text-align: center; }
.w-stat-num { font-family: 'JetBrains Mono', monospace; font-size: clamp(1.22rem, 3.2vw, 1.62rem); font-weight: 700; color: var(--accent); line-height: 1.15; }
.w-stat-lbl { font-size: clamp(0.78rem, 1.9vw, 0.88rem); font-weight: 500; color: var(--text-secondary); margin-top: 0.22rem; line-height: 1.25; }
.w-step-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 0.7rem; text-align: left; padding-top: 1rem; border-top: 1px solid var(--border); }
.w-step { background: var(--bg-primary); border: 1px solid var(--border); border-radius: 10px; padding: 0.78rem 0.92rem; }
.w-step-title { font-size: 0.94rem; font-weight: 700; color: var(--text-primary); margin-bottom: 0.2rem; }
.w-step-desc { font-size: 0.88rem; color: var(--text-secondary); line-height: 1.44; }
.welcome-meta { text-align: center; margin-top: 0.8rem; font-size: 0.88rem; color: var(--text-muted); line-height: 1.55; }
.welcome-meta a { color: var(--accent) !important; font-weight: 600; text-decoration: underline; text-underline-offset: 3px; }
@media (max-width: 680px) { .w-step-grid { grid-template-columns: 1fr; gap: 0.55rem; } }
@media (max-width: 640px) {
  .welcome-card { padding: 1.4rem 1.1rem 1.2rem; text-align: left; }
  .welcome-headline, .welcome-desc { margin-left: 0; margin-right: 0; }
  .w-stat-grid { gap: 0.45rem; }
}

/* Scanner page */
.vg-header { text-align: center; padding: 0.55rem 0 0.6rem; }
.vg-logo { font-family: 'Orbitron', sans-serif; font-size: clamp(1.7rem, 4.8vw, 2.35rem); font-weight: 900; letter-spacing: 0.1em; background: var(--logo-grad); -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text; line-height: 1.2; }
.vg-sub { font-size: clamp(0.95rem, 2.2vw, 1.04rem); font-weight: 500; color: var(--text-secondary); margin-top: 0.3rem; }
.vg-divider { height: 1px; background: linear-gradient(90deg, transparent, var(--accent), transparent); margin: 0.8rem 0 1.2rem; opacity: 0.45; }
.section-head { font-family: 'JetBrains Mono', monospace; font-size: 0.86rem; font-weight: 700; letter-spacing: 0.1em; text-transform: uppercase; color: var(--accent); margin: 1.45rem 0 0.72rem; display: flex; align-items: center; gap: 0.65rem; }
.section-head::after { content: ''; flex: 1; height: 1px; background: var(--border); }

.upload-label { font-family: 'JetBrains Mono', monospace; font-size: 0.88rem; font-weight: 700; color: var(--accent); letter-spacing: 0.08em; text-transform: uppercase; margin-bottom: 0.45rem; }
.stFileUploader label, .stFileUploader label p { color: var(--text-secondary) !important; font-size: 0.94rem !important; font-weight: 500 !important; }
[data-testid="stFileUploaderDropzone"] { background: var(--bg-surface) !important; border: 1.5px dashed var(--accent-border) !important; border-radius: 12px !important; padding: 1.15rem !important; box-shadow: var(--shadow-card) !important; }
[data-testid="stFileUploaderDropzone"]:hover { background: var(--bg-surface-alt) !important; }
[data-testid="stFileUploaderDropzoneInstructions"] p, [data-testid="stFileUploaderDropzoneInstructions"] span, [data-testid="stFileUploaderDropzoneInstructions"] small { color: var(--text-secondary) !important; font-size: 0.94rem !important; }
[data-testid="stFileUploaderDropzone"] svg { fill: var(--accent) !important; color: var(--accent) !important; }
[data-testid="stFileUploaderDropzone"] button { background: var(--btn-sec-bg) !important; border: 1px solid var(--btn-sec-border) !important; color: var(--btn-sec-text) !important; font-weight: 600 !important; font-size: 0.93rem !important; border-radius: 8px !important; }
[data-testid="stFileUploaderDropzone"] button:hover { background: var(--btn-sec-hover) !important; border-color: var(--accent) !important; }
[data-testid="stFileUploaderFileName"], .uploadedFileName, [data-testid="stFileUploaderFile"] div { color: var(--text-primary) !important; font-family: 'JetBrains Mono', monospace !important; font-size: 0.88rem !important; }
[data-testid="stFileUploaderFile"] small { color: var(--text-muted) !important; font-size: 0.84rem !important; }
[data-testid="stFileUploaderDeleteBtn"] svg { fill: var(--text-secondary) !important; color: var(--text-secondary) !important; }

.sample-head { font-size: 0.96rem; font-weight: 600; color: var(--text-secondary); margin: 1.15rem 0 0.6rem; line-height: 1.5; }
.sample-active-bar { display: flex; justify-content: space-between; align-items: center; gap: 0.6rem; flex-wrap: wrap; background: var(--bg-surface-alt); border: 1px solid var(--border); border-left: 4px solid var(--accent); border-radius: 8px; padding: 0.7rem 1rem; margin: 0.95rem 0 0.65rem; font-family: 'JetBrains Mono', monospace; font-size: 0.88rem; color: var(--text-primary); }
.sample-active-tag { color: var(--accent); font-weight: 700; letter-spacing: 0.06em; }

@keyframes scanPulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.45; } }
@keyframes scanLine { 0% { top: 0%; } 100% { top: 100%; } }
.scan-box { background: var(--bg-surface); border: 1.5px solid var(--accent-border); border-radius: 12px; padding: 1.6rem; text-align: center; position: relative; overflow: hidden; margin: 0.7rem 0; box-shadow: var(--shadow-card); }
.scan-box::after { content: ''; position: absolute; left: 0; right: 0; height: 2px; background: linear-gradient(90deg, transparent, var(--accent), transparent); animation: scanLine 1.8s linear infinite; top: 0; }
.scan-text { font-family: 'JetBrains Mono', monospace; font-size: 0.95rem; font-weight: 600; color: var(--accent); letter-spacing: 0.08em; text-transform: uppercase; animation: scanPulse 1.2s ease-in-out infinite; }
.stSpinner > div { border-top-color: var(--accent) !important; }
[data-testid="stAudio"], [data-testid="stAudio"] audio { color-scheme: var(--native-scheme) !important; margin: 0.4rem 0 0.75rem !important; }

.chain-badge { display: flex; align-items: center; gap: 0.75rem; padding: 0.85rem 1.05rem; border-radius: 10px; font-size: 0.96rem; font-weight: 600; margin: 0.85rem 0 1.05rem; border: 1px solid; border-left: 4px solid; line-height: 1.45; }
.chain-direct { background: var(--green-bg); border-color: var(--green-border); border-left-color: var(--green); color: var(--green); }
.chain-chain { background: var(--yellow-bg); border-color: var(--yellow-border); border-left-color: var(--yellow); color: var(--yellow); }
.chain-overlap { background: var(--blue-bg); border-color: var(--blue-border); border-left-color: var(--blue-text); color: var(--blue-text); }
.chain-dot { width: 9px; height: 9px; border-radius: 50%; flex-shrink: 0; animation: scanPulse 1.6s ease-in-out infinite; }

.verdict-card { border-radius: 14px; padding: 1.65rem 1.5rem; margin-bottom: 0.85rem; border: 1.5px solid; box-shadow: var(--shadow-card); }
.verdict-ai { background: var(--red-bg); border-color: var(--red-border); }
.verdict-human { background: var(--green-bg); border-color: var(--green-border); }
.verdict-uncertain { background: var(--yellow-bg); border-color: var(--yellow-border); }
.verdict-icon { font-size: clamp(1.9rem, 4vw, 2.35rem); margin-bottom: 0.45rem; display: block; }
.verdict-label { font-family: 'Orbitron', sans-serif; font-size: clamp(1.2rem, 3.6vw, 1.54rem); font-weight: 700; letter-spacing: 0.05em; margin-bottom: 0.35rem; line-height: 1.25; }
.verdict-label-ai { color: var(--red); } .verdict-label-human { color: var(--green); } .verdict-label-uncertain { color: var(--yellow); }
.verdict-sub { font-size: 0.99rem; font-weight: 500; color: var(--text-secondary); margin-bottom: 1.15rem; }
.verdict-warning { font-size: 0.98rem; font-weight: 500; color: var(--warn-box-text); background: var(--warn-box-bg); border: 1px solid var(--border); border-radius: 8px; padding: 0.85rem 1rem; line-height: 1.58; }

.conf-row { display: flex; align-items: center; gap: 0.75rem; margin-bottom: 0.65rem; }
.conf-label { font-family: 'JetBrains Mono', monospace; font-size: 0.88rem; font-weight: 700; text-transform: uppercase; width: 68px; flex-shrink: 0; }
.conf-bar-outer { flex: 1; height: 10px; background: var(--bar-track); border-radius: 999px; overflow: hidden; }
.conf-bar-inner { height: 100%; border-radius: 999px; }
.conf-bar-ai { background: linear-gradient(90deg, #e11d48, #fb7185); }
.conf-bar-human { background: linear-gradient(90deg, #059669, #34d399); }
.conf-pct { font-family: 'JetBrains Mono', monospace; font-size: 0.98rem; font-weight: 700; width: 60px; text-align: right; flex-shrink: 0; }
.conf-pct-ai { color: var(--red); } .conf-pct-human { color: var(--green); }

.live-proof { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 0.5rem; background: var(--bg-surface); border: 1px solid var(--border); border-radius: 8px; padding: 0.75rem 1rem; margin: 0.55rem 0 1.15rem; font-family: 'JetBrains Mono', monospace; font-size: 0.86rem; color: var(--text-secondary); }
.live-proof a { color: var(--accent) !important; font-weight: 700; text-decoration: underline; text-underline-offset: 3px; }

.metric-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 0.75rem; margin-bottom: 0.75rem; }
@media (max-width: 720px) { .metric-grid { grid-template-columns: repeat(2, 1fr); gap: 0.65rem; } }
.metric-card { background: var(--bg-surface); border: 1px solid var(--border); border-radius: 10px; padding: 0.95rem 0.9rem; box-shadow: var(--shadow-card); }
.metric-card:hover { border-color: var(--accent); }
.metric-key { font-family: 'JetBrains Mono', monospace; font-size: 0.8rem; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase; color: var(--text-muted); margin-bottom: 0.35rem; }
.metric-val { font-family: 'JetBrains Mono', monospace; font-size: clamp(1.28rem, 3vw, 1.54rem); font-weight: 700; color: var(--accent); line-height: 1.15; }
.metric-desc { font-size: 0.85rem; color: var(--text-secondary); margin-top: 0.32rem; }

.profile-card { background: var(--bg-surface); border: 1px solid var(--border); border-left: 4px solid var(--accent); border-radius: 10px; padding: 0.95rem 1.15rem; font-family: 'JetBrains Mono', monospace; display: flex; justify-content: space-between; align-items: center; gap: 0.65rem; font-size: 0.96rem; flex-wrap: wrap; box-shadow: var(--shadow-card); }
.profile-name { color: var(--accent); font-weight: 700; }
.profile-dist { color: var(--text-secondary); font-size: 0.9rem; white-space: nowrap; }

.flag-item { display: flex; align-items: flex-start; gap: 0.72rem; padding: 0.78rem 1rem; margin-bottom: 0.48rem; border-radius: 8px; font-size: 0.94rem; font-weight: 500; line-height: 1.55; border: 1px solid; border-left: 4px solid; word-break: break-word; }
.flag-ai { background: var(--red-bg); border-color: var(--red-border); border-left-color: var(--red); color: var(--red); }
.flag-human { background: var(--green-bg); border-color: var(--green-border); border-left-color: var(--green); color: var(--green); }
.flag-chain-direct { background: var(--green-bg); border-color: var(--green-border); border-left-color: var(--green); color: var(--green); }
.flag-chain-chain { background: var(--yellow-bg); border-color: var(--yellow-border); border-left-color: var(--yellow); color: var(--yellow); }
.flag-chain-overlap { background: var(--blue-bg); border-color: var(--blue-border); border-left-color: var(--blue-text); color: var(--blue-text); }
.flag-warn { background: var(--yellow-bg); border-color: var(--yellow-border); border-left-color: var(--yellow); color: var(--yellow); }
.flag-neutral { background: var(--bg-surface-alt); border-color: var(--border); border-left-color: var(--border-strong); color: var(--text-secondary); }
.flag-dot { flex-shrink: 0; margin-top: 1px; font-size: 0.96rem; }

[data-testid="stExpander"], [data-testid="stExpander"] details { background: var(--bg-surface) !important; border: 1px solid var(--border) !important; border-radius: 10px !important; }
[data-testid="stExpander"] { margin-top: 1.5rem !important; box-shadow: var(--shadow-card) !important; }
[data-testid="stExpander"] summary, [data-testid="stExpander"] summary p { font-size: 0.98rem !important; font-weight: 700 !important; color: var(--text-primary) !important; }
[data-testid="stExpander"] summary:hover, [data-testid="stExpander"] summary:hover p { color: var(--accent) !important; }
[data-testid="stExpander"] summary svg { fill: var(--accent) !important; color: var(--accent) !important; }
[data-testid="stExpanderDetails"] p, [data-testid="stExpanderDetails"] li { color: var(--text-secondary) !important; font-size: 0.96rem !important; }

.empty-state { margin-top: 1.25rem; padding: 2.2rem 1.4rem; background: var(--bg-surface); border: 1.5px dashed var(--border-strong); border-radius: 12px; text-align: center; }
.empty-icon { font-size: 2.2rem; margin-bottom: 0.65rem; }
.empty-title { font-family: 'Orbitron', sans-serif; font-size: 1.02rem; font-weight: 700; letter-spacing: 0.1em; color: var(--text-primary); text-transform: uppercase; }
.empty-sub { font-size: 0.96rem; color: var(--text-secondary); margin-top: 0.42rem; }
.vg-footer { text-align: center; margin-top: 2rem; padding-top: 1.05rem; border-top: 1px solid var(--border); font-size: 0.9rem; color: var(--text-muted); line-height: 1.55; }

::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: var(--border-strong); border-radius: 3px; }
@keyframes fadeUp { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: translateY(0); } }
.anim-1 { animation: fadeUp 0.28s ease forwards; } .anim-2 { animation: fadeUp 0.28s 0.06s ease both; }
.anim-3 { animation: fadeUp 0.28s 0.12s ease both; } .anim-4 { animation: fadeUp 0.28s 0.18s ease both; }
"""

st.markdown(f"<style>{active_tokens}{SHARED_CSS}</style>", unsafe_allow_html=True)


# ─── Helpers ──────────────────────────────────────────────────────────────────
def _flag_html(cls: str, icon: str, text: str) -> str:
    return f'<div class="flag-item {cls}"><span class="flag-dot">{icon}</span><span>{html.escape(text)}</span></div>'


def render_flag(flag_text: str) -> str:
    t = flag_text
    if any(k in t for k in [
        "AI]", "JS-RATIO-AI", "SHIMMER-FLAT", "SHIMMER-CONTROLLED",
        "PITCHSD-FLAT", "HNR-HIGH+AI", "OVERLAP-AI", "CHAIN-AI",
        "CHAIN-DETECTED: CHAIN", "CHAIN-DETECTED: DIRECT", "CHAIN-DETECTED: OVERLAP",
    ]):
        if "CHAIN-DETECTED" in t:
            if "DIRECT" in t:
                return _flag_html("flag-chain-direct", "🟢", t)
            elif "CHAIN" in t and "OVERLAP" not in t:
                return _flag_html("flag-chain-chain", "🟡", t)
            else:
                return _flag_html("flag-chain-overlap", "🔵", t)
        return _flag_html("flag-ai", "🔴", t)
    elif any(k in t for k in [
        "Human]", "JS-RATIO-HUMAN", "SHIMMER-HIGH", "SHIMMER-EXTREME",
        "HNR-NOISY", "PITCHSD-EXTREME", "OVERLAP-HUMAN", "CHAIN-HUMAN", "DIRECT-HUMAN",
    ]):
        return _flag_html("flag-human", "🟢", t)
    elif "WARNING" in t:
        return _flag_html("flag-warn", "⚠", t)
    return _flag_html("flag-neutral", "◆", t)


# ─── Sidebar (Existing Logic Preserved) ───────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="sb-title">⚙ Forensic Context</div>', unsafe_allow_html=True)
    use_case = st.selectbox(
        "Analysis Target",
        [
            "Voice Note Scam", "Insurance Fraud", "Bank Vishing",
            "Legal Evidence", "KYC Verification", "Deepfake Investigation",
        ],
        label_visibility="visible",
    )
    st.markdown(f'<div class="sb-target">▸ {html.escape(use_case.upper())}</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="sb-title" style="margin-top:0.5rem">Recording Chain</div>'
        '<div class="sb-badge"><span class="sb-dot-green">●</span> Direct — Studio / clean mic</div>'
        '<div class="sb-badge"><span class="sb-dot-yellow">●</span> Chain — WhatsApp / Phone line</div>'
        '<div class="sb-badge"><span class="sb-dot-blue">●</span> Overlap — Borderline quality</div>'
        '<div class="sb-info"><strong>Test accuracy:</strong> ~95%<br>'
        '<strong>Features:</strong> HNR · Shimmer · Jitter<br>JS Ratio · PitchSD · Voiced %</div>',
        unsafe_allow_html=True,
    )

theme_label = "🌙 Dark Mode" if st.session_state["theme"] == "light" else "☀️ Light Mode"


# ══════════════════════════════════════════════════════════════════════════════
# SCREEN 1: SINGLE-SCREEN WELCOME CARD → CLICK START → DIRECTLY TO TESTING
# ══════════════════════════════════════════════════════════════════════════════
if st.session_state["page"] == "welcome":
    top_l, top_r = st.columns([2.2, 1.0])
    with top_l:
        st.markdown(
            '<div class="top-pill-wrap">'
            '<span class="vg-status-pill"><span class="pill-dot"></span>ENGINE v6.1 · LIVE</span>'
            '</div>',
            unsafe_allow_html=True,
        )
    with top_r:
        st.button(
            theme_label,
            key="theme_toggle_welcome",
            type="secondary",
            on_click=toggle_theme,
            **_BTN_FULL,
        )

    st.markdown(
        '<div class="welcome-card anim-1">'
        '<div class="welcome-eyebrow">Acoustic Forensics · Built &amp; Deployed on Embarko</div>'
        '<div class="welcome-logo">VOCALGUARD</div>'
        '<div class="welcome-headline">Catch AI-cloned WhatsApp voice notes in seconds.</div>'
        '<div class="welcome-desc">'
        'Real vocal-cord signal forensics right in your browser — detects synthetic '
        'clones even after heavy WhatsApp <code>.opus</code> compression. '
        'Zero guesswork, zero hardcoded results.'
        '</div>'
        '<div class="w-stat-grid">'
        '<div class="w-stat"><div class="w-stat-num">100+</div><div class="w-stat-lbl">Custom Voice Dataset</div></div>'
        '<div class="w-stat"><div class="w-stat-num">6+</div><div class="w-stat-lbl">Vocal Biomarkers</div></div>'
        '<div class="w-stat"><div class="w-stat-num">~95%</div><div class="w-stat-lbl">Internal Test Accuracy</div></div>'
        '</div>'
        '<div class="w-step-grid">'
        '<div class="w-step"><div class="w-step-title">1. Chain Detection</div>'
        '<div class="w-step-desc">Separates clean mic recordings from compressed WhatsApp <code>.opus</code> calls.</div></div>'
        '<div class="w-step"><div class="w-step-title">2. Signal Physics</div>'
        '<div class="w-step-desc">Measures HNR, Jitter, Shimmer, JS Ratio, Pitch SD &amp; voiced frames live.</div></div>'
        '<div class="w-step"><div class="w-step-title">3. Live Verification</div>'
        '<div class="w-step-desc">4 built-in test clips you can play, download, rename &amp; re-upload.</div></div>'
        '</div>'
        '</div>',
        unsafe_allow_html=True,
    )

    st.button(
        "OK, Start Testing →",
        key="start_testing_btn",
        type="primary",
        on_click=start_testing,
        **_BTN_FULL,
    )

    st.markdown(
        '<div class="welcome-meta">'
        'Supports MP3 · WAV · OGG · OPUS (WhatsApp) · M4A<br>'
        f'<a href="{REPO_URL}" target="_blank">Vocal_Guard on GitHub ↗</a>'
        f' &nbsp;·&nbsp; <a href="{ENGINE_GITHUB_URL}" target="_blank">Inspect engine.py ↗</a>'
        '</div>',
        unsafe_allow_html=True,
    )


# ══════════════════════════════════════════════════════════════════════════════
# SCREEN 2: LIVE TESTING / FORENSIC SCANNER (ALL ENGINE LOGIC UNTOUCHED)
# ══════════════════════════════════════════════════════════════════════════════
else:
    bar_l, bar_r = st.columns([1.0, 1.0])
    bar_l.button("← Intro", key="back_to_welcome_btn", type="secondary", on_click=open_welcome, **_BTN_FULL)
    bar_r.button(theme_label, key="theme_toggle_scanner", type="secondary", on_click=toggle_theme, **_BTN_FULL)

    st.markdown(
        '<div class="vg-header">'
        '<div class="vg-logo">VOCALGUARD</div>'
        '<div class="vg-sub">Acoustic Forensics · Live Voice Authenticity Scanner</div>'
        '</div><div class="vg-divider"></div>',
        unsafe_allow_html=True,
    )

    st.markdown('<div class="upload-label">▸ Upload Audio Evidence</div>', unsafe_allow_html=True)
    uploaded_file = st.file_uploader(
        "Supported formats: MP3 · WAV · OGG · OPUS (WhatsApp) · M4A",
        type=["mp3", "wav", "ogg", "opus", "m4a"],
        label_visibility="visible",
        on_change=use_upload,
    )

    st.markdown(
        '<div class="sample-head">No audio handy? Tap a live test sample (runs through the exact same engine):</div>',
        unsafe_allow_html=True,
    )
    selected_sample = (
        st.session_state.get("sample_label")
        if st.session_state.get("active_source") == "sample"
        else None
    )
    cols = st.columns(2)
    for i, label in enumerate(SAMPLES):
        cols[i % 2].button(
            label,
            key=f"sc_sample_{i}",
            type="primary" if selected_sample == label else "secondary",
            on_click=use_sample,
            args=(label,),
            **_BTN_FULL,
        )

    audio_bytes, audio_name, audio_mime, is_sample_mode = None, None, None, False
    active_src = st.session_state.get("active_source")

    if active_src == "sample" and selected_sample in SAMPLES:
        fname, audio_mime = SAMPLES[selected_sample]
        fpath = os.path.join(SAMPLE_DIR, fname)
        if os.path.exists(fpath):
            with open(fpath, "rb") as f:
                audio_bytes = f.read()
            audio_name, is_sample_mode = fname, True
        else:
            st.markdown(_flag_html("flag-warn", "⚠", f"Sample file not found: {fname}"), unsafe_allow_html=True)
    elif active_src != "cleared" and uploaded_file is not None:
        audio_bytes = uploaded_file.getvalue()
        audio_name = uploaded_file.name
        ext_up = os.path.splitext(audio_name)[1].lower()
        audio_mime = {".mp3": "audio/mpeg", ".wav": "audio/wav", ".ogg": "audio/ogg", ".opus": "audio/ogg", ".m4a": "audio/mp4"}.get(ext_up)

    if audio_bytes and audio_name:
        safe_name = os.path.basename(audio_name)
        _, ext = os.path.splitext(safe_name)
        ext = ext.lower()

        source_tag = "LIVE SAMPLE" if is_sample_mode else "UPLOADED EVIDENCE"
        st.markdown(
            f'<div class="sample-active-bar">'
            f'<span><span class="sample-active-tag">{source_tag} · </span>{html.escape(safe_name)}</span>'
            f'<span style="color:var(--text-muted)">{len(audio_bytes) / 1024:.1f} KB</span></div>',
            unsafe_allow_html=True,
        )

        scan_ph = st.empty()
        scan_ph.markdown(
            '<div class="scan-box"><div class="scan-text">⬡ Running live acoustic analysis ⬡</div></div>',
            unsafe_allow_html=True,
        )

        playback_bytes, playback_mime = audio_bytes, audio_mime
        t0 = time.perf_counter()

        with tempfile.TemporaryDirectory() as tmp_dir:
            temp_path = os.path.join(tmp_dir, safe_name)
            with open(temp_path, "wb") as f:
                f.write(audio_bytes)

            analysis_path = temp_path
            if ext in (".opus", ".m4a"):
                converted_path = os.path.join(tmp_dir, "converted_audio.mp3")
                try:
                    res = subprocess.run(
                        ["ffmpeg", "-y", "-loglevel", "error", "-i", temp_path, converted_path],
                        capture_output=True, check=False,
                    )
                    if res.returncode == 0 and os.path.exists(converted_path) and os.path.getsize(converted_path) > 0:
                        analysis_path = converted_path
                        with open(converted_path, "rb") as cf:
                            playback_bytes = cf.read()
                        playback_mime = "audio/mpeg"
                except Exception:
                    pass

            with st.spinner(""):
                r = run_forensic_analysis(analysis_path)

        elapsed = time.perf_counter() - t0
        scan_ph.empty()

        # Audio Player (MP3 playback ensures iOS/Safari compatibility)
        st.audio(playback_bytes, format=playback_mime)

        if is_sample_mode:
            dl_col, clr_col = st.columns([3, 1])
            dl_col.download_button(
                label=f"⬇ Download {safe_name} (rename & re-upload to verify)",
                data=audio_bytes,
                file_name=safe_name,
                mime=audio_mime or "application/octet-stream",
                **_DL_FULL,
            )
            clr_col.button("✕ Clear", key="clear_sample_btn", on_click=clear_sample, **_BTN_FULL)

        if r.get("error"):
            st.markdown(_flag_html("flag-warn", "⚠", f"Analysis Error: {r['error']}"), unsafe_allow_html=True)
        else:
            chain = r.get("chain", "UNKNOWN")
            if chain == "DIRECT":
                st.markdown('<div class="chain-badge chain-direct anim-1"><div class="chain-dot" style="background:var(--green)"></div><span>Direct audio — High quality · Studio / Headset mic</span></div>', unsafe_allow_html=True)
            elif chain == "CHAIN":
                st.markdown('<div class="chain-badge chain-chain anim-1"><div class="chain-dot" style="background:var(--yellow)"></div><span>Chain audio — Compressed · WhatsApp / Phone line</span></div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="chain-badge chain-overlap anim-1"><div class="chain-dot" style="background:var(--blue-text)"></div><span>Overlap zone — Borderline quality · Dual-mode analysis applied</span></div>', unsafe_allow_html=True)

            verdict = r["verdict"]
            ai_conf, hum_conf = r["ai_confidence"], r["human_confidence"]
            ai_bar, hum_bar = _clamp_pct(ai_conf), _clamp_pct(hum_conf)

            if verdict == "AI_GENERATED":
                v_cls, v_lcls, v_icon = "verdict-ai", "verdict-label-ai", "🤖"
                v_label, v_sub = "Synthetic Voice Detected", "Acoustic markers indicate AI generation"
                v_warn = "⚠️ High probability of synthesized or cloned voice. Do not authorise financial transactions or identity actions."
            elif verdict == "HUMAN":
                v_cls, v_lcls, v_icon = "verdict-human", "verdict-label-human", "👤"
                v_label, v_sub = "Authentic Human Voice", "Acoustic markers align with natural vocal dynamics"
                v_warn = "✅ Vocal patterns consistent with live human speech. Standard verification protocols apply."
            else:
                v_cls, v_lcls, v_icon = "verdict-uncertain", "verdict-label-uncertain", "⚠"
                v_label, v_sub = "Inconclusive Result", "Mixed acoustic signals — further review required"
                v_warn = "🔍 Edge case detected. Manual forensic review or re-recording in controlled conditions recommended."

            st.markdown(
                f'<div class="verdict-card {v_cls} anim-2">'
                f'<span class="verdict-icon">{v_icon}</span>'
                f'<div class="verdict-label {v_lcls}">{v_label}</div>'
                f'<div class="verdict-sub">{v_sub}</div>'
                f'<div style="margin:0.85rem 0 0.9rem">'
                f'<div class="conf-row"><span class="conf-label" style="color:var(--red)">AI</span>'
                f'<div class="conf-bar-outer"><div class="conf-bar-inner conf-bar-ai" style="width:{ai_bar}%"></div></div>'
                f'<span class="conf-pct conf-pct-ai">{ai_conf}%</span></div>'
                f'<div class="conf-row"><span class="conf-label" style="color:var(--green)">Human</span>'
                f'<div class="conf-bar-outer"><div class="conf-bar-inner conf-bar-human" style="width:{hum_bar}%"></div></div>'
                f'<span class="conf-pct conf-pct-human">{hum_conf}%</span></div></div>'
                f'<div class="verdict-warning">{v_warn}</div></div>'
                f'<div class="live-proof anim-2">'
                f'<span>⚡ Computed live in {elapsed:.2f}s · Zero hardcoded results</span>'
                f'<a href="{ENGINE_GITHUB_URL}" target="_blank">Inspect engine.py on GitHub ↗</a></div>',
                unsafe_allow_html=True,
            )

            if "metrics" in r:
                m = r["metrics"]
                st.markdown('<div class="section-head">Acoustic Metrics</div>', unsafe_allow_html=True)
                st.markdown(
                    f'<div class="metric-grid anim-3">'
                    f'<div class="metric-card"><div class="metric-key">HNR</div><div class="metric-val">{m["hnr_db"]}</div><div class="metric-desc">dB · chain detector</div></div>'
                    f'<div class="metric-card"><div class="metric-key">Shimmer</div><div class="metric-val">{m["shimmer_pct"]}</div><div class="metric-desc">% amplitude variation</div></div>'
                    f'<div class="metric-card"><div class="metric-key">Jitter</div><div class="metric-val">{m["jitter_pct"]}</div><div class="metric-desc">% pitch frequency var</div></div>'
                    f'<div class="metric-card"><div class="metric-key">JS Ratio</div><div class="metric-val">{m["js_ratio"]}</div><div class="metric-desc">jitter / shimmer</div></div></div>'
                    f'<div class="metric-grid anim-3">'
                    f'<div class="metric-card"><div class="metric-key">Pitch SD</div><div class="metric-val">{m["pitch_sd_hz"]}</div><div class="metric-desc">Hz std deviation</div></div>'
                    f'<div class="metric-card"><div class="metric-key">Pitch</div><div class="metric-val">{m["pitch_hz"]}</div><div class="metric-desc">Hz mean F0</div></div>'
                    f'<div class="metric-card"><div class="metric-key">Voiced</div><div class="metric-val">{round(m["voiced_fraction"] * 100)}%</div><div class="metric-desc">voiced speech frames</div></div>'
                    f'<div class="metric-card"><div class="metric-key">Duration</div><div class="metric-val">{m["duration_sec"]}s</div><div class="metric-desc">analysed audio length</div></div></div>',
                    unsafe_allow_html=True,
                )

            st.markdown('<div class="section-head">Closest Acoustic Profile</div>', unsafe_allow_html=True)
            st.markdown(
                f'<div class="profile-card anim-3">'
                f'<span class="profile-name">⬡ {html.escape(str(r["closest_profile"]))}</span>'
                f'<span class="profile-dist">distance: {r["profile_distance"]}</span></div>',
                unsafe_allow_html=True,
            )

            st.markdown('<div class="section-head anim-4">Signal Analysis Flags</div>', unsafe_allow_html=True)
            if r.get("flags"):
                st.markdown(f'<div class="anim-4">{"".join(render_flag(f) for f in r["flags"])}</div>', unsafe_allow_html=True)
    else:
        st.markdown(
            '<div class="empty-state"><div class="empty-icon">📡</div>'
            '<div class="empty-title">Awaiting Audio Evidence</div>'
            '<div class="empty-sub">Upload your own recording or tap any live sample above</div></div>',
            unsafe_allow_html=True,
        )

    with st.expander("How the Forensic Engine & 100+ Dataset Work"):
        st.markdown(
            f"- **Pipeline:** Audio is normalized (`ffmpeg` converts compressed `.opus` / `.m4a`), "
            f"classified into a recording chain (`DIRECT`, `CHAIN`, or `OVERLAP`), and passed through "
            f"live acoustic feature extraction inside `engine.py`.\n"
            f"- **Biomarkers:** Harmonic-to-Noise Ratio (`HNR`), `Shimmer`, `Jitter`, `JS Ratio`, "
            f"`Pitch SD`, mean `F0`, and `Voiced %` are scored against profiles calibrated on a custom "
            f"**100+ real and AI-cloned voice dataset**.\n"
            f"- **Anti-hardcoding verification:** Both `WhatsApp Real (.opus)` and `WhatsApp AI (.opus)` "
            f"share the exact same container format — download any sample above, rename it to anything, "
            f"and re-upload to confirm the same live result.\n"
            f"- **Source code:** [View `engine.py` on GitHub]({ENGINE_GITHUB_URL})"
        )

    st.markdown('<div class="vg-footer">VocalGuard · Engine v6.1 · Deployed live on Embarko</div>', unsafe_allow_html=True)
