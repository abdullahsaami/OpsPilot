"""OpsVeyor visual design system for the Streamlit dashboard.

Design language: enterprise-light, inspired by Google / Microsoft / Apple
operations consoles - neutral surfaces, a single confident blue, tight type,
12px radii, hairline borders and almost no shadow. No gradients, no glow,
no emoji. All colour is defined here so the UI stays consistent.
"""

from __future__ import annotations

import html as html_lib

import streamlit as st

ACCENT = "#B23A24"   # signal vermilion - the single operational accent
INK = "#2A251D"      # warm near-black ink
MUTED = "#756C5D"    # warm stone gray
BORDER = "#E5DECF"   # warm hairline
SURFACE = "#FFFFFF"
SURFACE_MUTED = "#F1ECE2"  # warm paper / stone
SUCCESS = "#8A8172"  # neutral stone (no green status)
WARNING = "#A9822F"  # muted ochre, used only in tiny marks
DANGER = "#B23A24"

SEVERITY_COLOR = {
    "Critical": DANGER,
    "High": "#d1242f",
    "Action": ACCENT,
    "Medium": WARNING,
    "Low": MUTED,
    "Info": ACCENT,
}

# Soft tinted pill backgrounds with darker text (Linear/Stripe-style status).
SEVERITY_TINT = {
    "Critical": ("#ffebe9", "#cf222e"),
    "High": ("#ffebe9", "#cf222e"),
    "Action": ("#ddf4ff", "#0969da"),
    "Medium": ("#fff8c5", "#9a6700"),
    "Low": ("#eef1f4", "#59636e"),
    "Info": ("#ddf4ff", "#0969da"),
}

CSS = """
<style>
:root {
  --ov-accent: #B23A24;
  --ov-ink: #2A251D;
  --ov-muted: #756C5D;
  --ov-border: #E5DECF;
  --ov-surface: #ffffff;
  --ov-muted-bg: #F1ECE2;
  --ov-radius: 14px;
}
html, body, [class*="css"] {
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
  -webkit-font-smoothing: antialiased;
  text-rendering: optimizeLegibility;
}
#MainMenu { visibility: hidden; }
footer { visibility: hidden; }
header[data-testid="stHeader"] { background: transparent; }

/* Layout rhythm */
html, body { overflow-x: hidden; }
.block-container { padding-top: 2.2rem; padding-bottom: 3rem; max-width: 1320px; min-width: 0; }
[data-testid="stMainBlockContainer"], [data-testid="stMain"] { min-width: 0; }
section[data-testid="stSidebar"] {
  border-right: 1px solid var(--ov-border);
  background: var(--ov-muted-bg);
}
section[data-testid="stSidebar"] .block-container { padding-top: 1.6rem; }

/* Every media element scales inside its card - nothing overflows */
.stImage, [data-testid="stImage"], .stPyplot, [data-testid="stPyplot"] { max-width: 100%; }
.stImage img, [data-testid="stImage"] img, .stPyplot img { max-width: 100%; height: auto !important; }

/* Bordered Streamlit containers share the card language */
[data-testid="stVerticalBlockBorderWrapper"] {
  border-radius: var(--ov-radius) !important;
  border-color: var(--ov-border) !important;
  box-shadow: 0 1px 2px rgba(16,24,40,.04);
  background: var(--ov-surface);
}

/* Dataframe cards never break the page: internal horizontal scroll only */
div[data-testid="stDataFrame"] { min-width: 0; max-width: 100%; }
[data-testid="stDataFrame"] .glideDataEditor { min-width: 0; }

/* Long unbroken strings (IDs, paths) wrap instead of overflowing */
.ov-obs, .ov-obs p, .ov-kpi, .ov-kpi-sub, .ov-kpi-label { overflow-wrap: anywhere; word-break: break-word; }

/* Headings */
h1, h2, h3 { letter-spacing: -0.02em; color: var(--ov-ink); }
.ov-page-title { font-size: 2.05rem; font-weight: 650; letter-spacing: -0.03em;
  line-height: 1.15; margin: 0; color: var(--ov-ink); }
.ov-page-sub { color: var(--ov-muted); font-size: 0.98rem; margin: 0.35rem 0 0; }
.ov-section-title { font-size: 1.06rem; font-weight: 650; letter-spacing: -0.01em;
  color: var(--ov-ink); margin: 1.4rem 0 0.7rem; display:flex; align-items:center; gap:8px; }
.ov-section-title::before { content:""; width: 4px; height: 18px; border-radius: 3px;
  background: var(--ov-accent); display:inline-block; }

/* Status chip */
.ov-chip { display:inline-flex; align-items:center; gap:7px; font-size: .8rem; font-weight:600;
  color: var(--ov-muted); background: var(--ov-surface); border:1px solid var(--ov-border);
  padding: 5px 12px; border-radius: 999px; white-space: nowrap; }
.ov-chip .ov-dot { width:8px; height:8px; border-radius:50%; background: var(--ov-accent); }

/* KPI cards */
.ov-kpi-grid { display:grid; grid-template-columns: repeat(4, minmax(0,1fr)); gap: 14px; margin: 6px 0 4px; }

/* ---------- Responsive: tablet ---------- */
@media (max-width: 1200px) {
  .ov-kpi-grid { grid-template-columns: repeat(2, minmax(0,1fr)); }
  .ov-steps { grid-template-columns: 1fr; }
}

/* ---------- Responsive: phones ---------- */
@media (max-width: 720px) {
  .block-container { padding-left: 1rem; padding-right: 1rem; padding-top: 1.4rem; }
  .ov-kpi-grid { grid-template-columns: minmax(0,1fr); gap: 11px; }
  .ov-kpi-value { font-size: 1.5rem; }
  .ov-page-title { font-size: 1.6rem !important; }
  .ov-hero { padding: 22px 18px; }
  .ov-hero h2 { font-size: 1.28rem; }
  /* Stack every Streamlit column row vertically so nothing is squeezed */
  [data-testid="stHorizontalBlock"] {
    flex-direction: column !important;
    gap: 0.9rem !important;
  }
  [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
    width: 100% !important;
    flex: 1 1 100% !important;
    min-width: 0 !important;
  }
  /* Tabs scroll horizontally as compact pills instead of wrapping/overlapping */
  .stTabs [data-baseweb="tab-list"] { gap: 2px; overflow-x: auto; scrollbar-width: none; }
  .stTabs [data-baseweb="tab-list"]::-webkit-scrollbar { display: none; }
  .stTabs [data-baseweb="tab"] { padding: 0 12px; font-size: .84rem; white-space: nowrap; }
  .ov-chip { width: 100%; justify-content: center; }
}
.ov-kpi { background: var(--ov-surface); border:1px solid var(--ov-border); border-radius: var(--ov-radius);
  padding: 16px 18px 14px; box-shadow: 0 1px 2px rgba(16,24,40,.04); min-width:0; }
.ov-kpi-label { font-size: .8rem; font-weight: 600; color: var(--ov-muted); margin-bottom: 7px;
  line-height: 1.3; min-height: 2.05em; display: flex; align-items: flex-start; }
.ov-kpi-value { font-size: 1.72rem; font-weight: 650; letter-spacing: -0.03em; color: var(--ov-ink);
  font-variant-numeric: tabular-nums; line-height: 1.05; }
.ov-kpi-sub { font-size: .78rem; color: var(--ov-muted); margin-top: 7px; }
/* Values stay neutral and premium; status is carried by labels and charts. */
.ov-kpi-value.is-good, .ov-kpi-value.is-bad, .ov-kpi-value.is-warn { color: var(--ov-ink); }

/* Observation cards */
.ov-obs { border:1px solid var(--ov-border); border-radius: 12px;
  padding: 14px 16px; margin: 10px 0; background: var(--ov-surface);
  box-shadow: 0 1px 2px rgba(16,24,40,.04); }
.ov-obs-head { display:flex; align-items:center; gap:10px; flex-wrap:wrap; margin-bottom:7px; }
.ov-obs-title { font-weight: 650; font-size: .97rem; color: var(--ov-ink); }
.ov-badge { font-size: .7rem; font-weight: 700; letter-spacing: .04em; text-transform: uppercase;
  padding: 3px 9px; border-radius: 999px; }
.ov-rule { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: .72rem;
  color: var(--ov-muted); background: var(--ov-muted-bg); border:1px solid var(--ov-border);
  padding: 2px 7px; border-radius: 6px; }
.ov-obs p { margin: 5px 0; font-size: .885rem; line-height: 1.55; color: #333a44; }
.ov-obs .ov-meta { color: var(--ov-muted); font-size: .78rem; margin-top: 8px; }

/* Tables & dataframes */
div[data-testid="stDataFrame"] { border: 1px solid var(--ov-border); border-radius: 12px; overflow: hidden; }
.stDataFrame [data-testid="stDataFrameResizable"] { border-radius: 12px; }

/* Tabs - enterprise underline style */
.stTabs [data-baseweb="tab-list"] { gap: 6px; border-bottom: 1px solid var(--ov-border); }
.stTabs [data-baseweb="tab"] {
  height: 46px; padding: 0 16px; font-size: .9rem; font-weight: 600; color: var(--ov-muted);
  border-radius: 10px 10px 0 0; background: transparent;
}
.stTabs [data-baseweb="tab"]:hover { color: var(--ov-ink); background: var(--ov-muted-bg); }
.stTabs [aria-selected="true"] { color: var(--ov-accent) !important; }
.stTabs [data-baseweb="tab-highlight"] { background-color: var(--ov-accent); height: 3px; border-radius: 3px; }
.stTabs [data-baseweb="tab-border"] { display: none; }

/* Buttons */
.stButton > button, .stDownloadButton > button, .stFormSubmitButton > button {
  border-radius: 10px; font-weight: 600; border: 1px solid var(--ov-border);
  transition: background .12s ease, border-color .12s ease;
}
.stButton > button[kind="primary"], .stFormSubmitButton > button[kind="primary"] {
  background: var(--ov-accent); border-color: var(--ov-accent);
}
.stButton > button[kind="primary"]:hover, .stFormSubmitButton > button[kind="primary"]:hover {
  background: #0860c4; border-color: #0860c4;
}

/* Inputs */
.stTextInput input, .stNumberInput input, .stDateInput input, .stSelectbox [data-baseweb="select"] > div,
.stMultiSelect [data-baseweb="select"] > div, .stTextArea textarea { border-radius: 10px; }

/* Expander */
div[data-testid="stExpander"] { border: 1px solid var(--ov-border); border-radius: 12px;
  background: var(--ov-surface); }

/* Alerts */
div[data-testid="stAlert"] { border-radius: 12px; }

/* Sidebar nav-ish radio */
section[data-testid="stSidebar"] .stRadio label { font-weight: 600; }

/* Welcome panel */
.ov-hero { border:1px solid var(--ov-border); border-radius: 18px; padding: 30px 32px;
  background: linear-gradient(180deg, #ffffff 0%, #F7F3EA 100%); margin: 8px 0 18px; }
.ov-hero h2 { margin: 0 0 8px; font-size: 1.5rem; letter-spacing: -0.025em; }
.ov-hero p { color: var(--ov-muted); font-size: .95rem; line-height: 1.6; margin: 6px 0; }
.ov-steps { display:grid; grid-template-columns: repeat(3,1fr); gap:14px; margin-top:18px; }
.ov-step { background:#fff; border:1px solid var(--ov-border); border-radius:14px; padding:16px 18px; }
.ov-step-num { width:26px; height:26px; border-radius:8px; background: var(--ov-accent); color:#fff;
  font-weight:700; font-size:.85rem; display:flex; align-items:center; justify-content:center; margin-bottom:10px; }
.ov-step b { display:block; margin-bottom:4px; font-size:.92rem; }
.ov-step span { color: var(--ov-muted); font-size:.83rem; line-height:1.5; display:block; }
.ov-foot { color: var(--ov-muted); font-size:.8rem; margin-top: 26px; text-align:center; }
</style>
"""


def inject_theme() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


def page_header(title: str, subtitle: str, chip_text: str, chip_tone: str = "accent") -> None:
    dot = {"accent": ACCENT, "green": SUCCESS, "amber": WARNING}.get(chip_tone, ACCENT)
    st.markdown(
        f'<div style="display:flex;justify-content:space-between;align-items:flex-start;gap:18px;flex-wrap:wrap">'
        f'<div><h1 class="ov-page-title">{html_lib.escape(title)}</h1>'
        f'<p class="ov-page-sub">{html_lib.escape(subtitle)}</p></div>'
        f'<span class="ov-chip"><span class="ov-dot" style="background:{dot}"></span>{html_lib.escape(chip_text)}</span>'
        f"</div>",
        unsafe_allow_html=True,
    )


def section_title(text: str) -> None:
    st.markdown(f'<div class="ov-section-title">{html_lib.escape(text)}</div>', unsafe_allow_html=True)


def kpi_row(cards: list[dict]) -> None:
    """cards: [{label, value, sub, tone}] tone in {'', 'good','bad','warn'}."""
    items = []
    for c in cards:
        tone = f" is-{c.get('tone', '')}" if c.get("tone") else ""
        sub = f'<div class="ov-kpi-sub">{html_lib.escape(str(c["sub"]))}</div>' if c.get("sub") else ""
        items.append(
            '<div class="ov-kpi">'
            f'<div class="ov-kpi-label">{html_lib.escape(str(c["label"]))}</div>'
            f'<div class="ov-kpi-value{tone}">{html_lib.escape(str(c["value"]))}</div>'
            f"{sub}</div>"
        )
    st.markdown(f'<div class="ov-kpi-grid">{"".join(items)}</div>', unsafe_allow_html=True)


def observation_cards(observations) -> None:
    if observations is None or len(observations) == 0:
        st.info("No thresholds breached under the current configuration.")
        return
    for _, row in observations.iterrows():
        bg, fg = SEVERITY_TINT.get(str(row["severity"]), ("#eef1f4", MUTED))
        st.markdown(
            '<div class="ov-obs">'
            '<div class="ov-obs-head">'
            f'<span class="ov-badge" style="background:{bg};color:{fg}">{html_lib.escape(str(row["severity"]))}</span>'
            f'<span class="ov-obs-title">{html_lib.escape(str(row["title"]))}</span>'
            f'<span class="ov-rule">{html_lib.escape(str(row["rule_id"]))}</span>'
            "</div>"
            f'<p><b>Evidence:</b> {html_lib.escape(str(row["evidence"]))}</p>'
            f'<p><b>Recommended action:</b> {html_lib.escape(str(row["recommendation"]))}</p>'
            f'<div class="ov-meta">Impacted: {html_lib.escape(str(row["impacted_entities"]))} · '
            f'Source: {html_lib.escape(str(row["source_module"]))}</div>'
            "</div>",
            unsafe_allow_html=True,
        )


def welcome_panel() -> None:
    st.markdown(
        """
        <div class="ov-hero">
          <h2>Turn a task export into an operations control room</h2>
          <p>Upload the task list your team already keeps in Google Sheets, Excel, Asana or Jira.
          OpsVeyor maps the columns automatically, calculates SLA, workload and bottlenecks,
          and gives you a management report in seconds.</p>
          <div class="ov-steps">
            <div class="ov-step"><div class="ov-step-num">1</div><b>Export your tasks</b>
              <span>Download a CSV or Excel file from your tracker, or start from the OpsVeyor template.</span></div>
            <div class="ov-step"><div class="ov-step-num">2</div><b>Upload and map columns</b>
              <span>Drop the file in the sidebar. Common column names are matched automatically.</span></div>
            <div class="ov-step"><div class="ov-step-num">3</div><b>Run the operation</b>
              <span>Review the dashboard, alerts, workload and what-if scenarios, then export the report.</span></div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
