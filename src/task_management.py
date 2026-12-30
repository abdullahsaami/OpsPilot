"""Task lifecycle operations and intelligent assignment.

The manager operates on immutable DataFrames: every mutation returns a new,
re-enriched frame so derived flags stay consistent and changes are auditable.
"""

from __future__ import annotations

from datetime import date, timedelta

import pandas as pd

from src.config import (
    Config, DEFAULT_CONFIG, PRIORITY_SLA_HOURS,
    VALID_PRIORITIES, VALID_STATUSES,
)
from src.data_processing import DataValidationError, TASK_COLUMNS, enrich_tasks, parse_date
from src.workforce import compute_workload


def recommend_assignee(
    task: pd.Series | dict,
    tasks: pd.DataFrame,
    employees: pd.DataFrame,
    config: Config = DEFAULT_CONFIG,
) -> tuple[str, str]:
    """Pick the best qualified person with capacity for a task.

    Eligibility: active employee with the required ``task_type`` skill and
    headroom for ``estimated_hours``. Among eligible staff, minimize projected
    utilization distance from the 85% target (ties broken by name). If nobody
    has headroom, fall back to the least-loaded skilled employee and flag the
    capacity gap in the reason.
    """
    required_skill = task["task_type"]
    hours = float(task["estimated_hours"])
    workload = compute_workload(tasks, employees, config)
    skilled = workload[workload["skill_set"].map(lambda s: required_skill in s)].copy()
    if skilled.empty:
        raise DataValidationError(f"No active employee has skill '{required_skill}'")

    skilled["projected_util"] = (
        (skilled["active_hours"] + hours) / skilled["capacity_hours_per_week"] * 100
    )
    feasible = skilled[skilled["headroom_hours"] + 1e-9 >= hours]
    pool = feasible if not feasible.empty else skilled
    pool = pool.assign(
        score=(pool["projected_util"] - config.target_utilization_pct).abs()
    ).sort_values(["score", "utilization_pct", "name"])
    best = pool.iloc[0]
    name = best["name"]
    if feasible.empty:
        reason = (
            f"{name} is the least-loaded skilled employee ({best['utilization_pct']:g}% utilized), "
            f"but needs {hours:g}h more capacity for {required_skill}."
        )
    else:
        reason = (
            f"{name} has skill '{required_skill}' and {best['headroom_hours']:g}h headroom; "
            f"projected utilization {best['projected_util']:.1f}% (target {config.target_utilization_pct:g}%)."
        )
    return name, reason


class TaskManager:
    """Create, assign and progress tasks while preserving data integrity."""

    def __init__(
        self,
        tasks: pd.DataFrame,
        employees: pd.DataFrame,
        config: Config = DEFAULT_CONFIG,
    ):
        self.employees = employees
        self.config = config
        self.tasks = enrich_tasks(tasks, employees, config)

    def _finalize(self, raw: pd.DataFrame) -> pd.DataFrame:
        self.tasks = enrich_tasks(raw[TASK_COLUMNS], self.employees, self.config)
        return self.tasks

    def create_task(
        self,
        title: str,
        department: str,
        task_type: str,
        priority: str,
        created_date: date | str | None = None,
        due_date: date | str | None = None,
        sla_hours: float | None = None,
        estimated_hours: float = 4.0,
        assignee: str | None = None,
        project: str = "General Operations",
        status: str = "Backlog",
        auto_assign: bool = False,
    ) -> tuple[str, pd.DataFrame, str]:
        """Add a task with automatic SLA/deadline defaults and optional smart assignment."""
        if priority not in VALID_PRIORITIES:
            raise DataValidationError(f"Invalid priority '{priority}'")
        if status not in VALID_STATUSES:
            raise DataValidationError(f"Invalid status '{status}'")
        created = parse_date(created_date or self.config.as_of)
        sla = float(sla_hours if sla_hours is not None else PRIORITY_SLA_HOURS[priority])
        due = parse_date(due_date) if due_date is not None else created + timedelta(days=max(1, round(sla / 24)))

        new_task = {
            "task_id": f"T-{self.tasks['task_id'].str.replace('T-', '', regex=False).astype(int).max() + 1}",
            "title": title,
            "project": project,
            "department": department,
            "task_type": task_type,
            "assignee": assignee or "",
            "priority": priority,
            "status": status,
            "created_date": created,
            "started_date": created if status not in ("Backlog", "Done") else None,
            "due_date": due,
            "sla_hours": sla,
            "estimated_hours": float(estimated_hours),
            "actual_hours": None,
            "completed_date": None,
            "blocker": "",
        }
        reason = "Assigned explicitly."
        if auto_assign and not assignee:
            new_task["assignee"], reason = recommend_assignee(new_task, self.tasks, self.employees, self.config)
        if not new_task["assignee"]:
            raise DataValidationError("Provide an assignee or set auto_assign=True")

        updated = pd.concat([self.tasks[TASK_COLUMNS], pd.DataFrame([new_task])[TASK_COLUMNS]],
                            ignore_index=True)
        return new_task["task_id"], self._finalize(updated), reason

    def update_status(
        self,
        task_id: str,
        new_status: str,
        actual_hours: float | None = None,
        completed_date: date | str | None = None,
    ) -> pd.DataFrame:
        """Transition a task's status and maintain completion timestamps."""
        if new_status not in VALID_STATUSES:
            raise DataValidationError(f"Invalid status '{new_status}'")
        if task_id not in set(self.tasks["task_id"]):
            raise DataValidationError(f"Unknown task_id '{task_id}'")
        raw = self.tasks[TASK_COLUMNS].copy()
        idx = raw.index[raw["task_id"] == task_id][0]
        raw.at[idx, "status"] = new_status
        if new_status == "Done":
            raw.at[idx, "completed_date"] = parse_date(completed_date or self.config.as_of)
            if actual_hours is not None:
                raw.at[idx, "actual_hours"] = float(actual_hours)
            elif pd.isna(raw.at[idx, "actual_hours"]):
                raw.at[idx, "actual_hours"] = float(raw.at[idx, "estimated_hours"])
            raw.at[idx, "blocker"] = ""
        else:
            raw.at[idx, "completed_date"] = None
            if new_status != "Backlog" and pd.isna(raw.at[idx, "started_date"]):
                raw.at[idx, "started_date"] = parse_date(self.config.as_of)
        return self._finalize(raw)

    def assign_task(self, task_id: str, assignee: str) -> pd.DataFrame:
        if assignee not in set(self.employees.loc[self.employees["active"], "name"]):
            raise DataValidationError(f"Unknown or inactive employee '{assignee}'")
        raw = self.tasks[TASK_COLUMNS].copy()
        if task_id not in set(raw["task_id"]):
            raise DataValidationError(f"Unknown task_id '{task_id}'")
        raw.loc[raw["task_id"] == task_id, "assignee"] = assignee
        return self._finalize(raw)


def delayed_workflows(tasks: pd.DataFrame) -> pd.DataFrame:
    """Group overdue work by department / task type to expose delayed workflows."""
    overdue = tasks[tasks["is_overdue"]]
    if overdue.empty:
        return pd.DataFrame(columns=[
            "department", "task_type", "overdue_tasks", "overdue_hours_total",
            "avg_overdue_days", "max_overdue_days", "critical_overdue",
        ])
    rows = []
    for (dept, task_type), group in overdue.groupby(["department", "task_type"]):
        rows.append({
            "department": dept,
            "task_type": task_type,
            "overdue_tasks": len(group),
            "overdue_hours_total": round(float(group["estimated_hours"].sum()), 1),
            "avg_overdue_days": round(float(group["overdue_days"].mean()), 1),
            "max_overdue_days": int(group["overdue_days"].max()),
            "critical_overdue": int((group["priority"] == "Critical").sum()),
        })
    return pd.DataFrame(rows).sort_values(["overdue_tasks", "avg_overdue_days"],
                                          ascending=False).reset_index(drop=True)
