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

import html as html_lib
import io
import tempfile
from datetime import date, datetime
from pathlib import Path

import pandas as pd
import streamlit as st

from src.bottlenecks import detect_department_bottlenecks, detect_task_type_delays, flow_efficiency
from src.charts import bottleneck_figure, escalation_figure, workload_figure
from src.config import Config
from src.data import TASK_COLUMNS, VALID_PRIORITIES, VALID_STATUSES, load_employees, load_tasks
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
    "08 Approvals",
    "09 Calendar",
]
PAGE_BY_LABEL = {
    "01 Dashboard": "dashboard",
    "02 Tasks & Workflows": "tasks",
    "03 Workforce": "workforce",
    "04 SLA & Deadlines": "sla",
    "05 Bottlenecks": "bottlenecks",
    "06 Reports": "reports",
    "07 Simulation": "simulation",
    "08 Approvals": "approvals",
    "09 Calendar": "calendar",
}


class _BytesUpload:
    """Minimal uploaded-file stand-in rebuilt from session bytes (Focus mode)."""

    def __init__(self, name: str, data: bytes):
        self.name = name
        self._data = data

    def getvalue(self) -> bytes:
        return self._data


def _log_activity(action: str, detail: str = "") -> None:
    """Keep a small in-session operations log (latest 50 actions)."""
    log = st.session_state.setdefault("activity_log", [])
    log.append({
        "Time": datetime.now().strftime("%H:%M:%S"),
        "Action": action,
        "Detail": detail,
    })
    st.session_state["activity_log"] = log[-50:]


def _stored_upload(name_key: str, data_key: str) -> _BytesUpload | None:
    name = st.session_state.get(name_key)
    data = st.session_state.get(data_key)
    if name and data:
        return _BytesUpload(str(name), bytes(data))
    return None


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


def _merge_task_edits(base: pd.DataFrame, edited: pd.DataFrame, drop_missing: bool) -> pd.DataFrame:
    """Merge spreadsheet edits back onto the full task register safely."""
    from src.data import TASK_COLUMNS

    merged: dict[str, dict] = {}
    for _, row in base[TASK_COLUMNS].iterrows():
        merged[str(row["task_id"])] = row.to_dict()

    def _blank(value) -> bool:
        if value is None:
            return True
        try:
            if pd.isna(value):
                return True
        except (TypeError, ValueError):
            pass
        return str(value).strip() == ""

    numeric_ids = []
    for task_id in merged:
        digits = "".join(ch for ch in str(task_id) if ch.isdigit())
        if digits:
            numeric_ids.append(int(digits))
    next_num = (max(numeric_ids) + 1) if numeric_ids else 1

    edited_ids: set[str] = set()
    for _, row in edited.iterrows():
        record = {col: row.get(col, "") for col in TASK_COLUMNS}
        task_id = record.get("task_id")
        if _blank(task_id):
            task_id = f"T-{next_num}"
            next_num += 1
        task_id = str(task_id).strip()
        record["task_id"] = task_id
        for col in ("project", "department", "task_type", "assignee"):
            if _blank(record.get(col)):
                record[col] = "General" if col != "assignee" else "Unassigned"
        if _blank(record.get("title")):
            record["title"] = "Imported task"
        if _blank(record.get("status")):
            record["status"] = "In Progress"
        if _blank(record.get("priority")):
            record["priority"] = "Medium"
        merged[task_id] = record
        edited_ids.add(task_id)

    if drop_missing:
        for task_id in [key for key in merged if key not in edited_ids]:
            del merged[task_id]
    return pd.DataFrame(list(merged.values()), columns=TASK_COLUMNS)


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


def _load_blank_template() -> None:
    """Start a blank workspace from the OpsVeyor template and open the editor."""
    st.session_state["uploaded_tasks_name"] = "OpsVeyor Blank Template.csv"
    st.session_state["uploaded_tasks_data"] = template_csv().encode("utf-8")
    st.session_state.pop("uploaded_roster_name", None)
    st.session_state.pop("uploaded_roster_data", None)
    st.session_state["source_choice"] = "Upload my file"
    st.session_state["entered"] = True
    st.session_state["page"] = "02 Tasks & Workflows"
    try:
        st.query_params["page"] = "02 Tasks & Workflows"
    except Exception:  # noqa: BLE001
        pass
    _log_activity("Blank workspace created", "Started from the OpsVeyor template")
    st.rerun()


def _start_gate() -> None:
    """First-open choice screen: explore the demo or upload real work."""
    page_header(
        "OpsVeyor Operations Console",
        "Choose how to start. Explore the SADA demo company, or upload your own task export.",
        "Start", "accent",
    )
    left, right = st.columns(2, gap="large")
    with left:
        with st.container(border=True):
            st.markdown(
                '<div style="font-family:Georgia,serif;font-size:1.25rem;font-weight:650;'
                'color:#2A251D;margin-bottom:6px">Explore the demo company</div>'
                '<div style="color:#756C5D;font-size:.92rem;line-height:1.55">'
                "SADA is a fictional 20-person services business with 189 tasks, "
                "14 overdue items, an overloaded Support lead and a clear department "
                "bottleneck. Perfect for a two-minute tour.</div>",
                unsafe_allow_html=True,
            )
            if st.button("Explore demo company", type="primary", width="stretch", key="choose_demo"):
                st.session_state["source_choice"] = "Demo company"
                st.session_state["entered"] = True
                st.rerun()
    with right:
        with st.container(border=True):
            st.markdown(
                '<div style="font-family:Georgia,serif;font-size:1.25rem;font-weight:650;'
                'color:#2A251D;margin-bottom:6px">Upload my file</div>'
                '<div style="color:#756C5D;font-size:.92rem;line-height:1.55">'
                "Drop a CSV or Excel export from Google Sheets, Excel, Asana, Jira or "
                "Trello. Columns are mapped automatically and the roster is inferred "
                "when you do not upload one.</div>",
                unsafe_allow_html=True,
            )
            if st.button("Upload my file", width="stretch", key="choose_upload"):
                st.session_state["source_choice"] = "Upload my file"
                st.session_state["entered"] = True
                st.rerun()
            if st.button("Start from blank template", width="stretch", key="choose_blank"):
                _load_blank_template()
            st.download_button(
                "Download CSV template", template_csv(),
                file_name="OpsVeyor Task Template.csv", width="stretch",
            )
    st.caption("Files are processed in your browser session and are not stored by the app.")


def _toolbar() -> None:
    """Slim top ribbon: full-screen focus toggle and view reset.

    Full screen here is a reliable native focus mode: it hides the sidebar and
    expands the card workspace to the full browser width on every device,
    without depending on embedded-script fullscreen permissions.
    """
    with st.container(border=True):
        c1, c2 = st.columns([1.2, 1.2], gap="small")
        focus = bool(st.session_state.get("focus_mode"))
        with c1:
            if st.button("Exit full screen" if focus else "Full screen", width="stretch", key="toggle_focus"):
                st.session_state["focus_mode"] = not focus
                st.rerun()
        with c2:
            if st.button("Reset view", width="stretch", key="reset_view"):
                st.query_params.clear()
                st.session_state["page"] = PAGE_LABELS[0]
                st.rerun()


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

    section_title("Session activity")
    activity = st.session_state.get("activity_log", [])
    if activity:
        _card_table(pd.DataFrame(list(reversed(activity))))
    else:
        st.info("Actions you take in this session (create, edit, approve, save) will appear here.")


def render_tasks(manager: TaskManager, employees: pd.DataFrame, config: Config) -> None:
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
    section_title("Edit tasks — spreadsheet view")
    editor_source = view[TASK_COLUMNS].copy()
    for col in ("created_date", "started_date", "due_date", "completed_date"):
        editor_source[col] = pd.to_datetime(editor_source[col], errors="coerce").map(
            lambda v: None if pd.isna(v) else pd.Timestamp(v).date()
        )
    assignee_options = sorted(set(employees["name"]) | set(live_tasks["assignee"].dropna().unique()))
    column_config = {
        "task_id": st.column_config.TextColumn("Task ID", disabled=True),
        "title": st.column_config.TextColumn("Title", width="large"),
        "project": st.column_config.TextColumn("Project"),
        "department": st.column_config.SelectboxColumn(
            "Department", options=sorted(live_tasks["department"].dropna().unique()) or ["General"]),
        "task_type": st.column_config.SelectboxColumn(
            "Task type", options=sorted(live_tasks["task_type"].dropna().unique()) or ["General"]),
        "assignee": st.column_config.SelectboxColumn("Assignee", options=assignee_options),
        "priority": st.column_config.SelectboxColumn("Priority", options=list(VALID_PRIORITIES)),
        "status": st.column_config.SelectboxColumn("Status", options=list(VALID_STATUSES)),
        "created_date": st.column_config.DateColumn("Created", format="YYYY-MM-DD"),
        "started_date": st.column_config.DateColumn("Started", format="YYYY-MM-DD"),
        "due_date": st.column_config.DateColumn("Due date", format="YYYY-MM-DD"),
        "completed_date": st.column_config.DateColumn("Completed", format="YYYY-MM-DD"),
        "sla_hours": st.column_config.NumberColumn("SLA hours", min_value=0, step=1),
        "estimated_hours": st.column_config.NumberColumn("Est. hours", min_value=0, step=0.5),
        "actual_hours": st.column_config.NumberColumn("Actual hours", min_value=0, step=0.5),
        "blocker": st.column_config.TextColumn("Blocker", width="large"),
    }
    drop_missing = not dept_filter and not status_filter
    revision = int(st.session_state.get("manager_revision", 0))
    version = int(st.session_state.get("data_version", 0))
    with st.container(border=True):
        edited = st.data_editor(
            editor_source,
            key=f"task_editor_{revision}_{version}_{dept_filter}_{status_filter}",
            column_config=column_config,
            hide_index=True,
            width="stretch",
            num_rows="dynamic",
            height=430,
        )
    try:
        merged_download = _merge_task_edits(
            live_tasks[TASK_COLUMNS], edited, drop_missing=drop_missing)
    except Exception:  # noqa: BLE001
        merged_download = None

    with st.container(border=True):
        b1, b2, b3 = st.columns(3, gap="small")
        with b1:
            if st.button("Save edits", type="primary", width="stretch", key="save_task_edits"):
                try:
                    merged = _merge_task_edits(
                        live_tasks[TASK_COLUMNS], edited, drop_missing=drop_missing)
                    new_manager = TaskManager(merged, employees, config)
                    next_version = int(st.session_state.get("data_version", 0)) + 1
                    st.session_state["data_version"] = next_version
                    st.session_state["manager"] = new_manager
                    base_signature = st.session_state.get("manager_base_signature", "")
                    st.session_state["manager_signature"] = f"{base_signature}|v{next_version}"
                    st.session_state["saved_notice"] = True
                    _log_activity("Edits saved", "Task spreadsheet saved for this session")
                    st.rerun()
                except Exception as exc:  # noqa: BLE001
                    st.error(f"Edits could not be saved: {exc}")
        with b2:
            st.download_button(
                "Download edited CSV",
                merged_download.to_csv(index=False) if merged_download is not None else "",
                file_name="OpsVeyor Tasks Edited.csv",
                disabled=merged_download is None,
                width="stretch",
                key="download_edited_tasks",
            )
        with b3:
            if st.button("Reset data", width="stretch", key="reset_task_data"):
                st.session_state["data_version"] = 0
                st.session_state.pop("manager_signature", None)
                _log_activity("Data reset", "Returned to the loaded source data")
                st.rerun()
    st.caption(
        "Edit cells directly, add rows at the bottom, then Save edits. "
        "Row deletions apply only when filters are clear. "
        "Downloads keep your copy; session edits are not stored on the server."
    )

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
                        _log_activity("Task created", f"{tid} · {title.strip()}")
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
                _log_activity("Task updated", f"{tid} moved to {new_status}")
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
    workforce_display = workload.drop(columns=["skill_set"]).copy()
    workforce_display.insert(
        4, "Skills", workload["skill_set"].map(lambda s: ", ".join(sorted(s))))
    _card_table(workforce_display)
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


def render_approvals(manager: TaskManager, config: Config) -> None:
    live_tasks = manager.tasks
    review = live_tasks[live_tasks["status"] == "In Review"].sort_values(
        ["sla_delay_pct", "due_date"], ascending=[False, True]
    )
    kpi_row([
        {"label": "Awaiting review", "value": len(review)},
        {"label": "Overdue in review", "value": int(review["is_overdue"].sum()) if len(review) else 0},
        {"label": "Critical or high", "value": int(review["priority"].isin(["Critical", "High"]).sum()) if len(review) else 0},
        {"label": "Avg SLA delay", "value": f"{float(review['sla_delay_pct'].mean()):.0f}%" if len(review) else "0%"},
    ])
    section_title("Review queue")
    if review.empty:
        st.info("Nothing is waiting in review right now.")
        return
    _card_table(review[[
        "task_id", "title", "assignee", "department", "priority",
        "due_date", "sla_delay_pct", "blocker",
    ]])

    section_title("Review actions")
    for _, task in review.iterrows():
        with st.container(border=True):
            st.markdown(
                f"<b>{html_lib.escape(str(task['title']))}</b> · {html_lib.escape(str(task['task_id']))}<br>"
                f"<span style='color:#756C5D;font-size:.85rem'>"
                f"{html_lib.escape(str(task['assignee']))} · {html_lib.escape(str(task['department']))} · "
                f"Priority {html_lib.escape(str(task['priority']))} · Due {str(task['due_date'])[:10]} · "
                f"SLA delay {float(task['sla_delay_pct']):g}%</span>",
                unsafe_allow_html=True,
            )
            c1, c2 = st.columns(2, gap="small")
            with c1:
                if st.button("Approve", type="primary", width="stretch", key=f"approve_{task['task_id']}"):
                    manager.tasks = manager.update_status(str(task["task_id"]), "Done")
                    _log_activity("Task approved", str(task["task_id"]))
                    st.rerun()
            with c2:
                if st.button("Return to progress", width="stretch", key=f"return_{task['task_id']}"):
                    manager.tasks = manager.update_status(str(task["task_id"]), "In Progress")
                    _log_activity("Task returned", f"{task['task_id']} sent back to progress")
                    st.rerun()


def render_calendar(manager: TaskManager, config: Config) -> None:
    live_tasks = manager.tasks
    active = live_tasks[live_tasks["is_active"]]
    today = active[active["days_to_due"] == 0]
    week = active[(active["days_to_due"] >= 0) & (active["days_to_due"] <= 6)]
    fortnight = active[(active["days_to_due"] >= 0) & (active["days_to_due"] <= 13)].sort_values(
        ["due_date", "priority", "title"]
    )
    overdue = active[active["is_overdue"]].sort_values(
        ["overdue_days", "sla_delay_pct"], ascending=[False, False]
    )
    kpi_row([
        {"label": "Due today", "value": len(today)},
        {"label": "Due in next 7 days", "value": len(week), "sub": "including today"},
        {"label": "Due in next 14 days", "value": len(fortnight)},
        {"label": "Overdue now", "value": len(overdue), "sub": "needs action first"},
    ])

    section_title(f"Upcoming deadlines — next 14 days from {config.as_of.isoformat()}")
    if fortnight.empty:
        st.info("No active deadlines in the next 14 days.")
    else:
        _card_table(fortnight[[
            "due_date", "title", "assignee", "department", "priority",
            "status", "days_to_due", "sla_delay_pct",
        ]])

    section_title("Overdue right now")
    if overdue.empty:
        st.info("Nothing is overdue right now.")
    else:
        _card_table(overdue[[
            "task_id", "title", "assignee", "department", "priority",
            "status", "due_date", "overdue_days", "sla_delay_pct", "blocker",
        ]])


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


def _excel_bytes(artifacts: dict[str, pd.DataFrame]) -> bytes:
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        for name, df in artifacts.items():
            df.to_excel(writer, sheet_name=name[:31], index=False)
    return buffer.getvalue()


def _pdf_bytes(daily_text: str, artifacts: dict[str, pd.DataFrame], config: Config) -> bytes:
    from src.reporting import export_pdf

    kpis = artifacts["KPIs"].iloc[0].to_dict()
    tmp = tempfile.NamedTemporaryFile(suffix=".pdf", delete=False)
    tmp.close()
    path = Path(tmp.name)
    try:
        export_pdf(daily_text, kpis, artifacts["Observations"], path, config)
        return path.read_bytes()
    finally:
        try:
            path.unlink()
        except OSError:
            pass


def render_reports(manager: TaskManager, employees: pd.DataFrame, config: Config) -> None:
    live_tasks = manager.tasks
    artifacts = build_artifacts(live_tasks, employees, config)
    section_title("Management report")
    with st.container(border=True):
        report_choice = st.radio(
            "Report type", ["Daily operational report", "Weekly management summary"], horizontal=True,
        )
        text = (generate_daily_report(live_tasks, employees, config)
                if report_choice.startswith("Daily")
                else generate_weekly_summary(live_tasks, employees, config))
        d1, d2, d3 = st.columns(3, gap="small")
        with d1:
            st.download_button(
                "Download Markdown", text, file_name="OpsVeyor Report.md",
                type="primary", width="stretch", key="dl_report_md",
            )
        with d2:
            st.download_button(
                "Download Excel", _excel_bytes(artifacts), file_name="OpsVeyor Report.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                width="stretch", key="dl_report_xlsx",
            )
        with d3:
            st.download_button(
                "Download PDF brief", _pdf_bytes(text, artifacts, config),
                file_name="OpsVeyor Executive Brief.pdf", mime="application/pdf",
                width="stretch", key="dl_report_pdf",
            )
    with st.container(border=True):
        st.markdown(text)

    section_title("Exportable tables")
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
def _entry_active() -> bool:
    """True once the visitor picks Demo/Upload, or arrives via a ?page= deep link."""
    if st.session_state.get("entered"):
        return True
    try:
        if st.query_params.get("page"):
            st.session_state["entered"] = True
            return True
    except Exception:  # noqa: BLE001
        pass
    return False


def _render_sidebar(entered: bool):
    """Render sidebar controls unless in Focus mode or before the start choice.

    Uploaded bytes are mirrored into session state so Focus mode (which hides
    the sidebar) never loses the selected file.
    """
    focus = bool(st.session_state.get("focus_mode"))
    source = st.session_state.get("source_choice", "Demo company")
    uploaded = _stored_upload("uploaded_tasks_name", "uploaded_tasks_data")
    employees_file = _stored_upload("uploaded_roster_name", "uploaded_roster_data")
    default_date = DEMO_DATE if source == "Demo company" else date.today()
    stored_date = st.session_state.get(f"date_{source}", default_date)
    if isinstance(stored_date, str):
        try:
            stored_date = date.fromisoformat(stored_date)
        except ValueError:
            stored_date = default_date
    as_of = stored_date
    try:
        due_soon_days = int(st.session_state.get("due_soon_days", 2))
    except (TypeError, ValueError):
        due_soon_days = 2

    def _setting(key: str, default: float) -> float:
        try:
            return float(st.session_state.get(key, default))
        except (TypeError, ValueError):
            return float(default)

    settings = {
        "due_soon_days": due_soon_days,
        "sla_compliance_target_pct": _setting("set_sla_target", 90.0),
        "target_utilization_pct": _setting("set_target_util", 85.0),
        "target_cycle_days": _setting("set_target_cycle", 5.0),
        "bottleneck_alert_score": _setting("set_bottleneck_threshold", 35.0),
    }

    if focus or not entered:
        return source, uploaded, employees_file, as_of, due_soon_days, settings

    with st.sidebar:
        st.markdown(
            '<div style="font-size:1.28rem;font-weight:700;letter-spacing:-0.02em;margin:2px 0 2px">OpsVeyor</div>',
            unsafe_allow_html=True,
        )
        st.caption("Operations intelligence console")
        source = st.radio(
            "Data source", ["Demo company", "Upload my file"],
            key="source_choice", label_visibility="collapsed",
        )
        uploaded = _stored_upload("uploaded_tasks_name", "uploaded_tasks_data")
        employees_file = _stored_upload("uploaded_roster_name", "uploaded_roster_data")
        st.divider()
        section_title("Settings")

        if source == "Upload my file":
            uploaded_widget = st.file_uploader("Tasks file — CSV or Excel", type=["csv", "xlsx", "xls"])
            if uploaded_widget is not None:
                st.session_state["uploaded_tasks_name"] = uploaded_widget.name
                st.session_state["uploaded_tasks_data"] = uploaded_widget.getvalue()
                uploaded = uploaded_widget
            elif uploaded is not None:
                st.caption(f"Loaded: {uploaded.name}")
            roster_widget = st.file_uploader("Employee roster (optional)", type=["csv", "xlsx", "xls"])
            if roster_widget is not None:
                st.session_state["uploaded_roster_name"] = roster_widget.name
                st.session_state["uploaded_roster_data"] = roster_widget.getvalue()
                employees_file = roster_widget
            st.download_button(
                "Download CSV template", template_csv(),
                file_name="OpsVeyor Task Template.csv", width="stretch",
            )
            if st.button("Start from blank template", width="stretch", key="blank_from_sidebar"):
                _load_blank_template()
            st.caption("Column names from Sheets, Asana, Jira and Trello are matched automatically.")
            st.divider()

        default_date = DEMO_DATE if source == "Demo company" else date.today()
        as_of = st.date_input("Operations reference date", value=default_date, key=f"date_{source}")
        due_soon_days = st.number_input(
            "Due-soon warning window (days)", min_value=1, max_value=14, value=2,
            key="due_soon_days",
        )
        sla_target = st.number_input(
            "SLA compliance target (%)", min_value=50.0, max_value=100.0, value=90.0, step=1.0,
            key="set_sla_target",
        )
        target_util = st.number_input(
            "Target utilisation (%)", min_value=50.0, max_value=100.0, value=85.0, step=1.0,
            key="set_target_util",
        )
        bottleneck_threshold = st.number_input(
            "Bottleneck alert score", min_value=0.0, max_value=100.0, value=35.0, step=1.0,
            key="set_bottleneck_threshold",
        )
        target_cycle = st.number_input(
            "Target cycle time (days)", min_value=1.0, max_value=30.0, value=5.0, step=0.5,
            key="set_target_cycle",
        )
        settings = {
            "due_soon_days": int(due_soon_days),
            "sla_compliance_target_pct": float(sla_target),
            "target_utilization_pct": float(target_util),
            "target_cycle_days": float(target_cycle),
            "bottleneck_alert_score": float(bottleneck_threshold),
        }
        st.caption("Thresholds and KPI weights live in `src/config.py`.")
    return source, uploaded, employees_file, as_of, due_soon_days, settings


def main() -> None:
    entered = _entry_active()
    source, uploaded, employees_file, as_of, due_soon_days, settings = _render_sidebar(entered)

    if not entered:
        _start_gate()
        st.stop()

    # ---- no upload yet: onboarding screen
    if source == "Upload my file" and uploaded is None:
        page_header(
            "OpsVeyor Operations Console",
            "Monitor work, capacity, SLAs and bottlenecks — and test management decisions before committing.",
            "No data loaded", "amber",
        )
        welcome_panel()
        if st.button("Start from blank template", type="primary", width="stretch", key="blank_from_onboarding"):
            _load_blank_template()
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
        config = Config(
            as_of=as_of,
            due_soon_days=int(settings["due_soon_days"]),
            sla_compliance_target_pct=float(settings["sla_compliance_target_pct"]),
            target_utilization_pct=float(settings["target_utilization_pct"]),
            target_cycle_days=float(settings["target_cycle_days"]),
            bottleneck_alert_score=float(settings["bottleneck_alert_score"]),
        )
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

    _toolbar()

    data_version = int(st.session_state.get("data_version", 0))
    base_signature = (
        f"{source_label}|{as_of}|{settings['due_soon_days']}|"
        f"{settings['sla_compliance_target_pct']}|{settings['target_utilization_pct']}|"
        f"{settings['target_cycle_days']}|{settings['bottleneck_alert_score']}"
    )
    signature = f"{base_signature}|v{data_version}"
    st.session_state["manager_base_signature"] = base_signature
    if st.session_state.get("manager_signature") != signature:
        st.session_state.manager = TaskManager(raw_tasks, employees, config)
        st.session_state.manager_signature = signature
        st.session_state["manager_revision"] = int(st.session_state.get("manager_revision", 0)) + 1
        _log_activity("Data loaded", source_label)
    manager: TaskManager = st.session_state.manager

    if st.session_state.pop("saved_notice", False):
        st.success("Edits saved for this session. Download the edited CSV to keep a copy.")

    page = _section_navigation()
    if page == "dashboard":
        render_dashboard(manager, employees, config)
    elif page == "tasks":
        render_tasks(manager, employees, config)
    elif page == "workforce":
        render_workforce(manager, employees, config)
    elif page == "sla":
        render_sla(manager, config)
    elif page == "approvals":
        render_approvals(manager, config)
    elif page == "calendar":
        render_calendar(manager, config)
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
