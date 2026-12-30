"""Unit tests for data validation, KPI formulas, workforce and SLA rules."""

from __future__ import annotations

from datetime import date

import pandas as pd
import pytest

from src.bottleneck_detection import detect_department_bottlenecks, detect_task_type_delays, flow_efficiency
from src.config import Config
from src.data_processing import DataValidationError, enrich_tasks, validate_tasks
from src.intelligence import generate_observations
from src.kpis import compute_kpis
from src.sla_monitoring import escalation_level, generate_alerts, sla_summary
from src.workforce import compute_workload, recommend_redistribution, workload_summary
from tests.conftest import DEMO_CONFIG, DEMO_AS_OF

COLUMNS = [
    "task_id", "title", "project", "department", "task_type", "assignee",
    "priority", "status", "created_date", "started_date", "due_date",
    "sla_hours", "estimated_hours", "actual_hours", "completed_date", "blocker",
]
EMP_COLUMNS = [
    "employee_id", "name", "department", "role",
    "capacity_hours_per_week", "skills", "active",
]


def make_task(**kwargs) -> dict:
    row = {col: "" for col in COLUMNS}
    row.update({
        "task_id": "T-1", "title": "Test task", "project": "P", "department": "Support",
        "task_type": "Ticket Resolution", "assignee": "Alice", "priority": "High",
        "status": "In Progress", "created_date": "2026-12-28", "due_date": "2026-12-30",
        "sla_hours": 48, "estimated_hours": 4,
    })
    row.update(kwargs)
    return row


def make_employee(**kwargs) -> dict:
    row = {
        "employee_id": "E-1", "name": "Alice", "department": "Support", "role": "Specialist",
        "capacity_hours_per_week": 40, "skills": "Ticket Resolution", "active": "True",
    }
    row.update(kwargs)
    return row


def frame(rows: list[dict]) -> pd.DataFrame:
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- validation
def test_validation_rejects_duplicate_ids_and_bad_status():
    df = frame([make_task(), make_task()])
    with pytest.raises(DataValidationError, match="Duplicate task_id"):
        validate_tasks(df)
    df = frame([make_task(status="Unknown")])
    with pytest.raises(DataValidationError, match="Invalid status"):
        validate_tasks(df)


def test_validation_requires_completion_date_when_done():
    with pytest.raises(DataValidationError, match="missing completed_date"):
        validate_tasks(frame([make_task(status="Done")]))


def test_enrich_flags_are_mathematically_consistent():
    tasks = validate_tasks(frame([
        make_task(task_id="T-1", status="In Progress", created_date="2026-12-28",
                  due_date="2026-12-29", sla_hours=48),                # 1d overdue, 0% SLA breach
        make_task(task_id="T-2", status="Backlog", created_date="2026-12-29",
                  due_date="2026-12-31", sla_hours=24),                # due soon, 24h elapsed = 0% breach
        make_task(task_id="T-3", status="Done", created_date="2026-12-25",
                  due_date="2026-12-30", completed_date="2026-12-29",
                  actual_hours=4, sla_hours=48),                       # 4d cycle = 96h > 48h SLA (100% delay)
    ]))
    df = enrich_tasks(tasks, config=DEMO_CONFIG)
    by_id = df.set_index("task_id")
    assert bool(by_id.loc["T-1", "is_overdue"]) is True
    assert int(by_id.loc["T-1", "overdue_days"]) == 1
    assert bool(by_id.loc["T-1", "is_due_soon"]) is False
    assert bool(by_id.loc["T-1", "sla_breached"]) is False
    assert bool(by_id.loc["T-2", "is_due_soon"]) is True
    assert bool(by_id.loc["T-2", "sla_breached"]) is False
    assert bool(by_id.loc["T-3", "is_done"]) is True
    assert float(by_id.loc["T-3", "cycle_time_days"]) == 4.0
    assert float(by_id.loc["T-3", "sla_delay_pct"]) == 100.0
    assert bool(by_id.loc["T-3", "on_time_delivery"]) is True


# ----------------------------------------------------------------------- KPI
def test_kpis_exact_on_hand_built_dataset():
    tasks = enrich_tasks(validate_tasks(frame([
        make_task(task_id="T-1", status="Done", created_date="2026-12-28",
                  due_date="2026-12-30", completed_date="2026-12-29", actual_hours=4, sla_hours=48),
        make_task(task_id="T-2", status="Done", created_date="2026-12-20",
                  due_date="2026-12-25", completed_date="2026-12-29", actual_hours=4, sla_hours=48),
        make_task(task_id="T-3", status="In Progress", created_date="2026-12-28",
                  due_date="2026-12-29", sla_hours=48),
    ])), config=DEMO_CONFIG)
    employees = None
    kpis = compute_kpis(tasks, employees, DEMO_CONFIG)
    assert kpis["total_tasks"] == 3
    assert kpis["completed_tasks"] == 2
    assert kpis["active_tasks"] == 1
    assert kpis["overdue_tasks"] == 1
    assert kpis["completion_rate_pct"] == 66.7
    assert kpis["sla_compliance_rate_pct"] == 66.7  # T-2 breached 9d*24=216h vs 48h
    assert kpis["on_time_delivery_rate_pct"] == 50.0  # only T-1 on time
    expected = 0.35 * 66.6667 + 0.30 * 66.6667 + 0.20 * 50.0 + 0.15 * 100.0
    assert kpis["operational_efficiency_index"] == round(expected, 1)


def test_demo_dataset_matches_designed_pathologies(raw_tasks, raw_employees):
    tasks = enrich_tasks(raw_tasks, raw_employees, DEMO_CONFIG)
    kpis = compute_kpis(tasks, raw_employees, DEMO_CONFIG)
    assert kpis["total_tasks"] == 189
    assert kpis["completed_tasks"] == 110
    assert kpis["overdue_tasks"] == 14
    depts = detect_department_bottlenecks(tasks, DEMO_CONFIG)
    assert depts.iloc[0]["department"] == "Support"
    assert bool(depts.iloc[0]["is_bottleneck"]) is True
    workload = compute_workload(tasks, raw_employees, DEMO_CONFIG)
    assert int((workload["load_status"] == "Overloaded").sum()) == 1
    assert int((workload["load_status"] == "Underutilized").sum()) == 1
    assert workload.iloc[0]["name"] == "Ayesha Khan"


# ----------------------------------------------------------------- workforce
def test_workload_utilization_and_redistribution_constraints(raw_tasks, raw_employees):
    tasks = enrich_tasks(raw_tasks, raw_employees, DEMO_CONFIG)
    workload = compute_workload(tasks, raw_employees, DEMO_CONFIG)
    summary = workload_summary(workload, DEMO_CONFIG)
    assert summary["employee_count"] == 20
    assert summary["overloaded_count"] == 1
    assert summary["underutilized_count"] == 1
    moves = recommend_redistribution(tasks, raw_employees, workload, DEMO_CONFIG)
    assert len(moves) >= 3
    for m in moves:
        assert m["skill_match"] is True
        assert m["from_employee"] == "Ayesha Khan"
        assert m["to_employee"] != m["from_employee"]
        assert m["to_util_after_pct"] <= 100.0
        assert m["from_util_after_pct"] < m["from_util_before_pct"]


# ----------------------------------------------------------------------- SLA
def test_escalation_levels_and_alert_queue(raw_tasks, raw_employees):
    tasks = enrich_tasks(raw_tasks, raw_employees, DEMO_CONFIG)
    alerts = generate_alerts(tasks, DEMO_CONFIG)
    assert len(alerts) >= 14
    assert alerts["escalation_level"].max() == 3
    assert set(alerts["alert_type"]).issubset({"Deadline Breach", "Approaching Deadline", "Blocked Work"})
    # Escalation levels are monotonically sorted descending.
    assert list(alerts["escalation_level"]) == sorted(alerts["escalation_level"], reverse=True)
    assert sla_summary(tasks)["sla_breached_count"] == int(tasks["sla_breached"].sum())


def test_escalation_level_thresholds():
    row = pd.Series({"is_active": True, "overdue_days": 5, "sla_delay_pct": 0.0,
                     "priority": "Low", "is_due_soon": False})
    assert escalation_level(row, DEMO_CONFIG) == (3, "Executive Escalation")


# ---------------------------------------------------------------- bottleneck
def test_bottleneck_score_formula():
    tasks = enrich_tasks(validate_tasks(frame([
        make_task(task_id="T-1", status="Done", department="A", created_date="2026-12-25",
                  due_date="2026-12-31", completed_date="2026-12-30", actual_hours=4, sla_hours=120),
        make_task(task_id="T-2", status="In Progress", department="B", created_date="2026-12-29",
                  due_date="2026-12-31", sla_hours=120),
    ])), config=DEMO_CONFIG)
    depts = detect_department_bottlenecks(tasks, DEMO_CONFIG).set_index("department")
    # Dept A: cycle 5d -> 100 component, 0% overdue, 0% SLA breach => 35
    assert depts.loc["A", "bottleneck_score"] == 35.0
    # Dept B: cycle 0, 0% overdue (not overdue), 0% SLA breach => 0
    assert depts.loc["B", "bottleneck_score"] == 0.0
    assert flow_efficiency(tasks)["avg_cycle_time_days"] == 5.0
    assert not detect_task_type_delays(tasks).empty


# ------------------------------------------------------------- intelligence
def test_operational_intelligence_rules_fire(raw_tasks, raw_employees):
    tasks = enrich_tasks(raw_tasks, raw_employees, DEMO_CONFIG)
    obs = generate_observations(tasks, raw_employees, DEMO_CONFIG)
    ids = set(obs["rule_id"])
    assert {"OBS-01", "OBS-02", "OBS-03", "OBS-04", "OBS-05"}.issubset(ids)
    assert {"Critical", "High", "Medium", "Action", "Low", "Info"}.issuperset(set(obs["severity"]))
