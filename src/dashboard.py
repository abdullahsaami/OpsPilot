"""OpsVeyor operations console (Streamlit).

A presentation layer over the tested OpsVeyor engine. It supports the bundled
demo company and arbitrary CSV/Excel task exports with automatic column
mapping, so a manager can use it without touching Python.

Layout contract (important for deployed environments that may strip injected
CSS): KPI/observation cards carry inline styles, every table and chart sits in
a native bordered Streamlit container, and section navigation is a pill-button
control bound to the URL query string so a refresh keeps both the selected
section and the card layout on desktop, tablet and phone.

Launch locally with::

    python -m src.cli dashboard
"""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pandas as pd
import streamlit as st

from src.bottlenecks import detect_department_bottlenecks, detect_task_type_delays, flow_efficiency
from src.charts import bottleneck_figure, escalation_figure, workload_figure
from src.config import Config
from src.data import load_employees, load_tasks
from src.ingest import (
    build_canonical_tasks,
    employees_from_tasks,
    read_employees_upload,
    read_upload,
    suggest_mapping,
    template_csv,
)
from src.intelligence import generate_observations
from src.kpis import compute_kpis
from src.reporting import build_artifacts, generate_daily_report, generate_weekly_summary
from src.simulation import run_scenario
from src.sla import generate_alerts, sla_summary
from src.tasks import TaskManager, delayed_workflows
from src.ui_theme import (
    inject_theme,
    kpi_row,
    observation_cards,
    page_header,
    section_title,
    welcome_panel,
)
from src.workforce import compute_workload, recommend_redistribution, workload_summary

ROOT = Path(__file__).resolve().parent.parent
st.set_page_config(page_title="OpsVeyor — Operations Console", page_icon="◈", layout="wide")
inject_theme()

DEMO_DATE = date(2026, 12, 30)

# Pill-button navigation. Labels are the option values themselves so the
# bound query parameter (?page=03+Workforce) is human-readable and refresh-safe.
PAGE_LABELS = [
    "01 Dashboard",
    "02 Tasks & Workflows",
    "03 Workforce",
    "04 SLA & Deadlines",
    "05 Bottlenecks",
    "06 Reports",
    "07 Simulation",
]
PAGE_BY_LABEL = {
    "01 Dashboard": "dashboard",
    "02 Tasks & Workflows": "tasks",
    "03 Workforce": "workforce",
    "04 SLA & Deadlines": "sla",
    "05 Bottlenecks": "bottlenecks",
    "06 Reports": "reports",
    "07 Simulation": "simulation",
}


# --------------------------------------------------------------------------- data
def _demo_data(as_of: date):
    config = Config(as_of=as_of)
    tasks = load_tasks(ROOT / "data" / "Sample Data.csv")
    employees = load_employees(ROOT / "data" / "Employees.csv")
    return config, tasks, employees, "Demo company · SADA"


def _upload_data(uploaded, employees_file, mapping_overrides: dict, as_of: date):
    raw = read_upload(uploaded.name, uploaded.getvalue())
    suggested = suggest_mapping(list(raw.columns))
    mapping = {**suggested, **{k: v for k, v in mapping_overrides.items() if v != "— auto —"}}
    canonical = build_canonical_tasks(raw, mapping, pd.Timestamp(as_of))

    derived = employees_from_tasks(canonical)
    if employees_file is not None:
        uploaded_roster = read_employees_upload(employees_file.name, employees_file.getvalue())
        known = set(uploaded_roster["name"])
        extra = derived[~derived["name"].isin(known)]
        employees = pd.concat([uploaded_roster, extra], ignore_index=True)
    else:
        employees = derived

    config = Config(as_of=as_of)
    label = f"{uploaded.name} · {len(canonical)} tasks"
    return config, canonical, employees, label


def _mapping_editor(columns: list[str]) -> dict[str, str | None]:
    suggested = suggest_mapping(columns)
    fields = [
        ("title", "Task title"), ("assignee", "Owner / assignee"), ("status", "Status"),
        ("due_date", "Due date"), ("priority", "Priority"), ("department", "Department"),
        ("task_type", "Task type"), ("created_date", "Created date"),
        ("sla_hours", "SLA hours"), ("estimated_hours", "Estimated hours"),
        ("task_id", "Task ID"), ("completed_date", "Completed date"), ("blocker", "Blocker / notes"),
    ]
    options = [None] + list(columns)
    overrides: dict[str, str | None] = {}
    left, right = st.columns(2)
    for i, (field, label) in enumerate(fields):
        suggested_col = suggested.get(field)
        index = columns.index(suggested_col) + 1 if suggested_col in columns else 0
        with left if i % 2 == 0 else right:
            chosen = st.selectbox(
                label, options, index=index,
                format_func=lambda x: "Auto-detect / leave default" if x is None else x,
                key=f"map_{field}",
            )
        overrides[field] = chosen
    return overrides


def _card_table(df: pd.DataFrame, height: int | None = None) -> None:
    """Render a table inside a native bordered card (survives CSS stripping)."""
    with st.container(border=True):
        kwargs = {"width": "stretch", "hide_index": True}
        if height:
            kwargs["height"] = height
        st.dataframe(df, **kwargs)


def _card_chart(figure) -> None:
    with st.container(border=True):
        st.pyplot(figure, width="stretch")


def _section_navigation() -> str:
    """Render the seven section buttons; selection persists in the URL."""
    with st.container(border=True):
        chosen = st.pills(
            "Section",
            PAGE_LABELS,
            default=PAGE_LABELS[0],
            required=True,
            key="page",
            bind="query-params",
            width="content",
            wrap=True,
            size="large",
            label_visibility="collapsed",
        )
    return PAGE_BY_LABEL.get(chosen or PAGE_LABELS[0], "dashboard")


# --------------------------------------------------------------------------- sections
def render_dashboard(manager: TaskManager, employees: pd.DataFrame, config: Config) -> None:
    live_tasks = manager.tasks
    kpis = compute_kpis(live_tasks, employees, config)
    kpi_row([
        {"label": "Total tasks", "value": kpis["total_tasks"], "sub": f"{kpis['active_tasks']} active"},
        {"label": "Completed", "value": kpis["completed_tasks"], "sub": f"{kpis['completion_rate_pct']}% completion"},
        {"label": "Overdue", "value": kpis["overdue_tasks"], "sub": f"{kpis['due_soon_tasks']} due soon"},
        {"label": "SLA compliance", "value": f"{kpis['sla_compliance_rate_pct']}%",
         "sub": f"Target {config.sla_compliance_target_pct:.0f}%"},
        {"label": "On-time delivery", "value": f"{kpis['on_time_delivery_rate_pct']}%"},
        {"label": "Avg cycle time", "value": f"{kpis['avg_cycle_time_days']} d",
         "sub": "created to completed"},
        {"label": "Efficiency Index", "value": f"{kpis['operational_efficiency_index']}",
         "sub": "out of 100"},
        {"label": "Capacity health", "value": f"{kpis['capacity_health_score']}",
         "sub": "utilisation balance score"},
    ])

    section_title("Automated management observations")
    observation_cards(generate_observations(live_tasks, employees, config))

    section_title("Bottleneck score by department")
    dept = detect_department_bottlenecks(live_tasks, config)
    _card_chart(bottleneck_figure(dept, config.bottleneck_alert_score))

    section_title("Department performance")
    _card_table(dept)


def render_tasks(manager: TaskManager, employees: pd.DataFrame) -> None:
    live_tasks = manager.tasks
    section_title("Task register")
    with st.container(border=True):
        f1, f2 = st.columns(2)
        with f1:
            dept_filter = st.multiselect("Filter by department", sorted(live_tasks["department"].unique()))
        with f2:
            status_filter = st.multiselect("Filter by status", sorted(live_tasks["status"].unique()))
    view = live_tasks.copy()
    if dept_filter:
        view = view[view["department"].isin(dept_filter)]
    if status_filter:
        view = view[view["status"].isin(status_filter)]
    _card_table(view[[
        "task_id", "title", "department", "task_type", "assignee", "priority",
        "status", "due_date", "sla_hours", "is_overdue", "sla_delay_pct", "blocker",
    ]])

    c1, c2 = st.columns(2, gap="large")
    with c1:
        with st.container(border=True):
            section_title("Create a task")
            with st.form("create_task", clear_on_submit=True):
                title = st.text_input("Title", "Prepare vendor SLA review")
                dept = st.selectbox("Department", sorted(employees["department"].unique()))
                task_type = st.selectbox("Task type", sorted(live_tasks["task_type"].unique()))
                priority = st.selectbox("Priority", ["Critical", "High", "Medium", "Low"])
                estimate = st.number_input("Estimated hours", 1.0, 40.0, 4.0)
                auto = st.checkbox("Smart-assign by skill and capacity", value=True)
                if st.form_submit_button("Create task", type="primary", width="stretch") and title.strip():
                    try:
                        tid, _, reason = manager.create_task(
                            title=title.strip(), department=dept, task_type=task_type,
                            priority=priority, estimated_hours=estimate, auto_assign=auto,
                        )
                        st.success(f"Created {tid}. {reason}")
                    except Exception as exc:  # noqa: BLE001
                        st.error(str(exc))
    with c2:
        with st.container(border=True):
            section_title("Update task status")
            tid = st.selectbox("Task", live_tasks["task_id"].tolist())
            new_status = st.selectbox("New status", ["Backlog", "In Progress", "In Review", "Blocked", "Done"])
            if st.button("Apply status change", width="stretch"):
                manager.tasks = manager.update_status(tid, new_status)
                st.success(f"{tid} moved to {new_status}")
            section_title("Delayed workflows")
            _card_table(delayed_workflows(live_tasks))


def render_workforce(manager: TaskManager, employees: pd.DataFrame, config: Config) -> None:
    live_tasks = manager.tasks
    workload = compute_workload(live_tasks, employees, config)
    summary = workload_summary(workload, config)
    kpi_row([
        {"label": "Avg utilisation", "value": f"{summary['average_utilization_pct']}%"},
        {"label": "Overloaded", "value": summary["overloaded_count"]},
        {"label": "Underutilised", "value": summary["underutilized_count"]},
        {"label": "Capacity health", "value": f"{summary['capacity_health_score']}/100"},
    ])
    section_title("Workload distribution")
    _card_chart(workload_figure(workload))
    section_title("Employee load")
    _card_table(workload.drop(columns=["skill_set"]))
    section_title("Skill-aware redistribution recommendations")
    moves = recommend_redistribution(live_tasks, employees, workload, config)
    _card_table(pd.DataFrame(moves) if moves else pd.DataFrame({"status": ["No safe moves available"]}))


def render_sla(manager: TaskManager, config: Config) -> None:
    live_tasks = manager.tasks
    alerts = generate_alerts(live_tasks, config)
    sla = sla_summary(live_tasks)
    kpi_row([
        {"label": "SLA compliance", "value": f"{sla['sla_compliance_rate_pct']}%",
         "sub": f"Target {config.sla_compliance_target_pct:.0f}%"},
        {"label": "Breached tasks", "value": sla["sla_breached_count"]},
        {"label": "Level-3 escalations", "value": sla["level3_escalations"]},
        {"label": "Avg delay on breaches", "value": f"{sla['avg_delay_pct_of_breached']}%"},
    ])
    section_title("Escalation queue")
    _card_chart(escalation_figure(alerts))
    _card_table(alerts)


def render_bottlenecks(manager: TaskManager, config: Config) -> None:
    live_tasks = manager.tasks
    section_title("Department bottleneck ranking")
    _card_table(detect_department_bottlenecks(live_tasks, config))
    section_title("Recurring delays by task type")
    _card_table(detect_task_type_delays(live_tasks))
    flow = flow_efficiency(live_tasks)
    section_title("Process-cycle efficiency")
    kpi_row([
        {"label": "Avg cycle time", "value": f"{flow['avg_cycle_time_days']} d"},
        {"label": "Active work", "value": f"{flow['avg_processing_days']} d"},
        {"label": "Waiting / handoff", "value": f"{flow['avg_wait_days']} d"},
        {"label": "Cycle efficiency", "value": f"{flow['process_cycle_efficiency_pct']}%"},
    ])


def render_reports(manager: TaskManager, employees: pd.DataFrame, config: Config) -> None:
    live_tasks = manager.tasks
    section_title("Management report")
    with st.container(border=True):
        report_choice = st.radio(
            "Report type", ["Daily operational report", "Weekly management summary"], horizontal=True,
        )
        text = (generate_daily_report(live_tasks, employees, config)
                if report_choice.startswith("Daily")
                else generate_weekly_summary(live_tasks, employees, config))
        st.download_button(
            "Download report as Markdown", text, file_name="OpsVeyor Report.md",
            type="primary", width="stretch",
        )
    with st.container(border=True):
        st.markdown(text)

    section_title("Exportable tables")
    artifacts = build_artifacts(live_tasks, employees, config)
    with st.container(border=True):
        for name, df in artifacts.items():
            st.download_button(
                f"Download {name}.csv", df.to_csv(index=False),
                file_name=f"{name}.csv", key=f"dl_{name}", width="stretch",
            )


def render_simulation(manager: TaskManager, employees: pd.DataFrame, config: Config) -> None:
    live_tasks = manager.tasks
    section_title("What-if decision support")
    with st.container(border=True):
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

        if st.button("Run simulation", type="primary", width="stretch"):
            try:
                result = run_scenario(live_tasks, employees, scenario, config)
                st.success(result.verdict)
                for note in result.notes:
                    st.write("-", note)
                section_title("Before vs after")
                _card_table(result.comparison_table())
                section_title("Workforce impact")
                _card_table(result.workload_comparison)
            except Exception as exc:  # noqa: BLE001
                st.error(str(exc))


# --------------------------------------------------------------------------- app
def main() -> None:
    with st.sidebar:
        st.markdown(
            '<div style="font-size:1.28rem;font-weight:700;letter-spacing:-0.02em;margin:2px 0 2px">OpsVeyor</div>',
            unsafe_allow_html=True,
        )
        st.caption("Operations intelligence console")
        source = st.radio("Data source", ["Demo company", "Upload my file"], label_visibility="collapsed")
        st.divider()

        uploaded = employees_file = None
        if source == "Upload my file":
            uploaded = st.file_uploader("Tasks file — CSV or Excel", type=["csv", "xlsx", "xls"])
            employees_file = st.file_uploader("Employee roster (optional)", type=["csv", "xlsx", "xls"])
            st.download_button(
                "Download CSV template", template_csv(),
                file_name="OpsVeyor Task Template.csv", width="stretch",
            )
            st.caption("Column names from Sheets, Asana, Jira and Trello are matched automatically.")
            st.divider()

        default_date = DEMO_DATE if source == "Demo company" else date.today()
        as_of = st.date_input("Operations reference date", value=default_date, key=f"date_{source}")
        due_soon_days = st.number_input(
            "Due-soon warning window (days)", min_value=1, max_value=14, value=2,
        )
        st.caption("Thresholds and KPI weights live in `src/config.py`.")

    # ---- no upload yet: onboarding screen
    if source == "Upload my file" and uploaded is None:
        page_header(
            "OpsVeyor Operations Console",
            "Monitor work, capacity, SLAs and bottlenecks — and test management decisions before committing.",
            "No data loaded", "amber",
        )
        welcome_panel()
        st.stop()

    # ---- build data (with friendly validation errors)
    mapping_overrides: dict[str, str | None] = {}
    if source == "Upload my file":
        try:
            preview = read_upload(uploaded.name, uploaded.getvalue())
        except Exception as exc:  # noqa: BLE001
            st.error(f"Could not read that file: {exc}")
            st.stop()
        with st.expander("Column mapping (adjust only if auto-detection is wrong)", expanded=False):
            mapping_overrides = _mapping_editor(list(preview.columns))

    try:
        if source == "Demo company":
            config, raw_tasks, employees, source_label = _demo_data(as_of)
        else:
            config, raw_tasks, employees, source_label = _upload_data(
                uploaded, employees_file, mapping_overrides, as_of,
            )
        config = Config(as_of=as_of, due_soon_days=int(due_soon_days))
    except Exception as exc:  # noqa: BLE001
        st.error(
            "The file could not be validated against the OpsVeyor schema. "
            "Fix the highlighted issue or start from the CSV template."
        )
        st.exception(exc)
        st.stop()

    page_header(
        "OpsVeyor Operations Console",
        "One place to monitor, manage, automate and optimise daily operations.",
        source_label, "green" if source == "Demo company" else "accent",
    )

    signature = f"{source_label}|{as_of}|{due_soon_days}"
    if st.session_state.get("manager_signature") != signature:
        st.session_state.manager = TaskManager(raw_tasks, employees, config)
        st.session_state.manager_signature = signature
    manager: TaskManager = st.session_state.manager

    page = _section_navigation()
    if page == "dashboard":
        render_dashboard(manager, employees, config)
    elif page == "tasks":
        render_tasks(manager, employees)
    elif page == "workforce":
        render_workforce(manager, employees, config)
    elif page == "sla":
        render_sla(manager, config)
    elif page == "bottlenecks":
        render_bottlenecks(manager, config)
    elif page == "reports":
        render_reports(manager, employees, config)
    elif page == "simulation":
        render_simulation(manager, employees, config)

    st.markdown(
        '<div class="ov-foot">OpsVeyor · Operational intelligence prototype · '
        "Illustrative data unless you upload your own · Every metric is documented in docs/Metrics Dictionary.md</div>",
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
