"""OpsVeyor visual design system for the Streamlit dashboard.

Design language: "Operations Ledger" - warm paper surfaces, warm ink,
hairline rules, tabular figures and one signal vermilion reserved for items
that need action. Card-critical styling is also applied inline by the
component helpers below, because deployed Streamlit environments may strip
injected <style> blocks; the layout must remain card-based everywhere.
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

# Warm, quiet status pills. Critical/High use the vermilion family; the rest
# stay in stone/ochre so color still carries meaning without looking garish.
SEVERITY_TINT = {
    "Critical": ("#F9E9E2", "#9E2F1B"),
    "High": ("#F9E9E2", "#9E2F1B"),
    "Action": ("#EFE9DC", "#2A251D"),
    "Medium": ("#F4EDD7", "#7A5C14"),
    "Low": ("#EFE9DC", "#756C5D"),
    "Info": ("#EFE9DC", "#2A251D"),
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

/* Layout rhythm - full-bleed workspace like Sheets/Excel: no side margins. */
html, body { overflow-x: hidden; }
.block-container,
[data-testid="stMainBlockContainer"] {
  max-width: none !important;
  padding-top: 1.25rem !important;
  padding-bottom: 3rem !important;
  padding-left: clamp(14px, 1.6vw, 28px) !important;
  padding-right: clamp(14px, 1.6vw, 28px) !important;
  min-width: 0;
}
[data-testid="stMainBlockContainer"], [data-testid="stMain"] { min-width: 0; }
section[data-testid="stSidebar"] {
  border-right: 1px solid var(--ov-border);
  background: var(--ov-muted-bg);
  min-width: 248px !important;
  max-width: 300px !important;
}
section[data-testid="stSidebar"] > div:first-child { width: 264px !important; }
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
  /* KPI cards stay two-across on phones; they never collapse to plain lines. */
  .ov-kpi-grid { grid-template-columns: repeat(2, minmax(0,1fr)) !important; gap: 11px; }
  .ov-kpi-value { font-size: 1.45rem; }
  .ov-page-title { font-size: 1.6rem !important; }
  .ov-hero { padding: 22px 18px; }
  .ov-hero h2 { font-size: 1.28rem; }
  /* Form/filter column groups stack full-width inside their cards. */
  [data-testid="stHorizontalBlock"] {
    flex-direction: column !important;
    gap: 0.9rem !important;
  }
  [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
    width: 100% !important;
    flex: 1 1 100% !important;
    min-width: 0 !important;
  }
  .ov-chip { max-width: 100%; overflow-wrap: anywhere; }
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

/* Section navigation: native pill buttons (key="page" in dashboard.py).
   Enhancement only - the native pills already look correct without this CSS. */
.st-key-page [data-testid="stButtonGroup"] { width: 100% !important; }
.st-key-page button[aria-checked] {
  min-height: 44px; border-radius: 999px !important; padding: 8px 16px !important;
  font-weight: 600;
}
.st-key-page button[aria-checked="true"] {
  background: var(--ov-accent) !important; border-color: var(--ov-accent) !important; color: #ffffff !important;
}

/* Buttons */
.stButton > button, .stDownloadButton > button, .stFormSubmitButton > button {
  border-radius: 10px; font-weight: 600; border: 1px solid var(--ov-border);
  transition: background .12s ease, border-color .12s ease;
}
.stButton > button[kind="primary"], .stFormSubmitButton > button[kind="primary"] {
  background: var(--ov-accent); border-color: var(--ov-accent);
}
.stButton > button[kind="primary"]:hover, .stFormSubmitButton > button[kind="primary"]:hover {
  background: #9E2F1B; border-color: #9E2F1B;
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
    # Layered on purpose:
    # 1) st.html carries the <style> block in most environments.
    # 2) A tiny same-origin component script injects the same rules into the
    #    parent document head. Streamlit Cloud embeds the app in an iframe and
    #    strips app <style> nodes, which would otherwise cap the workspace at
    #    the centered 736px width on large monitors. Inline card styles in the
    #    component helpers remain the final fallback for card chrome.
    if hasattr(st, "html"):
        st.html(CSS)
    else:
        st.markdown(CSS, unsafe_allow_html=True)
    try:
        import streamlit.components.v1 as components

        inner_css = CSS.split("<style>", 1)[1].rsplit("</style>", 1)[0]
        js_css = (
            inner_css.replace("\\", "\\\\")
            .replace("`", "\\`")
            .replace("${", "\\${}")
        )
        components.html(
            "<script>(function(){try{var d=window.parent.document;"
            "if(!d.getElementById('ov-theme')){var s=d.createElement('style');"
            "s.id='ov-theme';s.textContent=`" + js_css + "`;"
            "d.head.appendChild(s);}}catch(e){}})();</script>",
            height=1,
        )
    except Exception:  # noqa: BLE001 - enhancement only; inline styles still apply
        pass


def page_header(title: str, subtitle: str, chip_text: str, chip_tone: str = "accent") -> None:
    # Inline styles are deliberate: deployed Streamlit may strip injected <style>
    # blocks, but inline card/layout styles survive and keep the design permanent.
    # The chip is plain text only (no status dot), with clear space below the
    # header so nothing touches the cards underneath.
    st.markdown(
        '<div style="display:flex;justify-content:space-between;align-items:flex-start;'
        'gap:16px;flex-wrap:wrap;width:100%;box-sizing:border-box;margin-bottom:20px">'
        '<div style="min-width:0;flex:1 1 320px">'
        f'<h1 style="margin:0;font-family:Georgia,\'Iowan Old Style\',\'Times New Roman\',serif;'
        f'font-size:clamp(1.7rem,3.2vw,2.3rem);font-weight:650;'
        f'letter-spacing:-0.02em;line-height:1.12;color:{INK}">{html_lib.escape(title)}</h1>'
        f'<p style="color:{MUTED};font-size:0.98rem;margin:0.4rem 0 0;overflow-wrap:anywhere">'
        f"{html_lib.escape(subtitle)}</p></div>"
        f'<span style="display:inline-flex;align-items:center;font-size:.8rem;font-weight:600;'
        f'color:{MUTED};background:{SURFACE};border:1px solid {BORDER};padding:6px 12px;'
        f'border-radius:999px;max-width:100%;overflow-wrap:anywhere">'
        f"{html_lib.escape(chip_text)}</span>"
        "</div>",
        unsafe_allow_html=True,
    )


def section_title(text: str) -> None:
    st.markdown(
        '<div style="display:flex;align-items:center;gap:10px;margin:22px 0 12px;width:100%;box-sizing:border-box">'
        f'<span style="width:4px;height:20px;border-radius:3px;background:#C9BFA9;flex:none"></span>'
        f'<span style="font-family:Georgia,\'Iowan Old Style\',\'Times New Roman\',serif;'
        f'font-size:1.12rem;font-weight:650;color:{INK};letter-spacing:-0.01em;'
        f'line-height:1.3">{html_lib.escape(text)}</span></div>',
        unsafe_allow_html=True,
    )


def kpi_row(cards: list[dict]) -> None:
    """Render KPI cards in a self-sizing grid.

    The grid uses auto-fit with a 148px minimum track, so it is four-across on
    desktop, three-across on tablets and two-across on phones (one-across only
    on extremely narrow viewports). All critical styles are inline so the card
    layout survives environments that strip injected <style> blocks.
    """
    card_style = (
        f"background:{SURFACE};border:1px solid {BORDER};border-radius:14px;"
        "padding:16px 16px 14px;box-shadow:0 1px 2px rgba(42,37,29,.05);"
        "min-width:0;overflow-wrap:anywhere;box-sizing:border-box"
    )
    label_style = (
        f"font-size:.8rem;font-weight:600;color:{MUTED};line-height:1.3;"
        "min-height:2.05em;display:flex;align-items:flex-start"
    )
    value_style = (
        f"font-size:clamp(1.35rem,2.4vw,1.72rem);font-weight:650;letter-spacing:-0.03em;"
        f"color:{INK};font-variant-numeric:tabular-nums;line-height:1.08"
    )
    sub_style = f"font-size:.78rem;color:{MUTED};margin-top:7px;line-height:1.4"
    items = []
    for c in cards:
        sub = (
            f'<div style="{sub_style}">{html_lib.escape(str(c["sub"]))}</div>'
            if c.get("sub") else ""
        )
        items.append(
            f'<div class="ov-kpi" style="{card_style}">'
            f'<div class="ov-kpi-label" style="{label_style}">{html_lib.escape(str(c["label"]))}</div>'
            f'<div class="ov-kpi-value" style="{value_style}">{html_lib.escape(str(c["value"]))}</div>'
            f"{sub}</div>"
        )
    st.markdown(
        '<div class="ov-kpi-grid" style="display:grid;'
        "grid-template-columns:repeat(auto-fit,minmax(min(148px,100%),1fr));"
        'gap:14px;width:100%;box-sizing:border-box;margin:6px 0 4px">'
        f'{"".join(items)}</div>',
        unsafe_allow_html=True,
    )


def observation_cards(observations) -> None:
    if observations is None or len(observations) == 0:
        st.info("No thresholds breached under the current configuration.")
        return
    for _, row in observations.iterrows():
        bg, fg = SEVERITY_TINT.get(str(row["severity"]), ("#EFE9DC", MUTED))
        st.markdown(
            f'<div class="ov-obs" style="background:{SURFACE};border:1px solid {BORDER};'
            'border-radius:12px;padding:14px 16px;margin:10px 0;'
            'box-shadow:0 1px 2px rgba(42,37,29,.05);width:100%;box-sizing:border-box;overflow-wrap:anywhere">'
            '<div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:7px">'
            f'<span style="font-size:.7rem;font-weight:700;letter-spacing:.04em;text-transform:uppercase;'
            f'padding:4px 10px;border-radius:999px;background:{bg};color:{fg}">{html_lib.escape(str(row["severity"]))}</span>'
            f'<span style="font-weight:650;font-size:.97rem;color:{INK}">{html_lib.escape(str(row["title"]))}</span>'
            f'<span style="font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:.72rem;'
            f'color:{MUTED};background:{SURFACE_MUTED};border:1px solid {BORDER};padding:2px 7px;'
            f'border-radius:6px">{html_lib.escape(str(row["rule_id"]))}</span>'
            "</div>"
            f'<p style="margin:5px 0;font-size:.885rem;line-height:1.55;color:#3D372C">'
            f'<b>Evidence:</b> {html_lib.escape(str(row["evidence"]))}</p>'
            f'<p style="margin:5px 0;font-size:.885rem;line-height:1.55;color:#3D372C">'
            f'<b>Recommended action:</b> {html_lib.escape(str(row["recommendation"]))}</p>'
            f'<div style="color:{MUTED};font-size:.78rem;margin-top:8px">'
            f'Impacted: {html_lib.escape(str(row["impacted_entities"]))} · '
            f'Source: {html_lib.escape(str(row["source_module"]))}</div>'
            "</div>",
            unsafe_allow_html=True,
        )


def welcome_panel() -> None:
    step_card = (
        f"background:{SURFACE};border:1px solid {BORDER};border-radius:14px;"
        "padding:16px 18px;min-width:0;box-sizing:border-box"
    )

    def step(num: str, title: str, text: str) -> str:
        return (
            f'<div class="ov-step" style="{step_card}">'
            f'<div style="width:26px;height:26px;border-radius:8px;background:{ACCENT};color:#fff;'
            f'font-weight:700;font-size:.85rem;display:flex;align-items:center;justify-content:center;'
            f'margin-bottom:10px">{num}</div>'
            f'<b style="display:block;margin-bottom:4px;font-size:.92rem;color:{INK}">{title}</b>'
            f'<span style="color:{MUTED};font-size:.83rem;line-height:1.5;display:block">{text}</span></div>'
        )

    st.markdown(
        f'<div class="ov-hero" style="border:1px solid {BORDER};border-radius:18px;'
        f'padding:30px 32px;background:#FFFFFF;margin:8px 0 18px;width:100%;box-sizing:border-box">'
        f'<h2 style="margin:0 0 8px;font-family:Georgia,\'Iowan Old Style\',\'Times New Roman\',serif;'
        f'font-size:clamp(1.3rem,2.6vw,1.6rem);letter-spacing:-0.02em;color:{INK}">'
        "Turn a task export into an operations control room</h2>"
        f'<p style="color:{MUTED};font-size:.95rem;line-height:1.6;margin:6px 0">'
        "Upload the task list your team already keeps in Google Sheets, Excel, Asana or Jira. "
        "OpsVeyor maps the columns automatically, calculates SLA, workload and bottlenecks, "
        "and gives you a management report in seconds.</p>"
        '<div class="ov-steps" style="display:grid;'
        "grid-template-columns:repeat(auto-fit,minmax(min(220px,100%),1fr));gap:14px;margin-top:18px\">"
        + step("1", "Export your tasks",
               "Download a CSV or Excel file from your tracker, or start from the OpsVeyor template.")
        + step("2", "Upload and map columns",
               "Drop the file in the sidebar. Common column names are matched automatically.")
        + step("3", "Run the operation",
               "Review the dashboard, alerts, workload and what-if scenarios, then export the report.")
        + "</div></div>",
        unsafe_allow_html=True,
    )
