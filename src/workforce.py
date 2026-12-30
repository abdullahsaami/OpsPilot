"""Workforce capacity analysis and skill-aware task redistribution.

Planned load = sum of ``estimated_hours`` for active tasks. This is a deliberate
capacity-planning choice: completed work is excluded so utilization measures
*forward-looking* demand against weekly capacity, not historical effort.
"""

from __future__ import annotations

import pandas as pd

from src.config import Config, DEFAULT_CONFIG


def classify_utilization(util: float, config: Config) -> str:
    if util > config.overloaded_utilization_pct:
        return "Overloaded"
    if util < config.underutilized_utilization_pct:
        return "Underutilized"
    return "Balanced"


def compute_workload(
    tasks: pd.DataFrame,
    employees: pd.DataFrame,
    config: Config = DEFAULT_CONFIG,
) -> pd.DataFrame:
    """Compute per-employee utilization, headroom and overload classification."""
    active = tasks[tasks["is_active"]].copy()
    grouped = active.groupby("assignee", dropna=False).agg(
        active_tasks=("task_id", "count"),
        active_hours=("estimated_hours", "sum"),
        overdue_tasks=("is_overdue", "sum"),
        due_soon_tasks=("is_due_soon", "sum"),
        blocked_tasks=("is_blocked", "sum"),
    )

    roster = employees[employees["active"]].copy()
    merged = roster.merge(grouped, left_on="name", right_index=True, how="left")
    for col in ("active_tasks", "active_hours", "overdue_tasks", "due_soon_tasks", "blocked_tasks"):
        merged[col] = merged[col].fillna(0)
    merged["active_tasks"] = merged["active_tasks"].astype(int)
    merged["overdue_tasks"] = merged["overdue_tasks"].astype(int)
    merged["due_soon_tasks"] = merged["due_soon_tasks"].astype(int)
    merged["blocked_tasks"] = merged["blocked_tasks"].astype(int)

    merged["utilization_pct"] = (
        merged["active_hours"] / merged["capacity_hours_per_week"] * 100
    ).round(1)
    merged["headroom_hours"] = (
        merged["capacity_hours_per_week"] - merged["active_hours"]
    ).round(1)
    merged["load_status"] = merged["utilization_pct"].map(lambda u: classify_utilization(u, config))
    return merged[[
        "employee_id", "name", "department", "role", "capacity_hours_per_week",
        "active_tasks", "active_hours", "overdue_tasks", "due_soon_tasks",
        "blocked_tasks", "utilization_pct", "headroom_hours", "load_status", "skill_set",
    ]].sort_values(["utilization_pct", "name"], ascending=[False, True]).reset_index(drop=True)


def workload_summary(workload: pd.DataFrame, config: Config = DEFAULT_CONFIG) -> dict:
    """Aggregate capacity health used by the Operational Efficiency Index."""
    util = workload["utilization_pct"]
    # Capacity health rewards utilization near the 85% target and penalizes
    # both overload and idle capacity symmetrically.
    capacity_health = float((100 - (util - config.target_utilization_pct).abs()).clip(lower=0, upper=100).mean())
    return {
        "employee_count": int(len(workload)),
        "total_capacity_hours": float(workload["capacity_hours_per_week"].sum()),
        "total_active_hours": float(workload["active_hours"].sum()),
        "average_utilization_pct": round(float(util.mean()), 1),
        "overloaded_count": int((workload["load_status"] == "Overloaded").sum()),
        "underutilized_count": int((workload["load_status"] == "Underutilized").sum()),
        "balanced_count": int((workload["load_status"] == "Balanced").sum()),
        "utilization_spread_pp": round(float(util.max() - util.min()), 1),
        "capacity_health_score": round(capacity_health, 1),
    }


def recommend_redistribution(
    tasks: pd.DataFrame,
    employees: pd.DataFrame,
    workload: pd.DataFrame | None = None,
    config: Config = DEFAULT_CONFIG,
) -> list[dict]:
    """Greedy, skill-aware reassignment from overloaded to available staff.

    Only low-risk work is eligible to move: active, not blocked, not in review,
    not overdue, not due within the due-soon window, and priority Medium/Low.
    A receiver must have the exact task skill and enough headroom for the full
    estimated effort. The receiver minimizing deviation from target utilization
    is selected, which keeps the recommendation balanced and deterministic.
    """
    if workload is None:
        workload = compute_workload(tasks, employees, config)

    state = workload.set_index("name").to_dict("index")
    recommendations: list[dict] = []

    overloaded = workload[workload["load_status"] == "Overloaded"].sort_values(
        ["utilization_pct", "name"], ascending=[False, True]
    )
    for _, row in overloaded.iterrows():
        source = row["name"]
        movable = tasks[
            tasks["is_active"]
            & (tasks["assignee"] == source)
            & (~tasks["is_blocked"])
            & (tasks["status"] != "In Review")
            & (~tasks["is_overdue"])
            & (tasks["days_to_due"] > config.due_soon_days)
            & (tasks["priority_rank"] <= 2)
        ].sort_values(["priority_rank", "days_to_due", "estimated_hours", "task_id"],
                      ascending=[True, False, False, True])

        for _, task in movable.iterrows():
            if state[source]["headroom_hours"] >= 0:
                break
            hours = float(task["estimated_hours"])
            skill = task["task_type"]
            candidates = []
            for name, emp_state in state.items():
                if name == source:
                    continue
                if skill not in emp_state["skill_set"]:
                    continue
                if emp_state["headroom_hours"] + 1e-9 < hours:
                    continue
                projected_util = (
                    (emp_state["active_hours"] + hours)
                    / emp_state["capacity_hours_per_week"] * 100
                )
                if projected_util > config.overloaded_utilization_pct:
                    continue
                candidates.append((abs(projected_util - config.target_utilization_pct), name, projected_util))

            if not candidates:
                continue
            _, target, projected_util = min(candidates)
            before_source = round(float(state[source]["utilization_pct"]), 1)
            before_target = round(float(state[target]["utilization_pct"]), 1)

            state[source]["active_hours"] = round(state[source]["active_hours"] - hours, 1)
            state[source]["headroom_hours"] = round(state[source]["headroom_hours"] + hours, 1)
            state[source]["utilization_pct"] = round(
                state[source]["active_hours"] / state[source]["capacity_hours_per_week"] * 100, 1
            )
            state[target]["active_hours"] = round(state[target]["active_hours"] + hours, 1)
            state[target]["headroom_hours"] = round(state[target]["headroom_hours"] - hours, 1)
            state[target]["utilization_pct"] = round(projected_util, 1)

            recommendations.append({
                "task_id": task["task_id"],
                "title": task["title"],
                "from_employee": source,
                "to_employee": target,
                "task_type": skill,
                "priority": task["priority"],
                "estimated_hours": hours,
                "from_util_before_pct": before_source,
                "from_util_after_pct": round(float(state[source]["utilization_pct"]), 1),
                "to_util_before_pct": before_target,
                "to_util_after_pct": round(projected_util, 1),
                "skill_match": True,
                "reason": (
                    f"Move {hours:g}h of {skill} work from {source} ({before_source}% utilized) "
                    f"to {target} ({before_target}% utilized, {state[target]['headroom_hours']:g}h remaining headroom)"
                ),
            })
    return recommendations
