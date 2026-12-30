"""Department and task-type bottleneck detection with process suggestions.

Bottleneck score (0-100, higher = worse) is an intentionally simple weighted
composite of three normalized signals::

    cycle_component  = min(100, avg_cycle_time_days / target_cycle_days * 100)
    overdue_component = min(100, overdue_rate_of_active_pct)
    sla_component    = min(100, sla_breach_rate_pct)
    score = 0.35 * cycle + 0.35 * overdue + 0.30 * sla

Each signal is visible in the output so a manager can audit the ranking.
"""

from __future__ import annotations

import pandas as pd

from src.config import Config, DEFAULT_CONFIG
from src.kpis import department_performance


def detect_department_bottlenecks(tasks: pd.DataFrame, config: Config = DEFAULT_CONFIG) -> pd.DataFrame:
    """Rank departments by bottleneck score and attach improvement suggestions."""
    df = department_performance(tasks)
    df["cycle_component"] = (df["avg_cycle_time_days"] / config.target_cycle_days * 100).clip(0, 100).round(1)
    df["overdue_component"] = df["overdue_rate_pct"].clip(0, 100)
    df["sla_component"] = df["sla_breach_rate_pct"].clip(0, 100)
    df["bottleneck_score"] = (
        0.35 * df["cycle_component"]
        + 0.35 * df["overdue_component"]
        + 0.30 * df["sla_component"]
    ).round(1)
    df["is_bottleneck"] = df["bottleneck_score"] >= config.bottleneck_alert_score

    suggestions = []
    for _, row in df.iterrows():
        actions = []
        if row["avg_cycle_time_days"] > config.target_cycle_days:
            actions.append(f"Review handoffs: cycle time {row['avg_cycle_time_days']:g}d vs {config.target_cycle_days:g}d target")
        if row["overdue_rate_pct"] >= 20:
            actions.append("Apply a WIP limit and expedite the oldest overdue items")
        if row["sla_breach_rate_pct"] >= 20:
            actions.append("Re-check SLA targets against actual capacity and priority mix")
        if row["avg_queue_days"] >= 1.5:
            actions.append(f"Reduce intake queue ({row['avg_queue_days']:g}d average wait before start)")
        if not actions:
            actions.append("Maintain current capacity and controls")
        suggestions.append("; ".join(actions))
    df["suggested_improvement"] = suggestions
    return df.sort_values("bottleneck_score", ascending=False).reset_index(drop=True)


def detect_task_type_delays(tasks: pd.DataFrame) -> pd.DataFrame:
    """Find recurring delay patterns by task type."""
    rows = []
    for task_type, group in tasks.groupby("task_type", sort=True):
        active = group[group["is_active"]]
        done = group[group["is_done"]]
        rows.append({
            "task_type": task_type,
            "total_tasks": len(group),
            "completed_tasks": len(done),
            "active_tasks": len(active),
            "overdue_tasks": int(group["is_overdue"].sum()),
            "delay_rate_pct": round(float(group["is_overdue"].mean() * 100) if len(active) else 0.0, 1),
            "sla_breach_rate_pct": round(float(group["sla_breached"].mean() * 100), 1),
            "avg_cycle_time_days": round(float(done["cycle_time_days"].mean()), 1) if len(done) else 0.0,
            "top_department": group["department"].value_counts().idxmax(),
        })
    return pd.DataFrame(rows).sort_values(["delay_rate_pct", "avg_cycle_time_days"],
                                          ascending=False).reset_index(drop=True)


def flow_efficiency(tasks: pd.DataFrame) -> dict:
    """Process-cycle view: how much elapsed time is value-adding vs waiting."""
    done = tasks[tasks["is_done"]].copy()
    done["processing_days"] = (done["actual_hours"].fillna(done["estimated_hours"]) / 8).round(1)
    done["wait_days"] = (done["cycle_time_days"] - done["processing_days"]).clip(lower=0)
    total_cycle = float(done["cycle_time_days"].sum())
    total_processing = float(done["processing_days"].sum())
    return {
        "avg_cycle_time_days": round(float(done["cycle_time_days"].mean()), 1) if len(done) else 0.0,
        "avg_processing_days": round(float(done["processing_days"].mean()), 1) if len(done) else 0.0,
        "avg_wait_days": round(float(done["wait_days"].mean()), 1) if len(done) else 0.0,
        "process_cycle_efficiency_pct": round(total_processing / total_cycle * 100, 1) if total_cycle else 0.0,
        "blocked_active_tasks": int(tasks["is_blocked"].sum()),
    }
