"""SLA clock evaluation, deadline monitoring and escalation alerts.

Two distinct commitments are tracked:
  1. SLA target (hours from creation, column ``sla_hours``).
  2. Customer deadline (calendar date, column ``due_date``).

An escalation level combines deadline lateness with SLA delay percentage so a
Critical task breached by 100% surfaces above a Low task one day late.
"""

from __future__ import annotations

import pandas as pd

from src.config import Config, DEFAULT_CONFIG


def escalation_level(row: pd.Series, config: Config) -> tuple[int, str]:
    """Return (level 0-3, label) for a single active task."""
    if not row["is_active"]:
        return 0, "Closed"
    overdue_days = int(row["overdue_days"])
    delay_pct = float(row["sla_delay_pct"])
    critical = row["priority"] == "Critical"

    if overdue_days >= 4 or delay_pct >= 100:
        return 3, "Executive Escalation"
    if overdue_days >= 2 or delay_pct >= 50 or (critical and overdue_days >= 1):
        return 2, "Manager Escalation"
    if overdue_days >= 1 or delay_pct > 0:
        return 1, "Owner Reminder"
    if row["is_due_soon"]:
        return 0, "Watch"
    return 0, "On Track"


def generate_alerts(tasks: pd.DataFrame, config: Config = DEFAULT_CONFIG) -> pd.DataFrame:
    """Build the actionable alert queue for overdue and approaching-deadline work."""
    flagged = tasks[tasks["is_active"] & (tasks["is_overdue"] | tasks["is_due_soon"] | tasks["is_blocked"])].copy()
    rows = []
    for _, task in flagged.iterrows():
        level, label = escalation_level(task, config)
        if task["is_overdue"]:
            alert_type = "Deadline Breach"
            message = (
                f"{task['task_id']} is {int(task['overdue_days'])} day(s) overdue "
                f"and {task['sla_delay_pct']:g}% beyond its {task['sla_hours']:g}h SLA."
            )
            action = f"Escalate to {task['department']} manager; reassign or re-baseline the deadline."
        elif task["is_blocked"]:
            alert_type = "Blocked Work"
            message = f"{task['task_id']} is blocked: {task['blocker']}"
            action = "Resolve dependency or escalate the blocker to its owner today."
        else:
            alert_type = "Approaching Deadline"
            message = f"{task['task_id']} is due in {int(task['days_to_due'])} day(s) ({task['sla_hours']:g}h SLA)."
            action = "Confirm progress with the owner and protect remaining focus time."

        rows.append({
            "task_id": task["task_id"],
            "title": task["title"],
            "assignee": task["assignee"],
            "department": task["department"],
            "priority": task["priority"],
            "status": task["status"],
            "days_to_due": int(task["days_to_due"]),
            "sla_delay_pct": float(task["sla_delay_pct"]),
            "alert_type": alert_type,
            "escalation_level": level,
            "escalation_label": label,
            "message": message,
            "recommended_action": action,
        })
    if not rows:
        return pd.DataFrame(columns=[
            "task_id", "title", "assignee", "department", "priority", "status",
            "days_to_due", "sla_delay_pct", "alert_type", "escalation_level",
            "escalation_label", "message", "recommended_action",
        ])
    df = pd.DataFrame(rows)
    return df.sort_values(["escalation_level", "priority", "days_to_due", "task_id"],
                          ascending=[False, False, True, True]).reset_index(drop=True)


def sla_summary(tasks: pd.DataFrame) -> dict:
    """Headline SLA compliance statistics."""
    breached = tasks[tasks["sla_breached"]]
    return {
        "total_evaluated": int(len(tasks)),
        "sla_breached_count": int(len(breached)),
        "sla_compliant_count": int(len(tasks) - len(breached)),
        "sla_compliance_rate_pct": round(float(tasks["sla_compliant"].mean() * 100), 1) if len(tasks) else 0.0,
        "breached_active_count": int((breached["is_active"]).sum()),
        "breached_completed_count": int((breached["is_done"]).sum()),
        "avg_delay_pct_of_breached": round(float(breached["sla_delay_pct"].mean()), 1) if len(breached) else 0.0,
        "max_delay_pct": round(float(tasks["sla_delay_pct"].max()), 1) if len(tasks) else 0.0,
        "level3_escalations": int((tasks["is_active"] & (tasks["sla_delay_pct"] >= 100)).sum()),
    }
