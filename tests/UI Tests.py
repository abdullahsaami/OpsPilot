"""Regression tests for the permanent card layout and section navigation.

Deployed Streamlit can strip injected <style> blocks, so cards must carry
critical styling inline and tables/charts must use native bordered containers.
Navigation must be button-based and bound to the URL so refresh preserves it.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

import src.ui_theme as ui_theme

ROOT = Path(__file__).resolve().parent.parent


def _capture(monkeypatch):
    calls: list[str] = []

    def fake_markdown(body, *args, **kwargs):
        calls.append(str(body))

    monkeypatch.setattr(ui_theme.st, "markdown", fake_markdown)
    return calls


def test_kpi_cards_carry_inline_responsive_grid(monkeypatch):
    calls = _capture(monkeypatch)
    ui_theme.kpi_row([
        {"label": "Total tasks", "value": 189, "sub": "79 active"},
        {"label": "SLA compliance", "value": "63.0%"},
    ])
    html = "".join(calls)
    assert "repeat(auto-fit,minmax(min(148px,100%),1fr))" in html
    assert "border:1px solid #E5DECF" in html
    assert "border-radius:14px" in html
    assert "background:#FFFFFF" in html
    assert "Total tasks" in html and "SLA compliance" in html


def test_observation_cards_carry_inline_card_styles(monkeypatch):
    calls = _capture(monkeypatch)
    frame = pd.DataFrame([{
        "severity": "Critical", "title": "Deadline intervention", "rule_id": "OBS-03",
        "evidence": "14 overdue tasks", "recommendation": "Notify owners today",
        "impacted_entities": "Support", "source_module": "sla",
    }])
    ui_theme.observation_cards(frame)
    html = "".join(calls)
    assert "border:1px solid #E5DECF" in html
    assert "border-radius:12px" in html
    assert "Critical" in html and "OBS-03" in html


def test_dashboard_uses_persisted_button_navigation_and_card_containers():
    source = (ROOT / "src" / "dashboard.py").read_text(encoding="utf-8")
    assert "st.pills(" in source
    assert 'key="page"' in source
    assert 'bind="query-params"' in source
    assert "st.tabs(" not in source
    assert "st.container(border=True)" in source
    assert "_card_table(" in source
    assert "_card_chart(" in source
