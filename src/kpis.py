"""Operations Dashboard KPIs and the explainable Operational Efficiency Index.

All formulas are documented in docs/Metrics Dictionary.md. Every percentage is rounded to
one decimal place for display but computed from unrounded quantities.
"""

from __future__ import annotations

import pandas as pd

from src.config import Config, DEFAULT_CONFIG
from src.workforce import compute_workload, workload_summary


def compute_kpis(
    tasks: pd.DataFrame,
    employees: pd.DataFrame | None = None,
    config: Config = DEFAULT_CONFIG,
) -> dict:
    """Return the complete headline KPI dictionary for the operations dashboard."""
    total = int(len(tasks))
    done_mask = tasks["is_done"]
    active_mask = tasks["is_active"]
    completed = int(done_mask.sum())
    active = int(active_mask.sum())
    overdue = int(tasks["is_overdue"].sum())
    due_soon = int(tasks["is_due_soon"].sum())
    blocked = int(tasks["is_blocked"].sum())

    completion_rate = completed / total * 100 if total else 0.0
    sla_compliance_rate = float(tasks["sla_compliant"].mean() * 100) if total else 0.0
    on_time_delivery_rate = float(tasks.loc[done_mask, "on_time_delivery"].mean() * 100) if completed else 0.0
    avg_cycle_time = float(tasks.loc[done_mask, "cycle_time_days"].mean()) if completed else 0.0
    throughput = int(tasks["completed_in_window"].sum())
    avg_wip_age = float(tasks.loc[active_mask, "age_days"].mean()) if active else 0.0
    overdue_rate = overdue / active * 100 if active else 0.0

    capacity_health = 100.0
    if employees is not None:
        workload = compute_workload(tasks, employees, config)
        capacity_health = workload_summary(workload, config)["capacity_health_score"]

    efficiency = (
        config.w_completion * completion_rate
        + config.w_sla * sla_compliance_rate
        + config.w_on_time * on_time_delivery_rate
        + config.w_capacity * capacity_health
    )

    return {
        "as_of": config.as_of.isoformat(),
        "total_tasks": total,
        "completed_tasks": completed,
        "active_tasks": active,
        "overdue_tasks": overdue,
        "due_soon_tasks": due_soon,
        "blocked_tasks": blocked,
        "completion_rate_pct": round(completion_rate, 1),
        "sla_compliance_rate_pct": round(sla_compliance_rate, 1),
        "on_time_delivery_rate_pct": round(on_time_delivery_rate, 1),
        "avg_cycle_time_days": round(avg_cycle_time, 1),
        "throughput_last_7_days": throughput,
        "avg_wip_age_days": round(avg_wip_age, 1),
        "overdue_rate_of_active_pct": round(overdue_rate, 1),
        "capacity_health_score": round(capacity_health, 1),
        "operational_efficiency_index": round(efficiency, 1),
        "active_projects": int(tasks.loc[active_mask, "project"].nunique()),
        "departments": int(tasks["department"].nunique()),
    }


def department_performance(tasks: pd.DataFrame) -> pd.DataFrame:
    """Per-department execution and SLA metrics."""
    rows = []
    for dept, group in tasks.groupby("department", sort=True):
        active = group[group["is_active"]]
        done = group[group["is_done"]]
        rows.append({
            "department": dept,
            "total_tasks": len(group),
            "completed_tasks": len(done),
            "active_tasks": len(active),
            "overdue_tasks": int(group["is_overdue"].sum()),
            "overdue_rate_pct": round(len(group[group["is_overdue"]]) / len(active) * 100, 1) if len(active) else 0.0,
            "sla_breach_rate_pct": round(float(group["sla_breached"].mean() * 100), 1),
            "completion_rate_pct": round(len(done) / len(group) * 100, 1),
            "avg_cycle_time_days": round(float(done["cycle_time_days"].mean()), 1) if len(done) else 0.0,
            "avg_queue_days": round(float(group["queue_days"].dropna().mean()), 1) if group["queue_days"].notna().any() else 0.0,
            "active_hours": round(float(active["estimated_hours"].sum()), 1),
        })
    return pd.DataFrame(rows).sort_values("avg_cycle_time_days", ascending=False).reset_index(drop=True)
