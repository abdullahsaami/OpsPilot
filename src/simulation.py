"""Deterministic what-if simulation for management decision support.

The simulation engine never invents forecasts: it applies an explicit structural
change to the operational records, recomputes the *same* KPI functions used by
the dashboard, and shows the before/after delta. A recruiter can trace every
number to a formula and every formula to a line of code.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import timedelta
from typing import Any

import pandas as pd

from src.config import Config, DEFAULT_CONFIG
from src.data_processing import enrich_tasks
from src.kpis import compute_kpis
from src.workforce import compute_workload, workload_summary


@dataclass
class SimulationResult:
    scenario: str
    description: str
    baseline_kpis: dict
    simulated_kpis: dict
    deltas: dict
    workload_comparison: pd.DataFrame
    notes: list[str] = field(default_factory=list)
    extra: dict[str, Any] = field(default_factory=dict)

    @property
    def verdict(self) -> str:
        key_metrics = ["overdue_tasks", "sla_compliance_rate_pct", "operational_efficiency_index",
                       "overloaded_count"]
        changes = []
        for k in key_metrics:
            before = self.baseline_kpis.get(k, self.extra.get(f"baseline_{k}"))
            after = self.simulated_kpis.get(k, self.extra.get(f"simulated_{k}"))
            if before is not None or after is not None:
                changes.append(f"{k}: {before} -> {after}")
        for k in ("unassigned_tasks", "capacity_deficit_hours"):
            if k in self.extra:
                changes.append(f"{k}: {self.extra[k]}")
        return "; ".join(changes) if changes else "No headline KPI changed."

    def comparison_table(self) -> pd.DataFrame:
        keys = [
            "total_tasks", "active_tasks", "overdue_tasks", "due_soon_tasks",
            "completion_rate_pct", "sla_compliance_rate_pct", "on_time_delivery_rate_pct",
            "operational_efficiency_index", "capacity_health_score", "overloaded_count",
            "underutilized_count", "average_utilization_pct",
            "unassigned_tasks", "capacity_deficit_hours",
        ]
        rows = []
        for key in keys:
            before = self.baseline_kpis.get(key, self.extra.get(f"baseline_{key}", self.extra.get(key, 0) if key in ("unassigned_tasks", "capacity_deficit_hours") else None))
            after = self.simulated_kpis.get(key, self.extra.get(f"simulated_{key}", self.extra.get(key) if key in ("unassigned_tasks", "capacity_deficit_hours") else None))
            if before is None and after is None:
                continue
            delta = round(float(after) - float(before), 1) if (before is not None and after is not None) else None
            rows.append({"metric": key, "baseline": before, "simulated": after, "delta": delta})
        return pd.DataFrame(rows)

    def to_dict(self) -> dict:
        return {
            "scenario": self.scenario,
            "description": self.description,
            "baseline_kpis": self.baseline_kpis,
            "simulated_kpis": self.simulated_kpis,
            "deltas": self.deltas,
            "workload_comparison": self.workload_comparison.to_dict("records"),
            "notes": self.notes,
            "extra": self.extra,
            "verdict": self.verdict,
        }


def _workload_comparison(base_tasks: pd.DataFrame, sim_tasks: pd.DataFrame,
                         employees: pd.DataFrame, config: Config,
                         sim_employees: pd.DataFrame | None = None) -> pd.DataFrame:
    after_employees = sim_employees if sim_employees is not None else employees
    before = compute_workload(base_tasks, employees, config)[
        ["name", "department", "active_tasks", "active_hours", "utilization_pct", "load_status"]
    ].rename(columns={
        "active_tasks": "baseline_active_tasks", "active_hours": "baseline_active_hours",
        "utilization_pct": "baseline_utilization_pct", "load_status": "baseline_status",
    })
    after = compute_workload(sim_tasks, after_employees, config)[
        ["name", "active_tasks", "active_hours", "utilization_pct", "load_status"]
    ].rename(columns={
        "active_tasks": "simulated_active_tasks", "active_hours": "simulated_active_hours",
        "utilization_pct": "simulated_utilization_pct", "load_status": "simulated_status",
    })
    out = before.merge(after, on="name", how="outer")
    out["utilization_delta_pp"] = (out["simulated_utilization_pct"] - out["baseline_utilization_pct"]).round(1)
    return out.sort_values("utilization_delta_pp", ascending=False).reset_index(drop=True)


def _package(
    scenario: str,
    description: str,
    base_tasks: pd.DataFrame,
    sim_tasks: pd.DataFrame,
    employees: pd.DataFrame,
    config: Config,
    notes: list[str],
    extra: dict | None = None,
    sim_employees: pd.DataFrame | None = None,
) -> SimulationResult:
    after_employees = sim_employees if sim_employees is not None else employees
    base_kpis = compute_kpis(base_tasks, employees, config)
    sim_kpis = compute_kpis(sim_tasks, after_employees, config)
    base_workload = workload_summary(compute_workload(base_tasks, employees, config), config)
    sim_workload = workload_summary(compute_workload(sim_tasks, after_employees, config), config)
    extra = extra or {}
    extra.update({
        "baseline_overloaded_count": base_workload["overloaded_count"],
        "simulated_overloaded_count": sim_workload["overloaded_count"],
        "baseline_underutilized_count": base_workload["underutilized_count"],
        "simulated_underutilized_count": sim_workload["underutilized_count"],
        "baseline_average_utilization_pct": base_workload["average_utilization_pct"],
        "simulated_average_utilization_pct": sim_workload["average_utilization_pct"],
    })
    deltas = {k: round(float(sim_kpis[k]) - float(base_kpis[k]), 1)
              for k in base_kpis if isinstance(base_kpis[k], (int, float)) and k in sim_kpis}
    deltas["overloaded_count"] = sim_workload["overloaded_count"] - base_workload["overloaded_count"]
    return SimulationResult(
        scenario=scenario,
        description=description,
        baseline_kpis=base_kpis,
        simulated_kpis=sim_kpis,
        deltas=deltas,
        workload_comparison=_workload_comparison(base_tasks, sim_tasks, employees, config, sim_employees),
        notes=notes,
        extra=extra,
    )


def simulate_employee_unavailable(
    tasks: pd.DataFrame,
    employees: pd.DataFrame,
    employee_name: str,
    reassign: bool = True,
    config: Config = DEFAULT_CONFIG,
) -> SimulationResult:
    """Model an absence and (optionally) skill-aware redistribution of their work."""
    roster = employees[employees["active"]]
    if employee_name not in set(roster["name"]):
        raise ValueError(f"Unknown active employee: {employee_name}")

    sim = tasks.copy()
    absent_active = sim[sim["is_active"] & (sim["assignee"] == employee_name)]
    absent_hours = float(absent_active["estimated_hours"].sum())
    remaining = roster[roster["name"] != employee_name].copy()

    notes = [
        f"{employee_name} has {len(absent_active)} active task(s) worth {absent_hours:g}h.",
    ]
    unassigned = 0
    moved = 0
    if reassign:
        # Greedy skill + headroom matching against the remaining roster.
        loads = compute_workload(tasks, remaining, config).set_index("name").to_dict("index")
        for _, task in absent_active.sort_values(["priority_rank", "days_to_due"], ascending=[False, True]).iterrows():
            skill, hours = task["task_type"], float(task["estimated_hours"])
            candidates = []
            for name, state in loads.items():
                if skill not in state["skill_set"] or state["headroom_hours"] + 1e-9 < hours:
                    continue
                projected = (state["active_hours"] + hours) / state["capacity_hours_per_week"] * 100
                if projected > config.overloaded_utilization_pct:
                    continue
                candidates.append((abs(projected - config.target_utilization_pct), name, projected))
            if not candidates:
                unassigned += 1
                sim.loc[sim["task_id"] == task["task_id"], "assignee"] = "UNASSIGNED"
                continue
            _, target, projected = min(candidates)
            sim.loc[sim["task_id"] == task["task_id"], "assignee"] = target
            state = loads[target]
            state["active_hours"] = round(state["active_hours"] + hours, 1)
            state["headroom_hours"] = round(state["headroom_hours"] - hours, 1)
            state["utilization_pct"] = round(projected, 1)
            moved += 1
        notes.append(f"Reassigned {moved} task(s) by skill and headroom; {unassigned} could not be absorbed without overloading peers.")
    else:
        unassigned = len(absent_active)
        sim.loc[absent_active.index, "assignee"] = "UNASSIGNED"
        notes.append("No redistribution applied; all active tasks remain at risk.")

    unassigned_hours = float(sim.loc[sim["assignee"] == "UNASSIGNED", "estimated_hours"].sum())
    if unassigned:
        notes.append(f"{unassigned} task(s) worth {unassigned_hours:g}h have no qualified owner with headroom; "
                     "this is the uncovered capacity risk requiring manager intervention.")
    sim = enrich_tasks(sim, None, config)  # allow the 'UNASSIGNED' sentinel
    return _package(
        "employee_unavailable",
        f"Employee absence: {employee_name} (reassign={reassign})",
        tasks, sim, employees, config, notes,
        {"absent_employee": employee_name, "absent_active_tasks": int(len(absent_active)),
         "absent_hours": absent_hours, "reassigned_tasks": moved,
         "unassigned_tasks": unassigned, "unassigned_hours": unassigned_hours},
    )


def simulate_volume_change(
    tasks: pd.DataFrame,
    employees: pd.DataFrame,
    pct_change: float,
    config: Config = DEFAULT_CONFIG,
) -> SimulationResult:
    """Add (or remove) active task volume proportionally while keeping due offsets."""
    active = tasks[tasks["is_active"]]
    n_new = int(round(len(active) * abs(pct_change) / 100))
    sim = tasks.copy()
    notes = []

    if pct_change >= 0:
        # Deterministic round-robin over active tasks sorted by ID.
        base_rows = active.sort_values("task_id").to_dict("records")
        next_num = int(tasks["task_id"].str.replace("T-", "", regex=False).astype(int).max()) + 1
        new_rows = []
        for i in range(n_new):
            src = dict(base_rows[i % len(base_rows)])
            days_to_due = int(src["days_to_due"])
            src["task_id"] = f"SIM-{next_num}"
            src["created_date"] = pd.Timestamp(config.as_of)
            src["started_date"] = pd.Timestamp(config.as_of) if src["status"] != "Backlog" else None
            src["due_date"] = pd.Timestamp(config.as_of) + timedelta(days=days_to_due)
            src["completed_date"] = None
            src["actual_hours"] = None
            src["blocker"] = ""
            new_rows.append(src)
            next_num += 1
        sim = pd.concat([sim, pd.DataFrame(new_rows)], ignore_index=True)
        notes.append(f"Added {n_new} active task(s) ({pct_change:+g}% volume), cloned from the existing active mix with unchanged due offsets.")
        notes.append("Cloned tasks start with a zero-hour SLA clock on the reference date; treat capacity "
                     "shortfalls and overdue counts as the primary signals, not the SLA compliance delta.")
    elif n_new > 0:
        drop_ids = active.sort_values(["priority_rank", "task_id"], ascending=[True, True])["task_id"].head(n_new)
        sim = sim[~sim["task_id"].isin(drop_ids)].copy()
        notes.append(f"Removed {n_new} lowest-priority active task(s) ({pct_change:+g}% volume).")
    else:
        notes.append("No volume change.")

    sim = enrich_tasks(sim, None, config)
    before_w = compute_workload(tasks, employees, config)
    after_w = compute_workload(sim, employees, config)
    deficit = max(0.0, float(after_w["active_hours"].sum() - after_w["capacity_hours_per_week"].sum()))
    notes.append(
        f"Planned load moves from {before_w['active_hours'].sum():g}h to {after_w['active_hours'].sum():g}h "
        f"against {after_w['capacity_hours_per_week'].sum():g}h weekly capacity "
        f"(deficit {deficit:g}h); overloaded employees: "
        f"{int((before_w['load_status'] == 'Overloaded').sum())} -> {int((after_w['load_status'] == 'Overloaded').sum())}."
    )
    return _package(
        "volume_change",
        f"Task volume change: {pct_change:+g}%",
        tasks, sim, employees, config, notes,
        {"added_or_removed_tasks": n_new, "capacity_deficit_hours": round(deficit, 1)},
    )


def simulate_deadline_change(
    tasks: pd.DataFrame,
    employees: pd.DataFrame,
    task_ids: list[str],
    shift_days: int = 0,
    new_due_date: str | None = None,
    config: Config = DEFAULT_CONFIG,
) -> SimulationResult:
    """Extend or tighten selected deadlines and recompute overdue/SLA exposure."""
    unknown = sorted(set(task_ids) - set(tasks["task_id"]))
    if unknown:
        raise ValueError(f"Unknown task_id(s): {unknown}")
    sim = tasks.copy()
    mask = sim["task_id"].isin(task_ids)
    if new_due_date is not None:
        sim.loc[mask, "due_date"] = pd.Timestamp(new_due_date)
    else:
        sim.loc[mask, "due_date"] = sim.loc[mask, "due_date"] + timedelta(days=shift_days)
    sim = enrich_tasks(sim, None, config)
    note = (
        f"Changed due date for {len(task_ids)} task(s) by {shift_days:+d} day(s)."
        if new_due_date is None else f"Set due date for {len(task_ids)} task(s) to {new_due_date}."
    )
    return _package(
        "deadline_change", note,
        tasks, sim, employees, config,
        [note, "Overdue counts change immediately; SLA clock (hours since creation) is unaffected by deadline edits."],
        {"affected_task_ids": list(task_ids), "shift_days": shift_days},
    )


def simulate_add_capacity(
    tasks: pd.DataFrame,
    employees: pd.DataFrame,
    additional_hours_per_week: float,
    employee_name: str | None = None,
    department: str | None = None,
    config: Config = DEFAULT_CONFIG,
) -> SimulationResult:
    """Model overtime/training capacity for one employee or uniform departmental capacity."""
    sim_employees = employees.copy()
    if employee_name:
        if employee_name not in set(sim_employees["name"]):
            raise ValueError(f"Unknown employee: {employee_name}")
        mask = sim_employees["name"] == employee_name
        description = f"Add {additional_hours_per_week:g}h/week capacity to {employee_name}"
    elif department:
        mask = (sim_employees["department"] == department) & sim_employees["active"]
        if not mask.any():
            raise ValueError(f"Unknown active department: {department}")
        description = f"Add {additional_hours_per_week:g}h/week to each active employee in {department}"
    else:
        raise ValueError("Provide employee_name or department")
    sim_employees.loc[mask, "capacity_hours_per_week"] += float(additional_hours_per_week)
    return _package(
        "add_capacity", description,
        tasks, tasks.copy(), employees, config,
        [f"Total weekly capacity increases by {mask.sum() * additional_hours_per_week:g}h."],
        {"target": employee_name or department, "added_hours_per_week": float(additional_hours_per_week),
         "employees_affected": int(mask.sum())},
        sim_employees=sim_employees,
    )


def run_scenario(tasks: pd.DataFrame, employees: pd.DataFrame,
                 scenario: dict, config: Config = DEFAULT_CONFIG) -> SimulationResult:
    """Dispatch a scenario dictionary to the corresponding simulation function."""
    kind = scenario["type"]
    if kind == "employee_unavailable":
        return simulate_employee_unavailable(
            tasks, employees, scenario["employee_name"],
            scenario.get("reassign", True), config)
    if kind == "volume_change":
        return simulate_volume_change(tasks, employees, float(scenario["pct_change"]), config)
    if kind == "deadline_change":
        return simulate_deadline_change(
            tasks, employees, list(scenario["task_ids"]),
            int(scenario.get("shift_days", 0)), scenario.get("new_due_date"), config)
    if kind == "add_capacity":
        return simulate_add_capacity(
            tasks, employees, float(scenario["additional_hours_per_week"]),
            scenario.get("employee_name"), scenario.get("department"), config)
    raise ValueError(f"Unknown scenario type: {kind}")
