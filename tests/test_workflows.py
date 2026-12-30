"""Tests for task lifecycle, simulations, reporting and Sheets helpers."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from src.data_processing import DataValidationError, enrich_tasks
from src.reporting import build_artifacts, generate_daily_report, generate_weekly_summary, run_full_reporting
from src.sheets import SheetsConfigurationError, SheetsConfig, frame_from_values, frame_to_values
from src.simulation import (
    run_scenario, simulate_add_capacity, simulate_deadline_change,
    simulate_employee_unavailable, simulate_volume_change,
)
from src.task_management import TaskManager, delayed_workflows, recommend_assignee
from tests.conftest import DEMO_CONFIG


@pytest.fixture
def live(tasks, raw_employees):
    return TaskManager(tasks, raw_employees, DEMO_CONFIG)


# ----------------------------------------------------------- task management
def test_create_task_auto_assign_and_status_transition(live):
    task_id, updated, reason = live.create_task(
        title="Resolve urgent ticket", department="Support",
        task_type="Ticket Resolution", priority="Critical",
        estimated_hours=3.0, auto_assign=True,
    )
    row = updated[updated["task_id"] == task_id].iloc[0]
    assert row["sla_hours"] == 48
    assert row["assignee"] in set(live.employees["name"])
    assert "headroom" in reason or "capacity" in reason
    assert bool(row["is_active"]) is True
    assert bool(row["is_done"]) is False

    done = live.update_status(task_id, "Done", actual_hours=2.5)
    done_row = done[done["task_id"] == task_id].iloc[0]
    assert done_row["status"] == "Done"
    assert done_row["actual_hours"] == 2.5
    assert pd.notna(done_row["completed_date"])
    assert bool(done_row["is_done"]) is True
    assert bool(done_row["is_active"]) is False

    # Reopening clears completion fields.
    reopened = live.update_status(task_id, "In Progress")
    assert pd.isna(reopened[reopened["task_id"] == task_id].iloc[0]["completed_date"])


def test_recommend_assignee_requires_skill(live):
    name, reason = recommend_assignee(
        {"task_type": "Invoice Processing", "estimated_hours": 4.0},
        live.tasks, live.employees, DEMO_CONFIG,
    )
    skills = set(live.employees.loc[live.employees["name"] == name, "skill_set"].iloc[0])
    assert "Invoice Processing" in skills
    assert reason


def test_delayed_workflows_groups_overdue(live):
    df = delayed_workflows(live.tasks)
    assert df["overdue_tasks"].sum() == 14
    assert df["department"].iloc[0] == "Support"


# -------------------------------------------------------------- simulations
def test_volume_increase_creates_capacity_pressure(tasks, raw_employees):
    before_active = int(tasks["is_active"].sum())
    result = simulate_volume_change(tasks, raw_employees, 30.0, DEMO_CONFIG)
    assert result.simulated_kpis["total_tasks"] == before_active + result.extra["added_or_removed_tasks"] + int((~tasks["is_active"]).sum())
    assert result.extra["added_or_removed_tasks"] == 24  # round(79 * 0.30)
    assert result.deltas["overdue_tasks"] >= 0
    assert result.comparison_table()["metric"].tolist()[0] == "total_tasks"


def test_employee_unavailable_reassigns_and_flags_gap(tasks, raw_employees):
    result = simulate_employee_unavailable(tasks, raw_employees, "Ayesha Khan", True, DEMO_CONFIG)
    assert result.extra["absent_active_tasks"] == 15
    assert result.extra["reassigned_tasks"] + result.extra["unassigned_tasks"] == 15
    assert result.extra["unassigned_tasks"] > 0
    assert result.extra["simulated_overloaded_count"] == 0
    assert (result.workload_comparison["name"] == "Ayesha Khan").any()


def test_deadline_shift_changes_overdue_count_exactly(tasks, raw_employees):
    overdue_ids = tasks.loc[tasks["is_overdue"], "task_id"].head(3).tolist()
    result = simulate_deadline_change(tasks, raw_employees, overdue_ids, 10, config=DEMO_CONFIG)
    assert result.deltas["overdue_tasks"] == -3
    assert result.baseline_kpis["sla_compliance_rate_pct"] == result.simulated_kpis["sla_compliance_rate_pct"]


def test_add_capacity_reduces_utilization(tasks, raw_employees):
    result = simulate_add_capacity(tasks, raw_employees, 8.0, employee_name="Ayesha Khan", config=DEMO_CONFIG)
    row = result.workload_comparison.set_index("name").loc["Ayesha Khan"]
    assert row["simulated_utilization_pct"] < row["baseline_utilization_pct"]
    assert result.extra["employees_affected"] == 1


def test_run_scenario_dispatch(tasks, raw_employees):
    result = run_scenario(tasks, raw_employees, {"type": "volume_change", "pct_change": -10}, DEMO_CONFIG)
    assert result.scenario == "volume_change"
    assert isinstance(result.to_dict(), dict)


# ---------------------------------------------------------------- reporting
def test_report_bundle_generated(tmp_path: Path, tasks, raw_employees):
    artifacts = build_artifacts(tasks, raw_employees, DEMO_CONFIG)
    assert set(artifacts) >= {"kpis", "alerts", "observations", "workload"}
    daily = generate_daily_report(tasks, raw_employees, DEMO_CONFIG)
    weekly = generate_weekly_summary(tasks, raw_employees, DEMO_CONFIG)
    assert "Automated Management Observations" in daily
    assert "Department Bottleneck Ranking" in weekly
    paths = run_full_reporting(tasks, raw_employees, tmp_path, DEMO_CONFIG)
    assert paths["pdf"].read_bytes().startswith(b"%PDF")
    assert paths["excel"].exists()
    assert (paths["json"]).exists()
    assert len(paths["charts"]) == 3
    assert all(p.exists() and p.stat().st_size > 0 for p in paths["csv"])


# ------------------------------------------------------------------- sheets
def test_sheet_value_conversion():
    df = pd.DataFrame([{"a": 1, "b": None}, {"a": 2, "b": "x"}])
    values = frame_to_values(df)
    assert values[0] == ["a", "b"]
    back = frame_from_values(values)
    assert list(back.columns) == ["a", "b"]
    assert len(back) == 2


def test_sheets_config_requires_environment(monkeypatch):
    monkeypatch.delenv("OPSPILOT_SPREADSHEET_ID", raising=False)
    monkeypatch.delenv("GOOGLE_APPLICATION_CREDENTIALS", raising=False)
    monkeypatch.delenv("OPSPILOT_SERVICE_ACCOUNT_JSON", raising=False)
    with pytest.raises(SheetsConfigurationError):
        SheetsConfig.from_env()
