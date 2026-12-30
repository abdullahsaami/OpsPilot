"""Load, validate and enrich raw operational records.

This module is the single source of truth for derived fields. Every downstream
module consumes the output of :func:`enrich_tasks`, which guarantees that
"overdue", "SLA breached" and "active" mean the same thing everywhere.
"""

from __future__ import annotations

from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Iterable

import pandas as pd

from src.config import ACTIVE_STATUSES, Config, DEFAULT_CONFIG, VALID_PRIORITIES, VALID_STATUSES

TASK_COLUMNS = [
    "task_id", "title", "project", "department", "task_type", "assignee",
    "priority", "status", "created_date", "started_date", "due_date",
    "sla_hours", "estimated_hours", "actual_hours", "completed_date", "blocker",
]
EMPLOYEE_COLUMNS = [
    "employee_id", "name", "department", "role",
    "capacity_hours_per_week", "skills", "active",
]


class DataValidationError(ValueError):
    """Raised when an input operational dataset violates the schema."""


def parse_date(value) -> pd.Timestamp | None:
    """Parse an ISO date/datetime into a Timestamp, or return None if blank."""
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return None
    if isinstance(value, str) and not value.strip():
        return None
    try:
        ts = pd.Timestamp(value)
    except (ValueError, TypeError) as exc:
        raise DataValidationError(f"Invalid date value: {value!r}") from exc
    if pd.isna(ts):
        return None
    return ts.normalize()


def parse_number(value, field: str, allow_blank: bool = False) -> float | None:
    if value is None or (isinstance(value, float) and pd.isna(value)):
        if allow_blank:
            return None
        raise DataValidationError(f"Missing numeric value for {field}")
    if isinstance(value, str) and not value.strip():
        if allow_blank:
            return None
        raise DataValidationError(f"Missing numeric value for {field}")
    try:
        return float(value)
    except (ValueError, TypeError) as exc:
        raise DataValidationError(f"Invalid numeric value for {field}: {value!r}") from exc


def load_csv(path: str | Path, expected_columns: Iterable[str]) -> pd.DataFrame:
    file_path = Path(path)
    if not file_path.exists():
        raise FileNotFoundError(f"Dataset not found: {file_path}")
    df = pd.read_csv(file_path, dtype=str, keep_default_na=False)
    missing = set(expected_columns) - set(df.columns)
    if missing:
        raise DataValidationError(
            f"{file_path.name} is missing required columns: {', '.join(sorted(missing))}"
        )
    return df[list(expected_columns)].copy()


def load_tasks(path: str | Path) -> pd.DataFrame:
    """Load and validate the raw task register."""
    df = load_csv(path, TASK_COLUMNS)
    return validate_tasks(df)


def load_employees(path: str | Path) -> pd.DataFrame:
    """Load and validate the employee roster."""
    df = load_csv(path, EMPLOYEE_COLUMNS)
    return validate_employees(df)


def validate_tasks(df: pd.DataFrame) -> pd.DataFrame:
    """Check schema and business invariants; return a normalized copy."""
    issues: list[str] = []
    required = set(TASK_COLUMNS)
    missing = required - set(df.columns)
    if missing:
        raise DataValidationError(f"Missing task columns: {', '.join(sorted(missing))}")

    out = df[list(TASK_COLUMNS)].copy()
    out["task_id"] = out["task_id"].astype(str).str.strip()
    for col in ("title", "project", "department", "task_type", "assignee",
                "priority", "status", "blocker"):
        out[col] = out[col].fillna("").astype(str).str.strip()

    if out["task_id"].duplicated().any():
        dupes = out.loc[out["task_id"].duplicated(), "task_id"].tolist()
        issues.append(f"Duplicate task_id values: {dupes[:5]}")
    bad_status = set(out["status"]) - set(VALID_STATUSES)
    if bad_status:
        issues.append(f"Invalid status values: {sorted(bad_status)}")
    bad_priority = set(out["priority"]) - set(VALID_PRIORITIES)
    if bad_priority:
        issues.append(f"Invalid priority values: {sorted(bad_priority)}")
    for col in ("title", "department", "task_type", "assignee"):
        if (out[col] == "").any():
            issues.append(f"Blank values found in required column '{col}'")

    for col in ("created_date", "started_date", "due_date", "completed_date"):
        out[col] = out[col].map(parse_date)
    if out["created_date"].isna().any():
        issues.append("Blank or invalid created_date")
    if out["due_date"].isna().any():
        issues.append("Blank or invalid due_date")

    for col in ("sla_hours", "estimated_hours"):
        out[col] = out[col].map(lambda v: parse_number(v, col))
    out["actual_hours"] = out["actual_hours"].map(
        lambda v: parse_number(v, "actual_hours", allow_blank=True)
    )

    for col, series in out[["sla_hours", "estimated_hours", "actual_hours"]].items():
        if (series.dropna() <= 0).any():
            issues.append(f"Non-positive values found in '{col}'")
    if (out["due_date"] < out["created_date"]).any():
        issues.append("due_date is earlier than created_date for at least one task")

    done = out["status"] == "Done"
    if (done & out["completed_date"].isna()).any():
        issues.append("Completed task(s) missing completed_date")
    if ((~done) & out["completed_date"].notna()).any():
        issues.append("Non-completed task(s) have a completed_date")

    if issues:
        raise DataValidationError("Task validation failed:\n  - " + "\n  - ".join(issues))
    return out


def validate_employees(df: pd.DataFrame) -> pd.DataFrame:
    """Check roster schema and return a normalized copy."""
    required = set(EMPLOYEE_COLUMNS)
    missing = required - set(df.columns)
    if missing:
        raise DataValidationError(f"Missing employee columns: {', '.join(sorted(missing))}")

    out = df[list(EMPLOYEE_COLUMNS)].copy()
    for col in ("employee_id", "name", "department", "role", "skills", "active"):
        out[col] = out[col].fillna("").astype(str).str.strip()
    out["capacity_hours_per_week"] = out["capacity_hours_per_week"].map(
        lambda v: parse_number(v, "capacity_hours_per_week")
    )
    issues = []
    if out["employee_id"].duplicated().any():
        issues.append("Duplicate employee_id values")
    if (out["name"] == "").any():
        issues.append("Blank employee name")
    if (out["capacity_hours_per_week"] <= 0).any():
        issues.append("Non-positive capacity_hours_per_week")
    if not set(out["active"].str.lower()).issubset({"true", "false", "1", "0"}):
        issues.append("Invalid 'active' flag (expected True/False)")
    if issues:
        raise DataValidationError("Employee validation failed:\n  - " + "\n  - ".join(issues))
    out["active"] = out["active"].str.lower().isin({"true", "1"})
    out["skill_set"] = out["skills"].map(lambda s: {x.strip() for x in s.split("|") if x.strip()})
    return out


def check_referential_integrity(tasks: pd.DataFrame, employees: pd.DataFrame) -> None:
    """Ensure every task assignee exists in the active employee roster."""
    known = set(employees.loc[employees["active"], "name"])
    unknown = sorted(set(tasks["assignee"]) - known)
    if unknown:
        raise DataValidationError(f"Tasks assigned to unknown or inactive employees: {unknown}")


def enrich_tasks(
    tasks: pd.DataFrame,
    employees: pd.DataFrame | None = None,
    config: Config = DEFAULT_CONFIG,
) -> pd.DataFrame:
    """Add all derived operational flags and timings to a validated task frame.

    Definitions (calendar hours/days; see docs/Metrics Dictionary.md):
      * is_done          : status == 'Done'
      * is_active        : status in ACTIVE_STATUSES
      * days_to_due      : (due_date - as_of).days  (negative => overdue)
      * is_overdue       : active AND days_to_due < 0
      * is_due_soon      : active AND 0 <= days_to_due <= due_soon_days
      * elapsed_hours    : (as_of - created_date).days * 24
      * resolution_hours : (completed_date - created_date).days * 24
      * sla_hours_clock  : elapsed_hours for open tasks, resolution_hours for done
      * sla_breached     : sla_hours_clock > sla_hours
      * sla_delay_pct    : max(0, (sla_hours_clock - sla_hours) / sla_hours * 100)
      * cycle_time_days  : (completed_date - created_date).days for done tasks
      * age_days         : (as_of - created_date).days
      * queue_days       : (started_date - created_date).days when started
    """
    df = tasks.copy()
    for col in ("created_date", "started_date", "due_date", "completed_date"):
        df[col] = pd.to_datetime(df[col], errors="coerce")
    for col in ("sla_hours", "estimated_hours", "actual_hours"):
        df[col] = pd.to_numeric(df[col], errors="coerce")
    as_of = pd.Timestamp(config.as_of).normalize()
    done = df["status"] == "Done"

    df["is_done"] = done
    df["is_active"] = df["status"].isin(ACTIVE_STATUSES)
    df["is_blocked"] = df["status"] == "Blocked"

    df["days_to_due"] = (df["due_date"] - as_of).dt.days
    df["age_days"] = (as_of - df["created_date"]).dt.days
    df["is_overdue"] = df["is_active"] & (df["days_to_due"] < 0)
    df["overdue_days"] = 0
    df.loc[df["is_overdue"], "overdue_days"] = -df.loc[df["is_overdue"], "days_to_due"]
    df["is_due_soon"] = df["is_active"] & (df["days_to_due"] >= 0) & (df["days_to_due"] <= config.due_soon_days)

    df["elapsed_hours"] = df["age_days"] * 24
    df["resolution_hours"] = (df["completed_date"] - df["created_date"]).dt.days * 24
    df["sla_hours_clock"] = df["resolution_hours"].where(done, df["elapsed_hours"])
    df["sla_breached"] = df["sla_hours_clock"] > df["sla_hours"]
    df["sla_compliant"] = ~df["sla_breached"]
    df["sla_delay_pct"] = (
        ((df["sla_hours_clock"] - df["sla_hours"]).clip(lower=0) / df["sla_hours"]) * 100
    ).round(1)

    df["cycle_time_days"] = (df["completed_date"] - df["created_date"]).dt.days
    df["on_time_delivery"] = done & (df["completed_date"] <= df["due_date"])
    df["queue_days"] = (df["started_date"] - df["created_date"]).dt.days
    df["completed_in_window"] = done & (df["completed_date"] > as_of - timedelta(days=config.throughput_window_days)) \
        & (df["completed_date"] <= as_of)
    df["priority_rank"] = df["priority"].map({"Critical": 4, "High": 3, "Medium": 2, "Low": 1})

    if employees is not None:
        check_referential_integrity(df, employees)
        df["department"] = df["department"].astype(str)
    return df
