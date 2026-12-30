"""Automated operational reporting: Markdown, CSV, Excel, PDF and charts."""

from __future__ import annotations

import json
from datetime import timedelta
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from src.bottlenecks import detect_department_bottlenecks, detect_task_type_delays, flow_efficiency
from src.config import Config, DEFAULT_CONFIG
from src.data import enrich_tasks
from src.intelligence import generate_observations
from src.kpis import compute_kpis
from src.sla import generate_alerts, sla_summary
from src.workforce import compute_workload, recommend_redistribution, workload_summary


def _header(title: str, config: Config) -> list[str]:
    return [
        f"# {title}",
        "",
        f"**Operations reference date:** {config.as_of.isoformat()}  ",
        "*Illustrative demo data (Northstar Services) — not actual company performance.*",
        "",
    ]


def _kpi_table(kpis: dict) -> list[str]:
    labels = [
        ("total_tasks", "Total tasks"), ("completed_tasks", "Completed"),
        ("active_tasks", "Active"), ("overdue_tasks", "Overdue"),
        ("due_soon_tasks", f"Due within {DEFAULT_CONFIG.due_soon_days} days"),
        ("completion_rate_pct", "Completion rate (%)"),
        ("sla_compliance_rate_pct", "SLA compliance (%)"),
        ("on_time_delivery_rate_pct", "On-time delivery (%)"),
        ("avg_cycle_time_days", "Avg cycle time (days)"),
        ("operational_efficiency_index", "Operational Efficiency Index (/100)"),
    ]
    lines = ["| Metric | Value |", "| --- | ---: |"]
    lines += [f"| {label} | {kpis[key]} |" for key, label in labels]
    return lines


def _observations_section(observations: pd.DataFrame) -> list[str]:
    lines = ["## Automated Management Observations", ""]
    if observations.empty:
        return lines + ["No observations triggered under the current thresholds.", ""]
    for _, row in observations.iterrows():
        lines += [
            f"### [{row['severity']}] {row['title']}  (`{row['rule_id']}`)",
            f"- **Evidence:** {row['evidence']}",
            f"- **Recommended action:** {row['recommendation']}",
            f"- **Impacted:** {row['impacted_entities']} · **Source:** `{row['source_module']}`",
            "",
        ]
    return lines


def generate_daily_report(tasks: pd.DataFrame, employees: pd.DataFrame,
                          config: Config = DEFAULT_CONFIG) -> str:
    """One-page daily operations brief for the manager."""
    kpis = compute_kpis(tasks, employees, config)
    observations = generate_observations(tasks, employees, config)
    alerts = generate_alerts(tasks, config)
    lines = _header("OpsVeyor — Daily Operational Report", config)
    lines += ["## Operations Overview", ""] + _kpi_table(kpis) + [""]
    lines += _observations_section(observations)
    lines += [f"## Priority Alert Queue ({len(alerts)} items)", ""]
    if alerts.empty:
        lines += ["No active alerts.", ""]
    else:
        lines += ["| Level | Task | Owner | Dept | Type | Message |",
                  "| ---: | --- | --- | --- | --- | --- |"]
        for _, a in alerts.head(12).iterrows():
            lines.append(
                f"| L{a['escalation_level']} | {a['task_id']} | {a['assignee']} | "
                f"{a['department']} | {a['alert_type']} | {a['message']} |"
            )
        lines.append("")
    return "\n".join(lines)


def generate_weekly_summary(tasks: pd.DataFrame, employees: pd.DataFrame,
                            config: Config = DEFAULT_CONFIG) -> str:
    """Weekly management summary with throughput, bottlenecks and capacity."""
    kpis = compute_kpis(tasks, employees, config)
    depts = detect_department_bottlenecks(tasks, config)
    workload = compute_workload(tasks, employees, config)
    w_summary = workload_summary(workload, config)
    flow = flow_efficiency(tasks)
    week_start = config.as_of - timedelta(days=6)
    completed = tasks[tasks["completed_in_window"]]
    lines = _header("OpsVeyor — Weekly Management Summary", config)
    lines += [
        f"**Reporting window:** {week_start.isoformat()} to {config.as_of.isoformat()}",
        "",
        "## Throughput & Execution", "",
        f"- Tasks completed in window: **{len(completed)}**",
        f"- Overall completion rate: **{kpis['completion_rate_pct']}%** "
        f"({kpis['completed_tasks']}/{kpis['total_tasks']})",
        f"- SLA compliance: **{kpis['sla_compliance_rate_pct']}%** · "
        f"On-time delivery: **{kpis['on_time_delivery_rate_pct']}%**",
        f"- Average cycle time: **{kpis['avg_cycle_time_days']}d** "
        f"({flow['avg_processing_days']}d work + {flow['avg_wait_days']}d wait; "
        f"{flow['process_cycle_efficiency_pct']}% process cycle efficiency)",
        f"- Operational Efficiency Index: **{kpis['operational_efficiency_index']}/100**",
        "",
        "## Department Bottleneck Ranking", "",
        "| Department | Score | Avg cycle (d) | Overdue rate (%) | SLA breach (%) | Suggested action |",
        "| --- | ---: | ---: | ---: | ---: | --- |",
    ]
    for _, d in depts.iterrows():
        lines.append(
            f"| {d['department']} | {d['bottleneck_score']} | {d['avg_cycle_time_days']} | "
            f"{d['overdue_rate_pct']} | {d['sla_breach_rate_pct']} | {d['suggested_improvement']} |"
        )
    lines += [
        "", "## Workforce Capacity", "",
        f"- Average utilization: **{w_summary['average_utilization_pct']}%** · "
        f"Capacity health: **{w_summary['capacity_health_score']}/100**",
        f"- Overloaded: **{w_summary['overloaded_count']}** · "
        f"Underutilized: **{w_summary['underutilized_count']}** · "
        f"Utilization spread: **{w_summary['utilization_spread_pp']} pp**",
        "",
        "## Recommended Reassignments", "",
    ]
    moves = recommend_redistribution(tasks, employees, workload, config)
    if not moves:
        lines += ["No skill-compatible, capacity-safe reassignments available.", ""]
    else:
        lines += ["| Task | From | To | Hours | Reason |", "| --- | --- | --- | ---: | --- |"]
        for m in moves:
            lines.append(f"| {m['task_id']} | {m['from_employee']} | {m['to_employee']} | "
                         f"{m['estimated_hours']:g} | {m['reason']} |")
        lines.append("")
    lines += _observations_section(generate_observations(tasks, employees, config))
    return "\n".join(lines)


def build_artifacts(tasks: pd.DataFrame, employees: pd.DataFrame,
                    config: Config = DEFAULT_CONFIG) -> dict[str, pd.DataFrame]:
    """Compute every tabular artifact once, for reuse across export formats."""
    return {
        "KPIs": pd.DataFrame([compute_kpis(tasks, employees, config)]),
        "Tasks Enriched": tasks.drop(columns=["skill_set"], errors="ignore"),
        "Alerts": generate_alerts(tasks, config),
        "Observations": generate_observations(tasks, employees, config).drop(columns=["metrics"]),
        "Department Performance": detect_department_bottlenecks(tasks, config),
        "Task Type Delays": detect_task_type_delays(tasks),
        "Workload": compute_workload(tasks, employees, config).drop(columns=["skill_set"]),
        "Redistribution": pd.DataFrame(recommend_redistribution(tasks, employees, config=config)),
        "SLA Summary": pd.DataFrame([sla_summary(tasks)]),
    }


def export_excel(artifacts: dict[str, pd.DataFrame], out_path: Path) -> Path:
    """Write a multi-sheet Excel workbook (requires openpyxl)."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(out_path, engine="openpyxl") as writer:
        for sheet, df in artifacts.items():
            safe = sheet[:31]
            df.to_excel(writer, sheet_name=safe, index=False)
    return out_path


def export_pdf(daily_report: str, kpis: dict, observations: pd.DataFrame,
               out_path: Path, config: Config = DEFAULT_CONFIG) -> Path:
    """Write an executive PDF brief (requires reportlab)."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(str(out_path), pagesize=A4, title="OpsVeyor Executive Report")
    styles = getSampleStyleSheet()
    story = [
        Paragraph("OpsVeyor — Executive Operations Brief", styles["Title"]),
        Paragraph(f"Reference date: {config.as_of.isoformat()} · Illustrative demo data", styles["Normal"]),
        Spacer(1, 12),
    ]
    kpi_data = [["Metric", "Value"]] + [
        ["Total tasks", kpis["total_tasks"]],
        ["Completed", kpis["completed_tasks"]],
        ["Active", kpis["active_tasks"]],
        ["Overdue", kpis["overdue_tasks"]],
        ["Completion rate (%)", kpis["completion_rate_pct"]],
        ["SLA compliance (%)", kpis["sla_compliance_rate_pct"]],
        ["On-time delivery (%)", kpis["on_time_delivery_rate_pct"]],
        ["Operational Efficiency Index", kpis["operational_efficiency_index"]],
    ]
    table = Table(kpi_data, colWidths=[340, 120])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F3A5F")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F2F5F9")]),
    ]))
    story += [Paragraph("Operations Overview", styles["Heading2"]), table, Spacer(1, 14)]
    story.append(Paragraph("Automated Management Observations", styles["Heading2"]))
    for _, row in observations.iterrows():
        story.append(Paragraph(f"<b>[{row['severity']}] {row['title']}</b>", styles["Heading3"]))
        story.append(Paragraph(f"Evidence: {row['evidence']}", styles["Normal"]))
        story.append(Paragraph(f"Action: {row['recommendation']}", styles["Normal"]))
        story.append(Spacer(1, 6))
    doc.build(story)
    return out_path


def generate_charts(tasks: pd.DataFrame, employees: pd.DataFrame,
                    out_dir: Path, config: Config = DEFAULT_CONFIG) -> list[Path]:
    """Create PNG charts for notebooks, README screenshots and reports."""
    out_dir.mkdir(parents=True, exist_ok=True)
    paths: list[Path] = []
    depts = detect_department_bottlenecks(tasks, config)
    workload = compute_workload(tasks, employees, config).sort_values("utilization_pct", ascending=False)

    fig, ax = plt.subplots(figsize=(8, 4))
    colors_bar = ["#C0392B" if s >= config.bottleneck_alert_score else "#2E86C1" for s in depts["bottleneck_score"]]
    ax.barh(depts["department"][::-1], depts["bottleneck_score"][::-1], color=colors_bar[::-1])
    ax.axvline(config.bottleneck_alert_score, color="#555", linestyle="--", linewidth=1,
               label=f"Alert threshold ({config.bottleneck_alert_score:g})")
    ax.set_xlabel("Bottleneck score (0-100, higher = worse)")
    ax.set_title("Department Bottleneck Ranking")
    ax.legend()
    fig.tight_layout()
    p = out_dir / "Department Bottlenecks.png"
    fig.savefig(p, dpi=140)
    fig.savefig(p.with_suffix(".svg"), format="svg")  # vector copy for README/web
    plt.close(fig)
    paths.append(p)

    fig, ax = plt.subplots(figsize=(9, 5))
    bar_colors = ["#C0392B" if s == "Overloaded" else "#E67E22" if s == "Underutilized" else "#27AE60"
                  for s in workload["load_status"]]
    ax.barh(workload["name"][::-1], workload["utilization_pct"][::-1], color=bar_colors[::-1])
    ax.axvline(100, color="#C0392B", linestyle="--", linewidth=1, label="100% capacity")
    ax.axvline(config.target_utilization_pct, color="#27AE60", linestyle=":", linewidth=1,
               label=f"{config.target_utilization_pct:g}% target")
    ax.set_xlabel("Planned utilization (%)")
    ax.set_title("Employee Workload & Capacity")
    ax.legend()
    fig.tight_layout()
    p = out_dir / "Employee Workload.png"
    fig.savefig(p, dpi=140)
    fig.savefig(p.with_suffix(".svg"), format="svg")  # vector copy for README/web
    plt.close(fig)
    paths.append(p)

    fig, ax = plt.subplots(figsize=(8, 4))
    alerts = generate_alerts(tasks, config)
    counts = alerts["escalation_label"].value_counts() if not alerts.empty else pd.Series(dtype=int)
    ax.bar(counts.index, counts.values, color=["#7B241C", "#C0392B", "#E67E22", "#F1C40F"][:len(counts)])
    ax.set_ylabel("Tasks")
    ax.set_title("Escalation Queue by Level")
    fig.tight_layout()
    p = out_dir / "Escalation Queue.png"
    fig.savefig(p, dpi=140)
    fig.savefig(p.with_suffix(".svg"), format="svg")  # vector copy for README/web
    plt.close(fig)
    paths.append(p)
    return paths


def run_full_reporting(tasks: pd.DataFrame, employees: pd.DataFrame,
                       out_dir: str | Path, config: Config = DEFAULT_CONFIG) -> dict:
    """Generate the complete report bundle and return paths to all files."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    artifacts = build_artifacts(tasks, employees, config)
    kpis = artifacts["KPIs"].iloc[0].to_dict()
    observations = artifacts["Observations"]

    daily = generate_daily_report(tasks, employees, config)
    weekly = generate_weekly_summary(tasks, employees, config)
    (out / "Daily Operational Report.md").write_text(daily, encoding="utf-8")
    (out / "Weekly Management Summary.md").write_text(weekly, encoding="utf-8")
    for name, df in artifacts.items():
        df.to_csv(out / f"{name}.csv", index=False)
    export_excel(artifacts, out / "OpsVeyor Report.xlsx")
    export_pdf(daily, kpis, observations, out / "Executive Brief.pdf", config)
    charts = generate_charts(tasks, employees, out / "charts", config)
    snapshot = {
        "config": {"as_of": config.as_of.isoformat(), "due_soon_days": config.due_soon_days,
                   "target_cycle_days": config.target_cycle_days,
                   "bottleneck_alert_score": config.bottleneck_alert_score},
        "kpis": kpis,
        "observations": observations.to_dict("records"),
        "artifacts": {name: len(df) for name, df in artifacts.items()},
    }
    (out / "Snapshot.json").write_text(json.dumps(snapshot, indent=2, default=str), encoding="utf-8")
    return {
        "markdown": [out / "Daily Operational Report.md", out / "Weekly Management Summary.md"],
        "csv": [out / f"{name}.csv" for name in artifacts],
        "excel": out / "OpsVeyor Report.xlsx",
        "pdf": out / "Executive Brief.pdf",
        "charts": charts,
        "json": out / "Snapshot.json",
    }
