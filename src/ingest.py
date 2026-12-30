"""Flexible ingestion for real-world task exports.

The bundled demo uses the exact OpsVeyor schema, but a normal manager exports
tasks from Google Sheets, Asana, Jira, Trello or Excel with different column
names. This module maps those headers onto the canonical OpsVeyor task schema
and derives a usable employee roster when no roster file exists.

Everything here is pure pandas so it can also be unit-tested without Streamlit.
"""

from __future__ import annotations

import io
import re

import pandas as pd

from src.config import PRIORITY_SLA_HOURS
from src.data import TASK_COLUMNS, validate_employees, validate_tasks

# Canonical field -> common column headers found in real exports.
COLUMN_ALIASES: dict[str, list[str]] = {
    "task_id": ["task_id", "id", "key", "issue key", "ticket id", "ticket", "ref", "reference", "work item id"],
    "title": ["title", "task title", "task", "task name", "subject", "summary", "name", "issue", "ticket title", "description", "work item"],
    "project": ["project", "project name", "initiative", "board", "project key"],
    "department": ["department", "team", "function", "unit", "group", "department team", "squad"],
    "task_type": ["task_type", "type", "category", "kind", "issue type", "ticket type", "work type", "request type"],
    "assignee": ["assignee", "assignee name", "owner", "assigned to", "responsible", "responsible person", "employee", "person", "agent", "current owner"],
    "priority": ["priority", "severity", "urgency", "priority level", "impact"],
    "status": ["status", "state", "stage", "column", "workflow status", "issue status", "ticket status"],
    "created_date": ["created_date", "created", "created at", "date created", "opened", "open date", "created time", "issue created"],
    "started_date": ["started_date", "started", "start date", "started at", "in progress since"],
    "due_date": ["due_date", "due", "due date", "deadline", "target date", "sla due", "end date", "due time", "expected finish"],
    "completed_date": ["completed_date", "completed", "closed", "resolved", "done date", "finish date", "closed at", "resolved at", "completion date"],
    "sla_hours": ["sla_hours", "sla", "sla hours", "target hours", "resolution hours", "sla target"],
    "estimated_hours": ["estimated_hours", "estimate", "estimated hours", "effort", "planned hours", "original estimate", "time estimate"],
    "actual_hours": ["actual_hours", "actual hours", "time spent", "logged hours", "actual effort"],
    "blocker": ["blocker", "blocked reason", "impediment", "blocked by", "blocking reason", "notes", "comments", "comment"],
}

STATUS_MAP = {
    "done": "Done", "complete": "Done", "completed": "Done", "closed": "Done",
    "resolved": "Done", "finished": "Done", "delivered": "Done",
    "in progress": "In Progress", "doing": "In Progress", "active": "In Progress",
    "started": "In Progress", "working": "In Progress", "in work": "In Progress",
    "in review": "In Review", "review": "In Review", "reviewing": "In Review",
    "testing": "In Review", "qa": "In Review", "pending review": "In Review",
    "blocked": "Blocked", "on hold": "Blocked", "waiting": "Blocked", "impeded": "Blocked",
    "backlog": "Backlog", "todo": "Backlog", "to do": "Backlog", "open": "Backlog",
    "new": "Backlog", "not started": "Backlog", "planned": "Backlog", "ready": "Backlog",
}

PRIORITY_MAP = {
    "critical": "Critical", "urgent": "Critical", "p0": "Critical", "blocker": "Critical", "highest": "Critical",
    "high": "High", "p1": "High", "major": "High",
    "medium": "Medium", "normal": "Medium", "p2": "Medium", "moderate": "Medium",
    "low": "Low", "p3": "Low", "p4": "Low", "minor": "Low", "trivial": "Low", "lowest": "Low",
}

REQUIRED_FIELDS = ["title", "assignee", "status", "due_date"]


def _normalise_header(value: object) -> str:
    return re.sub(r"[^a-z0-9]+", "", str(value).lower())


def suggest_mapping(columns: list[str]) -> dict[str, str | None]:
    """Return canonical_field -> uploaded column name using header aliases."""
    normalised = {_normalise_header(c): c for c in columns}
    mapping: dict[str, str | None] = {field: None for field in COLUMN_ALIASES}
    for field, aliases in COLUMN_ALIASES.items():
        for alias in aliases:
            key = _normalise_header(alias)
            if key in normalised:
                mapping[field] = normalised[key]
                break
    return mapping


def read_upload(filename: str, data: bytes) -> pd.DataFrame:
    """Read an uploaded CSV or Excel file into a DataFrame."""
    name = filename.lower()
    buffer = io.BytesIO(data)
    if name.endswith((".xlsx", ".xls")):
        return pd.read_excel(buffer)
    # Try UTF-8 first, then the common Windows encoding for CSV exports.
    try:
        return pd.read_csv(buffer)
    except UnicodeDecodeError:
        buffer.seek(0)
        return pd.read_csv(buffer, encoding="latin-1")


def _map_status(value: object) -> str:
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return "In Progress"
    text = str(value).strip().lower()
    if text in STATUS_MAP:
        return STATUS_MAP[text]
    for key, canonical in STATUS_MAP.items():
        if key in text:
            return canonical
    return "In Progress"


def _map_priority(value: object) -> str:
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return "Medium"
    text = str(value).strip().lower()
    return PRIORITY_MAP.get(text, "Medium")


def _is_blank(value: object) -> bool:
    if value is None:
        return True
    try:
        if pd.isna(value):
            return True
    except (TypeError, ValueError):
        pass
    return str(value).strip() == ""


def _clean(value: object) -> object:
    return "" if _is_blank(value) else value


def build_canonical_tasks(
    raw: pd.DataFrame,
    mapping: dict[str, str | None],
    as_of: pd.Timestamp,
) -> pd.DataFrame:
    """Convert a mapped upload into the validated OpsVeyor task schema."""
    rows: list[dict] = []
    as_of_ts = pd.Timestamp(as_of).normalize()

    def cell(row: pd.Series, field: str) -> object:
        col = mapping.get(field)
        if not col or col not in raw.columns:
            return None
        return row[col]

    for idx, (_, row) in enumerate(raw.iterrows(), start=1):
        title = cell(row, "title")
        title = str(title).strip() if not _is_blank(title) else f"Imported task {idx}"
        status = _map_status(cell(row, "status"))
        priority = _map_priority(cell(row, "priority"))

        created = cell(row, "created_date")
        due = cell(row, "due_date")
        completed = cell(row, "completed_date")
        started = cell(row, "started_date")

        created_ts = pd.Timestamp(created) if not _is_blank(created) else as_of_ts
        due_ts = pd.Timestamp(due) if not _is_blank(due) else created_ts + pd.Timedelta(days=7)
        completed_ts = pd.Timestamp(completed) if not _is_blank(completed) else None
        started_ts = pd.Timestamp(started) if not _is_blank(started) else None

        # Reconcile contradictory status/date combinations.
        if completed_ts is not None and status != "Done":
            status = "Done"
        if status == "Done" and completed_ts is None:
            completed_ts = as_of_ts
        if status != "Done":
            completed_ts = None
        if due_ts < created_ts:
            created_ts = due_ts

        sla = cell(row, "sla_hours")
        try:
            sla_hours = float(sla) if not _is_blank(sla) else float(PRIORITY_SLA_HOURS[priority])
        except (TypeError, ValueError):
            sla_hours = float(PRIORITY_SLA_HOURS[priority])

        estimate = cell(row, "estimated_hours")
        try:
            estimated = float(estimate) if not _is_blank(estimate) else 4.0
        except (TypeError, ValueError):
            estimated = 4.0

        task_id = cell(row, "task_id")
        task_id = str(task_id).strip() if not _is_blank(task_id) else f"IMP-{idx:04d}"

        rows.append({
            "task_id": task_id,
            "title": title,
            "project": str(_clean(cell(row, "project"))) or "Imported Operations",
            "department": str(_clean(cell(row, "department"))) or "General",
            "task_type": str(_clean(cell(row, "task_type"))) or "General",
            "assignee": str(_clean(cell(row, "assignee"))) or "Unassigned",
            "priority": priority,
            "status": status,
            "created_date": created_ts,
            "started_date": started_ts,
            "due_date": due_ts,
            "sla_hours": sla_hours,
            "estimated_hours": estimated,
            "actual_hours": cell(row, "actual_hours"),
            "completed_date": completed_ts,
            "blocker": str(_clean(cell(row, "blocker"))),
        })

    canonical = pd.DataFrame(rows, columns=TASK_COLUMNS)
    # validate_tasks expects strings for text columns and parses dates/numbers itself;
    # datetime objects pass through pd.Timestamp in parse_date.
    return validate_tasks(canonical)


def employees_from_tasks(tasks: pd.DataFrame, default_capacity: float = 40.0) -> pd.DataFrame:
    """Derive a roster (id, department, capacity, skills) from task assignees."""
    records = []
    for idx, (name, group) in enumerate(tasks.groupby("assignee", sort=True), start=1):
        departments = group["department"].mode()
        department = departments.iloc[0] if not departments.empty else "General"
        skills = "|".join(sorted({str(t) for t in group["task_type"] if str(t) != "General"})) or "General"
        records.append({
            "employee_id": f"E-{idx:02d}",
            "name": name,
            "department": department,
            "role": "Team Member",
            "capacity_hours_per_week": default_capacity,
            "skills": skills,
            "active": "True",
        })
    return validate_employees(pd.DataFrame(records))


def read_employees_upload(filename: str, data: bytes) -> pd.DataFrame:
    raw = read_upload(filename, data)
    return validate_employees(raw)


def template_csv() -> str:
    """A ready-to-fill OpsVeyor task template (header + one example row)."""
    sample = {
        "task_id": "T-0001",
        "title": "Example: resolve customer onboarding ticket",
        "project": "Customer Operations",
        "department": "Support",
        "task_type": "Ticket Resolution",
        "assignee": "Ayesha",
        "priority": "High",
        "status": "In Progress",
        "created_date": "2026-12-28",
        "started_date": "2026-12-28",
        "due_date": "2026-12-31",
        "sla_hours": "72",
        "estimated_hours": "4",
        "actual_hours": "",
        "completed_date": "",
        "blocker": "",
    }
    frame = pd.DataFrame([{col: sample.get(col, "") for col in TASK_COLUMNS}])
    return frame.to_csv(index=False)
