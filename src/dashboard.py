"""Streamlit dashboard (Stage 2) for OpsVeyor.

Launch with::

    python -m src.cli dashboard

Uses the exact same calculation modules as the CLI and notebooks — the UI is a
presentation layer only, never a second source of business logic.
"""

from __future__ import annotations

from datetime import date
from pathlib import Path
from urllib.parse import quote

import pandas as pd
import streamlit as st

from src.bottlenecks import detect_department_bottlenecks, detect_task_type_delays, flow_efficiency
from src.config import Config
from src.data import enrich_tasks, load_employees, load_tasks
from src.intelligence import generate_observations
from src.kpis import compute_kpis
from src.reporting import build_artifacts, generate_daily_report, generate_weekly_summary
from src.simulation import run_scenario
from src.sla import generate_alerts, sla_summary
from src.tasks import TaskManager, delayed_workflows, recommend_assignee
from src.workforce import compute_workload, recommend_redistribution, workload_summary

ROOT = Path(__file__).resolve().parent.parent


def _svg_favicon() -> str:
    """Use the local black-and-white compass SVG as a vector browser favicon."""
    icon = (ROOT / "docs" / "icons" / "compass.svg").read_text(encoding="utf-8")
    return "data:image/svg+xml," + quote(icon)


st.set_page_config(page_title="OpsVeyor", page_icon=_svg_favicon(), layout="wide")


@st.cache_data(show_spinner=False)
def load_data(as_of: str, due_soon_days: int):
    config = Config(as_of=date.fromisoformat(as_of), due_soon_days=due_soon_days)
    raw_tasks = load_tasks(ROOT / "data" / "Sample Data.csv")
    employees = load_employees(ROOT / "data" / "Employees.csv")
    tasks = enrich_tasks(raw_tasks, employees, config)
    return config, tasks, employees


def render_observations(observations: pd.DataFrame) -> None:
    st.subheader("Automated Management Observations")
    if observations.empty:
        st.info("No thresholds breached under the current configuration.")
        return
    for _, row in observations.iterrows():
        with st.expander(f"[{row['severity']}] {row['title']}  ·  `{row['rule_id']}`", expanded=True):
            st.write(f"**Evidence:** {row['evidence']}")
            st.write(f"**Recommended action:** {row['recommendation']}")
            st.caption(f"Impacted: {row['impacted_entities']} · Source: {row['source_module']}")


def main() -> None:
    st.title("OpsVeyor — Intelligent Operations Management")
    st.caption("One system to monitor, manage, automate and optimize business operations · "
               "Illustrative demo data (Northstar Services)")

    with st.sidebar:
        st.header("Configuration")
        as_of = st.date_input("Operations reference date", value=date(2026, 12, 30))
        due_soon_days = st.number_input("Due-soon warning window (days)", min_value=1, max_value=14, value=2)
        st.caption("All thresholds and KPI weights are defined in `src/config.py`.")

    config, tasks, employees = load_data(as_of.isoformat(), int(due_soon_days))
    if "manager" not in st.session_state or st.session_state.get("as_of") != as_of:
        st.session_state.manager = TaskManager(tasks, employees, config)
        st.session_state.as_of = as_of
    manager: TaskManager = st.session_state.manager
    live_tasks = manager.tasks

    tabs = st.tabs([
        "01 Dashboard", "02 Tasks & Workflows", "03 Workforce",
        "04 SLA & Deadlines", "05 Bottlenecks", "06 Reports", "07 Simulation",
    ])

    # ---------------------------------------------------------------- 01
    with tabs[0]:
        kpis = compute_kpis(live_tasks, employees, config)
        labels = [
            ("Total tasks", kpis["total_tasks"]), ("Completed", kpis["completed_tasks"]),
            ("Active", kpis["active_tasks"]), ("Overdue", kpis["overdue_tasks"]),
            ("Completion rate", f"{kpis['completion_rate_pct']}%"),
            ("SLA compliance", f"{kpis['sla_compliance_rate_pct']}%"),
            ("On-time delivery", f"{kpis['on_time_delivery_rate_pct']}%"),
            ("Efficiency Index", f"{kpis['operational_efficiency_index']}/100"),
        ]
        cols = st.columns(4)
        for i, (label, value) in enumerate(labels):
            with cols[i % 4]:
                st.metric(label, value)
        render_observations(generate_observations(live_tasks, employees, config))
        st.subheader("Department Performance")
        st.dataframe(detect_department_bottlenecks(live_tasks, config), width="stretch")

    # ---------------------------------------------------------------- 02
    with tabs[1]:
        st.subheader("Task Register")
        dept_filter = st.multiselect("Department", sorted(live_tasks["department"].unique()))
        status_filter = st.multiselect("Status", sorted(live_tasks["status"].unique()))
        view = live_tasks.copy()
        if dept_filter:
            view = view[view["department"].isin(dept_filter)]
        if status_filter:
            view = view[view["status"].isin(status_filter)]
        st.dataframe(view[[
            "task_id", "title", "department", "task_type", "assignee", "priority",
            "status", "due_date", "sla_hours", "is_overdue", "sla_delay_pct", "blocker",
        ]], width="stretch")

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**Create a task**")
            with st.form("create_task", clear_on_submit=True):
                title = st.text_input("Title", "Prepare vendor SLA review")
                dept = st.selectbox("Department", sorted(employees["department"].unique()))
                task_type = st.selectbox("Task type", sorted(live_tasks["task_type"].unique()))
                priority = st.selectbox("Priority", ["Critical", "High", "Medium", "Low"])
                estimate = st.number_input("Estimated hours", 1.0, 40.0, 4.0)
                auto = st.checkbox("Smart-assign by skill and capacity", value=True)
                submitted = st.form_submit_button("Create task")
                if submitted and title.strip():
                    try:
                        tid, new_df, reason = manager.create_task(
                            title=title.strip(), department=dept, task_type=task_type,
                            priority=priority, estimated_hours=estimate, auto_assign=auto,
                        )
                        st.success(f"Created {tid}. {reason}")
                    except Exception as exc:
                        st.error(str(exc))
        with col2:
            st.markdown("**Update task status**")
            tid = st.selectbox("Task", live_tasks["task_id"].tolist())
            new_status = st.selectbox("New status", ["Backlog", "In Progress", "In Review", "Blocked", "Done"])
            if st.button("Apply status change"):
                manager.tasks = manager.update_status(tid, new_status)
                st.success(f"{tid} moved to {new_status}")
            st.markdown("**Delayed workflows**")
            st.dataframe(delayed_workflows(live_tasks), width="stretch")

    # ---------------------------------------------------------------- 03
    with tabs[2]:
        workload = compute_workload(live_tasks, employees, config)
        summary = workload_summary(workload, config)
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Avg utilization", f"{summary['average_utilization_pct']}%")
        c2.metric("Overloaded", summary["overloaded_count"])
        c3.metric("Underutilized", summary["underutilized_count"])
        c4.metric("Capacity health", f"{summary['capacity_health_score']}/100")
        st.subheader("Employee Load")
        st.dataframe(workload.drop(columns=["skill_set"]), width="stretch")
        st.subheader("Skill-Aware Redistribution Recommendations")
        moves = recommend_redistribution(live_tasks, employees, workload, config)
        st.dataframe(pd.DataFrame(moves) if moves else pd.DataFrame({"status": ["No safe moves available"]}),
                     width="stretch")

    # ---------------------------------------------------------------- 04
    with tabs[3]:
        alerts = generate_alerts(live_tasks, config)
        sla = sla_summary(live_tasks)
        c1, c2, c3 = st.columns(3)
        c1.metric("SLA compliance", f"{sla['sla_compliance_rate_pct']}%")
        c2.metric("Breached tasks", sla["sla_breached_count"])
        c3.metric("Level-3 escalations", sla["level3_escalations"])
        st.subheader("Escalation & Alert Queue")
        st.dataframe(alerts, width="stretch")

    # ---------------------------------------------------------------- 05
    with tabs[4]:
        st.subheader("Department Bottleneck Ranking")
        st.dataframe(detect_department_bottlenecks(live_tasks, config), width="stretch")
        st.subheader("Recurring Delays by Task Type")
        st.dataframe(detect_task_type_delays(live_tasks), width="stretch")
        st.json(flow_efficiency(live_tasks))

    # ---------------------------------------------------------------- 06
    with tabs[5]:
        artifacts = build_artifacts(live_tasks, employees, config)
        report_choice = st.radio("Report", ["Daily operational report", "Weekly management summary"], horizontal=True)
        text = (generate_daily_report(live_tasks, employees, config) if report_choice.startswith("Daily")
                else generate_weekly_summary(live_tasks, employees, config))
        st.download_button("Download Markdown", text, file_name="OpsVeyor Report.md")
        st.markdown(text)
        st.subheader("Exportable Tables")
        for name, df in artifacts.items():
            st.download_button(f"Download {name}.csv", df.to_csv(index=False), file_name=f"{name}.csv", key=name)

    # ---------------------------------------------------------------- 07
    with tabs[6]:
        st.subheader("What-If Decision Support")
        scenario_type = st.selectbox("Scenario", [
            "employee_unavailable", "volume_change", "deadline_change", "add_capacity",
        ])
        scenario: dict = {"type": scenario_type}
        if scenario_type == "employee_unavailable":
            scenario["employee_name"] = st.selectbox("Employee", employees["name"].tolist())
            scenario["reassign"] = st.checkbox("Redistribute work to skilled peers", value=True)
        elif scenario_type == "volume_change":
            scenario["pct_change"] = st.slider("Volume change (%)", -50, 100, 30, step=5)
        elif scenario_type == "deadline_change":
            scenario["task_ids"] = st.multiselect("Tasks", live_tasks["task_id"].tolist())
            scenario["shift_days"] = st.number_input("Shift due dates by days", -14, 30, 5)
        else:
            scenario["additional_hours_per_week"] = st.number_input("Added hours per week", 1.0, 40.0, 8.0)
            target_type = st.radio("Apply to", ["Employee", "Department"], horizontal=True)
            if target_type == "Employee":
                scenario["employee_name"] = st.selectbox("Employee", employees["name"].tolist())
            else:
                scenario["department"] = st.selectbox("Department", sorted(employees["department"].unique()))

        if st.button("Run simulation"):
            try:
                result = run_scenario(live_tasks, employees, scenario, config)
                st.success(result.verdict)
                for note in result.notes:
                    st.write("-", note)
                st.subheader("Before vs After")
                st.dataframe(result.comparison_table(), width="stretch")
                st.subheader("Workforce Impact")
                st.dataframe(result.workload_comparison, width="stretch")
            except Exception as exc:
                st.error(str(exc))


if __name__ == "__main__":
    main()
