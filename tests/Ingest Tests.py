"""Tests for flexible CSV/Excel export ingestion and roster derivation."""

from __future__ import annotations

import pandas as pd

from src.ingest import (
    build_canonical_tasks,
    employees_from_tasks,
    suggest_mapping,
    template_csv,
)

AS_OF = pd.Timestamp("2026-12-30")


def _asana_style_export() -> pd.DataFrame:
    return pd.DataFrame([
        {
            "Task ID": "AS-1", "Task name": "Fix login bug", "Assignee": "Sara",
            "Status": "In Progress", "Priority": "High", "Due date": "2027-01-05",
            "Created At": "2026-12-20", "Department": "Engineering",
            "Issue Type": "Bug", "Estimate (h)": "6",
        },
        {
            "Task ID": "AS-2", "Task name": "Onboard Gulf Logistics", "Assignee": "Omar",
            "Status": "Done", "Priority": "Medium", "Due date": "2026-12-28",
            "Created At": "2026-12-10", "Completed At": "2026-12-27",
            "Department": "Support", "Issue Type": "Onboarding", "Estimate (h)": "4",
        },
        {
            "Task ID": "AS-3", "Task name": "Draft proposal", "Assignee": "Sara",
            "Status": "Open", "Priority": "Urgent", "Due date": "2026-12-29",
            "Created At": "2026-12-29", "Department": "Sales",
            "Issue Type": "Proposal", "Estimate (h)": "2",
        },
    ])


def test_suggest_mapping_matches_common_export_headers():
    mapping = suggest_mapping(["Task name", "Assignee", "Due date", "Status", "Priority", "Issue Type"])
    assert mapping["title"] == "Task name"
    assert mapping["assignee"] == "Assignee"
    assert mapping["due_date"] == "Due date"
    assert mapping["status"] == "Status"
    assert mapping["priority"] == "Priority"
    assert mapping["task_type"] == "Issue Type"


def test_canonical_build_normalises_values_and_passes_validation():
    raw = _asana_style_export()
    mapping = suggest_mapping(list(raw.columns))
    tasks = build_canonical_tasks(raw, mapping, AS_OF)
    assert len(tasks) == 3
    by_id = tasks.set_index("task_id")
    assert by_id.loc["AS-1", "priority"] == "High"
    assert by_id.loc["AS-3", "priority"] == "Critical"   # Urgent -> Critical
    assert by_id.loc["AS-3", "status"] == "Backlog"      # Open -> Backlog
    assert by_id.loc["AS-2", "status"] == "Done"
    assert pd.notna(by_id.loc["AS-2", "completed_date"])
    # Missing SLA hours are filled from the priority default.
    assert by_id.loc["AS-1", "sla_hours"] > 0


def test_employees_are_derived_from_assignees():
    raw = _asana_style_export()
    tasks = build_canonical_tasks(raw, suggest_mapping(list(raw.columns)), AS_OF)
    roster = employees_from_tasks(tasks)
    names = set(roster["name"])
    assert {"Sara", "Omar"} <= names
    sara = roster.set_index("name").loc["Sara"]
    assert sara["department"] == "Engineering"
    assert sara["capacity_hours_per_week"] == 40
    assert "Bug" in sara["skills"]


def test_blank_completed_dates_do_not_turn_active_tasks_done():
    # CSV exports represent empty cells as NaN; NaN must be treated as blank.
    import numpy as np
    frame = pd.DataFrame([
        {"task_id": "X-1", "title": "Open task", "project": "P", "department": "Support",
         "task_type": "Ticket", "assignee": "Sara", "priority": "High", "status": "In Progress",
         "created_date": "2026-12-20", "started_date": "2026-12-20", "due_date": "2027-01-02",
         "sla_hours": 72, "estimated_hours": 4, "actual_hours": np.nan,
         "completed_date": np.nan, "blocker": np.nan},
        {"task_id": "X-2", "title": "Closed task", "project": "P", "department": "Support",
         "task_type": "Ticket", "assignee": "Omar", "priority": "Low", "status": "Done",
         "created_date": "2026-12-01", "started_date": "2026-12-01", "due_date": "2026-12-05",
         "sla_hours": 96, "estimated_hours": 3, "actual_hours": 3,
         "completed_date": "2026-12-04", "blocker": np.nan},
    ])
    mapping = {c: c for c in frame.columns}
    tasks = build_canonical_tasks(frame, mapping, AS_OF)
    by_id = tasks.set_index("task_id")
    assert by_id.loc["X-1", "status"] == "In Progress"
    assert pd.isna(by_id.loc["X-1", "completed_date"])
    assert by_id.loc["X-2", "status"] == "Done"
    assert pd.notna(by_id.loc["X-2", "completed_date"])


def test_template_contains_every_canonical_column():
    csv_text = template_csv()
    header = csv_text.splitlines()[0].split(",")
    from src.data import TASK_COLUMNS
    for col in TASK_COLUMNS:
        assert col in header
