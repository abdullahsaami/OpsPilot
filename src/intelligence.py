"""Rule-based Operational Intelligence: observations and interventions.

A dashboard says "14 tasks are overdue". This engine says *why*, quantifies the
evidence, and names the concrete intervention. Every observation is produced by
an explicit rule with a threshold from :mod:`src.config` — no black box, no ML,
and every number can be traced back to the underlying task rows.
"""

from __future__ import annotations

import pandas as pd

from src.bottleneck_detection import detect_department_bottlenecks, detect_task_type_delays, flow_efficiency
from src.config import Config, DEFAULT_CONFIG
from src.data_processing import enrich_tasks
from src.kpis import compute_kpis
from src.sla_monitoring import generate_alerts, sla_summary
from src.workforce import compute_workload, recommend_redistribution, workload_summary

SEVERITY_ORDER = {"Critical": 0, "High": 1, "Medium": 2, "Action": 3, "Low": 4, "Info": 5}


def generate_observations(
    tasks: pd.DataFrame,
    employees: pd.DataFrame,
    config: Config = DEFAULT_CONFIG,
) -> pd.DataFrame:
    """Run all management rules and return a ranked observation register."""
    if "is_overdue" not in tasks.columns:
        tasks = enrich_tasks(tasks, employees, config)
    kpis = compute_kpis(tasks, employees, config)
    workload = compute_workload(tasks, employees, config)
    w_summary = workload_summary(workload, config)
    depts = detect_department_bottlenecks(tasks, config)
    types = detect_task_type_delays(tasks)
    flow = flow_efficiency(tasks)
    sla = sla_summary(tasks)
    alerts = generate_alerts(tasks, config)
    moves = recommend_redistribution(tasks, employees, workload, config)

    observations: list[dict] = []

    def add(rule_id: str, severity: str, title: str, evidence: str, recommendation: str,
            impact: str, source: str, metrics: dict) -> None:
        observations.append({
            "rule_id": rule_id,
            "severity": severity,
            "title": title,
            "evidence": evidence,
            "recommendation": recommendation,
            "impacted_entities": impact,
            "source_module": source,
            "metrics": metrics,
        })

    # Rule 1: Department bottleneck
    flagged_depts = depts[depts["is_bottleneck"]]
    if not flagged_depts.empty:
        top = flagged_depts.iloc[0]
        dept_name = top["department"]
        dept_types = types[(types["top_department"] == dept_name) & (types["overdue_tasks"] > 0)]
        worst_type = dept_types.iloc[0]["task_type"] if not dept_types.empty else "mixed work"
        severity = "Critical" if top["bottleneck_score"] >= 60 else "High"
        add(
            "OBS-01", severity, f"{dept_name} department bottleneck",
            f"Bottleneck score {top['bottleneck_score']:g}/100 (threshold {config.bottleneck_alert_score:g}); "
            f"avg cycle {top['avg_cycle_time_days']:g}d vs {config.target_cycle_days:g}d target, "
            f"{top['overdue_rate_pct']:g}% of active tasks overdue, "
            f"{top['sla_breach_rate_pct']:g}% SLA breach rate.",
            f"{top['suggested_improvement']}. Prioritize {worst_type} work and cap new intake "
            f"until the {int(top['overdue_tasks'])} overdue items are cleared.",
            dept_name, "bottleneck_detection",
            {"bottleneck_score": top["bottleneck_score"], "avg_cycle_time_days": top["avg_cycle_time_days"],
             "overdue_rate_pct": top["overdue_rate_pct"], "sla_breach_rate_pct": top["sla_breach_rate_pct"]},
        )

    # Rule 2: Workload imbalance
    spread = w_summary["utilization_spread_pp"]
    if spread >= config.imbalance_gap_pp or w_summary["overloaded_count"] > 0:
        busiest = workload.iloc[0]
        lightest = workload.iloc[-1]
        severity = "High" if spread >= 60 or w_summary["overloaded_count"] >= 2 else "Medium"
        rec = (
            f"{busiest['name']} carries {int(busiest['active_tasks'])} active tasks "
            f"({busiest['utilization_pct']:g}% utilized) while {lightest['name']} has "
            f"{int(lightest['active_tasks'])} ({lightest['utilization_pct']:g}%)."
        )
        if moves:
            top_move = moves[0]
            rec += (f" Start with {top_move['task_id']}: {top_move['from_employee']} -> "
                    f"{top_move['to_employee']} ({top_move['estimated_hours']:g}h, skill match). "
                    f"{len(moves)} safe reassignment(s) identified in total.")
        else:
            rec += " No immediate skill-compatible move with headroom exists; add capacity or re-scope."
        add(
            "OBS-02", severity, "Workload imbalance",
            f"Utilization spread {spread:g} pp; {w_summary['overloaded_count']} overloaded, "
            f"{w_summary['underutilized_count']} underutilized of {w_summary['employee_count']} employees.",
            rec, f"{busiest['name']}, {lightest['name']}", "workforce",
            {"utilization_spread_pp": spread, "overloaded_count": w_summary["overloaded_count"],
             "underutilized_count": w_summary["underutilized_count"]},
        )

    # Rule 3: Deadline intervention
    level3 = int((alerts["escalation_level"] == 3).sum()) if not alerts.empty else 0
    if kpis["overdue_tasks"] > 0 or kpis["due_soon_tasks"] >= 3:
        priority_alerts = alerts[alerts["escalation_level"] >= 2] if not alerts.empty else alerts
        sample_ids = ", ".join(priority_alerts["task_id"].head(3).tolist()) or "none"
        severity = "Critical" if level3 >= 2 or kpis["overdue_tasks"] >= 15 else "Action"
        add(
            "OBS-03", severity, "Deadline intervention",
            f"{kpis['overdue_tasks']} overdue tasks ({kpis['overdue_rate_of_active_pct']:g}% of active), "
            f"{kpis['due_soon_tasks']} due within {config.due_soon_days} day(s), "
            f"{level3} executive-level escalation(s). Highest priority IDs: {sample_ids}.",
            f"Notify the listed owners and their department managers today; re-baseline deadlines "
            f"only after confirming capacity. Run the SLA monitoring tab for the full {len(alerts)}-item alert queue.",
            ", ".join(priority_alerts["department"].unique().tolist()), "sla_monitoring",
            {"overdue_tasks": kpis["overdue_tasks"], "due_soon_tasks": kpis["due_soon_tasks"],
             "level3_escalations": level3},
        )

    # Rule 4: SLA compliance below target
    if sla["sla_compliance_rate_pct"] < config.sla_compliance_target_pct:
        gap = round(config.sla_compliance_target_pct - sla["sla_compliance_rate_pct"], 1)
        severity = "High" if gap >= 15 else "Medium"
        add(
            "OBS-04", severity, "SLA compliance below target",
            f"{sla['sla_compliance_rate_pct']:g}% compliant vs {config.sla_compliance_target_pct:g}% target "
            f"({sla['sla_breached_count']} of {sla['total_evaluated']} breached; "
            f"average delay on breached tasks {sla['avg_delay_pct_of_breached']:g}%).",
            "Audit SLA targets by priority and department; tighten intake for repeat breach categories.",
            "All departments", "sla_monitoring",
            {"sla_compliance_rate_pct": sla["sla_compliance_rate_pct"], "target_pct": config.sla_compliance_target_pct},
        )

    # Rule 5: Blocked work
    if kpis["blocked_tasks"] > 0:
        blocked = tasks[tasks["is_blocked"]]
        reasons = blocked["blocker"].replace("", "Unspecified blocker").value_counts()
        top_reason = reasons.index[0]
        add(
            "OBS-05", "Medium", "Blocked work requires dependency removal",
            f"{kpis['blocked_tasks']} blocked active tasks "
            f"({kpis['blocked_tasks'] / kpis['active_tasks'] * 100:.1f}% of active); "
            f"most common blocker: '{top_reason}' ({int(reasons.iloc[0])} tasks).",
            "Assign an owner to each external dependency and review blockers in the daily stand-up; "
            "blocked time should not count against employee throughput.",
            ", ".join(blocked["department"].unique().tolist()), "task_management",
            {"blocked_tasks": kpis["blocked_tasks"], "top_blocker": top_reason},
        )

    # Rule 6: Recurring delayed task type
    recurring = types[(types["overdue_tasks"] >= 2) & (types["delay_rate_pct"] >= 20)]
    if not recurring.empty:
        worst = recurring.iloc[0]
        add(
            "OBS-06", "Medium", f"Recurring delays in {worst['task_type']}",
            f"{int(worst['overdue_tasks'])} of {int(worst['active_tasks'])} active {worst['task_type']} tasks "
            f"overdue ({worst['delay_rate_pct']:g}%), concentrated in {worst['top_department']}; "
            f"avg cycle {worst['avg_cycle_time_days']:g}d.",
            "Standardize the intake checklist and define a clear definition-of-done for this task type.",
            f"{worst['top_department']} / {worst['task_type']}", "bottleneck_detection",
            {"task_type": worst["task_type"], "overdue_tasks": int(worst["overdue_tasks"]),
             "delay_rate_pct": worst["delay_rate_pct"]},
        )

    # Rule 7: Process cycle efficiency
    if flow["process_cycle_efficiency_pct"] < 50 and len(tasks[tasks["is_done"]]) > 0:
        add(
            "OBS-07", "Low", "Waiting dominates the process cycle",
            f"Average completed task takes {flow['avg_cycle_time_days']:g}d, of which "
            f"{flow['avg_processing_days']:g}d is active work and {flow['avg_wait_days']:g}d is queue/handoff wait "
            f"({flow['process_cycle_efficiency_pct']:g}% process cycle efficiency).",
            "Remove approval layers and set a same-day start target for new work; measure queue days weekly.",
            "All departments", "bottleneck_detection",
            {"process_cycle_efficiency_pct": flow["process_cycle_efficiency_pct"]},
        )

    # Rule 8: Reusable capacity
    available = workload[workload["headroom_hours"] >= 4].sort_values("headroom_hours", ascending=False)
    if not available.empty and w_summary["overloaded_count"] > 0:
        names = ", ".join(available.head(3)["name"].tolist())
        add(
            "OBS-08", "Info", "Reusable capacity available",
            f"{len(available)} employees have >= 4h headroom "
            f"({round(float(available['headroom_hours'].sum()), 1)}h total); "
            f"largest reserves: {names}.",
            "Use the workforce tab's skill-aware redistribution list before authorizing overtime or new hires.",
            names, "workforce",
            {"employees_with_headroom": int(len(available)),
             "total_headroom_hours": round(float(available["headroom_hours"].sum()), 1)},
        )

    df = pd.DataFrame(observations)
    if df.empty:
        return pd.DataFrame(columns=[
            "rule_id", "severity", "title", "evidence", "recommendation",
            "impacted_entities", "source_module", "metrics",
        ])
    df["_rank"] = df["severity"].map(SEVERITY_ORDER)
    return df.sort_values(["_rank", "rule_id"]).drop(columns="_rank").reset_index(drop=True)
