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


def test_task_edit_merge_assigns_ids_and_preserves_hidden_rows():
    from src.dashboard import _merge_task_edits

    base_row = {
        "task_id": "T-1", "title": "Old title", "project": "P", "department": "Support",
        "task_type": "Ticket", "assignee": "Saami", "priority": "High", "status": "In Progress",
        "created_date": "2026-12-20", "started_date": "2026-12-20", "due_date": "2027-01-02",
        "sla_hours": 72, "estimated_hours": 4, "actual_hours": "", "completed_date": "", "blocker": "",
    }
    hidden_row = dict(base_row, task_id="T-2", title="Hidden by filter")
    base = pd.DataFrame([base_row, hidden_row])

    edited_row = dict(base_row, title="New title")
    added_row = dict(base_row, task_id="", title="Brand new task")
    edited = pd.DataFrame([edited_row, added_row])

    merged = _merge_task_edits(base, edited, drop_missing=False)
    by_title = set(merged["title"])
    assert "New title" in by_title
    assert "Hidden by filter" in by_title  # filtered-out rows are never deleted
    assert "Brand new task" in by_title
    assert merged["task_id"].is_unique

    pruned = _merge_task_edits(base, edited, drop_missing=True)
    assert "Hidden by filter" not in set(pruned["title"])


def test_dashboard_uses_persisted_button_navigation_and_card_containers():
    source = (ROOT / "src" / "dashboard.py").read_text(encoding="utf-8")
    assert "st.pills(" in source
    assert 'key="page"' in source
    assert 'bind="query-params"' in source
    assert "st.tabs(" not in source
    assert "st.container(border=True)" in source
    assert "_card_table(" in source
    assert "_card_chart(" in source
