"""Generate the deterministic OpsPilot demo company dataset.

The demo company ("Northstar Services") has 20 employees across 5 departments,
110 completed tasks and 79 active tasks. The data is intentionally designed with
realistic operational pathologies so every detection rule can be demonstrated:

* Support is a department bottleneck (longest cycle times, highest overdue rate).
* Ayesha Khan holds 15 active tasks (overloaded) while Liam Carter holds 4
  short tasks (underutilized) — a skill-compatible redistribution exists.
* Exactly 14 active tasks are overdue; several more are approaching their SLA.
* 4 active tasks are blocked on external dependencies.

Run from the repository root:
    python data/generate_sample_data.py

All random choices use a fixed seed so results are reproducible and every
number in the demo reports can be audited.
"""

from __future__ import annotations

import csv
import random
from datetime import date, timedelta
from pathlib import Path

AS_OF = date(2026, 12, 30)
SEED = 42
DATA_DIR = Path(__file__).resolve().parent

# (id, name, department, role, weekly capacity hours, skills)
EMPLOYEES = [
    ("E-01", "Ayesha Khan", "Support", "Support Lead", 40, "Ticket Resolution|Customer Onboarding|Escalation Handling"),
    ("E-02", "Omar Farooq", "Support", "Support Specialist", 40, "Ticket Resolution|Escalation Handling"),
    ("E-03", "Sana Malik", "Support", "Support Specialist", 36, "Ticket Resolution|Customer Onboarding"),
    ("E-04", "Bilal Ahmed", "Support", "Support Specialist", 36, "Ticket Resolution|Vendor Follow-up"),
    ("E-05", "Hira Nadeem", "Support", "Quality Reviewer", 32, "Ticket Resolution|Quality Review"),
    ("E-06", "Zainab Ali", "Operations", "Operations Manager", 40, "Process Improvement|Vendor Follow-up|Reporting"),
    ("E-07", "Hamza Tariq", "Operations", "Operations Analyst", 40, "Reporting|Process Improvement|Ticket Resolution"),
    ("E-08", "Fatima Noor", "Operations", "Coordinator", 36, "Vendor Follow-up|Customer Onboarding|Ticket Resolution"),
    ("E-09", "Usman Raza", "Operations", "Coordinator", 36, "Vendor Follow-up|Reporting"),
    ("E-10", "Mariam Siddiqui", "Engineering", "Engineering Lead", 40, "Bug Fix|Deployment|Technical Investigation"),
    ("E-11", "Daniel Chen", "Engineering", "Backend Engineer", 40, "Bug Fix|Deployment|Process Improvement"),
    ("E-12", "Priya Patel", "Engineering", "Frontend Engineer", 36, "Bug Fix|Customer Onboarding"),
    ("E-13", "Yusuf Hassan", "Engineering", "DevOps Engineer", 40, "Deployment|Technical Investigation"),
    ("E-14", "Nadia Karim", "Sales", "Account Executive", 40, "Customer Onboarding|Client Proposal|Vendor Follow-up"),
    ("E-15", "Alex Morgan", "Sales", "Account Executive", 36, "Client Proposal|Customer Onboarding"),
    ("E-16", "Sara Al-Mansoori", "Sales", "Sales Coordinator", 32, "Client Proposal|Reporting"),
    ("E-17", "Imran Sheikh", "Sales", "Account Manager", 40, "Customer Onboarding|Client Proposal"),
    ("E-18", "Liam Carter", "Finance", "Finance Lead", 40, "Invoice Processing|Reporting"),
    ("E-19", "Aisha Rahman", "Finance", "Finance Analyst", 36, "Invoice Processing|Reporting|Vendor Follow-up"),
    ("E-20", "Khalid Othman", "Finance", "Payments Specialist", 36, "Invoice Processing|Vendor Follow-up"),
]

# department -> task types and priority mix
DEPARTMENT_TASKS = {
    "Support": (["Ticket Resolution", "Escalation Handling", "Customer Onboarding", "Quality Review"],
                [0.10, 0.20, 0.50, 0.20]),
    "Operations": (["Vendor Follow-up", "Process Improvement", "Reporting", "Ticket Resolution"],
                   [0.05, 0.25, 0.55, 0.15]),
    "Engineering": (["Bug Fix", "Deployment", "Technical Investigation", "Process Improvement"],
                    [0.10, 0.25, 0.45, 0.20]),
    "Sales": (["Customer Onboarding", "Client Proposal", "Vendor Follow-up"],
              [0.05, 0.20, 0.55, 0.20]),
    "Finance": (["Invoice Processing", "Reporting", "Vendor Follow-up"],
                [0.05, 0.20, 0.55, 0.20]),
}

# Per-employee active-task count and typical estimated hours per task.
# Calibrated so average utilization is ~78%, Ayesha Khan is >120% overloaded,
# and Liam Carter is <35% underutilized.
ACTIVE_LOAD = {
    "Ayesha Khan": (15, 3.5), "Omar Farooq": (4, 7.5), "Sana Malik": (4, 7.0),
    "Bilal Ahmed": (3, 9.0), "Hira Nadeem": (3, 8.0),
    "Zainab Ali": (4, 8.5), "Hamza Tariq": (4, 8.5), "Fatima Noor": (3, 9.0),
    "Usman Raza": (3, 8.5),
    "Mariam Siddiqui": (4, 9.0), "Daniel Chen": (4, 8.5), "Priya Patel": (3, 9.0),
    "Yusuf Hassan": (3, 10.0),
    "Nadia Karim": (3, 10.0), "Alex Morgan": (3, 9.0), "Sara Al-Mansoori": (2, 10.0),
    "Imran Sheikh": (4, 8.5),
    "Liam Carter": (4, 3.0), "Aisha Rahman": (3, 9.0), "Khalid Othman": (3, 9.0),
}

COMPLETED_BY_DEPT = {"Support": 28, "Operations": 23, "Engineering": 22, "Sales": 20, "Finance": 17}

PRIORITIES = ["Critical", "High", "Medium", "Low"]
PRIORITY_SLA = {"Critical": 48, "High": 72, "Medium": 96, "Low": 120}
OVERDUE_BY_DEPT = {"Support": 6, "Operations": 3, "Engineering": 2, "Sales": 2, "Finance": 1}

TITLE_TEMPLATES = {
    "Ticket Resolution": ["Resolve customer ticket for {client}", "Diagnose recurring login issue for {client}"],
    "Escalation Handling": ["Manage escalation case for {client}", "Coordinate urgent SLA review for {client}"],
    "Customer Onboarding": ["Run onboarding kickoff for {client}", "Complete account setup checklist for {client}"],
    "Vendor Follow-up": ["Follow up on vendor delivery with {client}", "Review supplier SLA report from {client}"],
    "Process Improvement": ["Document handoff process for {dept}", "Draft workflow improvement for {dept}"],
    "Reporting": ["Prepare weekly {dept} performance report", "Compile monthly operational KPI pack"],
    "Bug Fix": ["Fix checkout validation defect", "Resolve API timeout in sync job"],
    "Deployment": ["Deploy release candidate to staging", "Roll out config update to production"],
    "Technical Investigation": ["Investigate intermittent webhook failure", "Root-cause database latency spike"],
    "Client Proposal": ["Prepare renewal proposal for {client}", "Draft statement of work for {client}"],
    "Invoice Processing": ["Reconcile invoice batch for {client}", "Approve pending supplier payment for {client}"],
    "Quality Review": ["Audit closed tickets for {client}", "Review response quality samples"],
}
CLIENTS = [
    "Gulf Logistics", "Meridian Retail", "Atlas Freight", "Crescent Health",
    "Nova Tech", "Oasis Hospitality", "BluePeak Energy", "Vertex Manufacturing",
    "Delta Media", "Horizon Trading",
]
PROJECTS = ["Client Operations", "Platform Reliability", "Onboarding Sprint", "Vendor Consolidation", "Monthly Close"]


def pick(rng: random.Random, items):
    return rng.choice(items)


def make_title(rng: random.Random, task_type: str, dept: str) -> str:
    return pick(rng, TITLE_TEMPLATES[task_type]).format(client=pick(rng, CLIENTS), dept=dept)


def eligible_types(emp: tuple, dept: str) -> list[str]:
    skills = set(emp[5].split("|"))
    return [t for t in DEPARTMENT_TASKS[dept][0] if t in skills] or [DEPARTMENT_TASKS[dept][0][0]]


def weighted_priority(rng: random.Random, weights: list[float]) -> str:
    return rng.choices(PRIORITIES, weights=weights, k=1)[0]


def build_employees() -> list[dict]:
    return [{
        "employee_id": eid, "name": name, "department": dept, "role": role,
        "capacity_hours_per_week": cap, "skills": skills, "active": "True",
    } for eid, name, dept, role, cap, skills in EMPLOYEES]


def build_completed(rng: random.Random, next_id: int) -> tuple[list[dict], int]:
    rows = []
    for dept, count in COMPLETED_BY_DEPT.items():
        staff = [e for e in EMPLOYEES if e[2] == dept]
        types, p_weights = DEPARTMENT_TASKS[dept]
        for _ in range(count):
            emp = pick(rng, staff)
            task_type = pick(rng, eligible_types(emp, dept))
            priority = weighted_priority(rng, p_weights)
            created = AS_OF - timedelta(days=rng.randint(6, 45))
            # Support has notoriously long queues and handoffs.
            cycle = rng.randint(6, 13) if dept == "Support" else rng.randint(1, 6)
            completed = min(AS_OF - timedelta(days=1), created + timedelta(days=cycle))
            sla_hours = PRIORITY_SLA[priority]
            due = created + timedelta(days=max(2, int(sla_hours / 24) + rng.randint(1, 4)))
            estimate = round(rng.uniform(3.0, 10.0), 1)
            started = created + timedelta(days=rng.randint(0, min(2, cycle)))
            rows.append({
                "task_id": f"T-{next_id}",
                "title": make_title(rng, task_type, dept),
                "project": pick(rng, PROJECTS),
                "department": dept,
                "task_type": task_type,
                "assignee": emp[1],
                "priority": priority,
                "status": "Done",
                "created_date": created.isoformat(),
                "started_date": started.isoformat(),
                "due_date": due.isoformat(),
                "sla_hours": sla_hours,
                "estimated_hours": estimate,
                "actual_hours": round(estimate * rng.uniform(0.85, 1.30), 1),
                "completed_date": completed.isoformat(),
                "blocker": "",
            })
            next_id += 1
    return rows, next_id


def build_active(rng: random.Random, next_id: int) -> tuple[list[dict], int]:
    # Build the active work pool from per-employee load targets.
    specs = []
    for emp in EMPLOYEES:
        count, avg_hours = ACTIVE_LOAD[emp[1]]
        for _ in range(count):
            specs.append((emp, round(max(2.0, rng.gauss(avg_hours, avg_hours * 0.18)), 1)))
    rng.shuffle(specs)
    assert len(specs) == 79

    # Choose which tasks become the 14 overdue, 9 due soon, and 4 blocked.
    by_dept: dict[str, list[int]] = {}
    for idx, (emp, _) in enumerate(specs):
        by_dept.setdefault(emp[2], []).append(idx)
    overdue_indices: set[int] = set()
    for dept, count in OVERDUE_BY_DEPT.items():
        pool = by_dept[dept]
        # Bias toward Ayesha Khan / Support load contributors.
        if dept == "Support":
            pool.sort(key=lambda i: (specs[i][0][1] != "Ayesha Khan", rng.random()))
        else:
            rng.shuffle(pool)
        overdue_indices.update(pool[:count])
    assert len(overdue_indices) == 14

    remaining = [i for i in range(len(specs)) if i not in overdue_indices]
    rng.shuffle(remaining)
    due_soon_indices = set(remaining[:9])
    blocked_indices = set(remaining[9:13])

    rows = []
    for idx, (emp, estimate) in enumerate(specs):
        dept = emp[2]
        task_type = pick(rng, eligible_types(emp, dept))
        priority = weighted_priority(rng, DEPARTMENT_TASKS[dept][1])
        sla_hours = PRIORITY_SLA[priority]
        if idx in overdue_indices:
            overdue_days = rng.randint(1, 6)
            due = AS_OF - timedelta(days=overdue_days)
            created = due - timedelta(days=rng.randint(1, 4))
        elif idx in due_soon_indices:
            due = AS_OF + timedelta(days=rng.randint(0, 2))
            created = AS_OF - timedelta(days=rng.randint(1, 2))
        else:
            due = AS_OF + timedelta(days=rng.randint(3, 18))
            created = AS_OF - timedelta(days=rng.randint(1, 3))

        if idx in blocked_indices:
            status = "Blocked"
            blocker = pick(rng, [
                "Awaiting client approval",
                "Waiting on vendor dispatch confirmation",
                "Dependent on engineering hotfix",
            ])
        elif idx in due_soon_indices or rng.random() < 0.35:
            status = "In Progress"
            blocker = ""
        elif rng.random() < 0.35:
            status = "In Review"
            blocker = ""
        else:
            status = "Backlog"
            blocker = ""
        started = "" if status == "Backlog" else (created + timedelta(days=rng.randint(0, 1))).isoformat()

        rows.append({
            "task_id": f"T-{next_id}",
            "title": make_title(rng, task_type, dept),
            "project": pick(rng, PROJECTS),
            "department": dept,
            "task_type": task_type,
            "assignee": emp[1],
            "priority": priority,
            "status": status,
            "created_date": created.isoformat(),
            "started_date": started,
            "due_date": due.isoformat(),
            "sla_hours": sla_hours,
            "estimated_hours": estimate,
            "actual_hours": "",
            "completed_date": "",
            "blocker": blocker,
        })
        next_id += 1
    return rows, next_id


def write_csv(path: Path, rows: list[dict], fieldnames: list[str]) -> None:
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    rng = random.Random(SEED)
    employees = build_employees()
    completed, next_id = build_completed(rng, 1001)
    active, next_id = build_active(rng, next_id)
    tasks = completed + active
    fieldnames = [
        "task_id", "title", "project", "department", "task_type", "assignee",
        "priority", "status", "created_date", "started_date", "due_date",
        "sla_hours", "estimated_hours", "actual_hours", "completed_date", "blocker",
    ]
    write_csv(DATA_DIR / "employees.csv", employees, list(employees[0].keys()))
    write_csv(DATA_DIR / "sample_data.csv", tasks, fieldnames)
    print(f"Generated {len(tasks)} tasks ({len(completed)} done, {len(active)} active) "
          f"and {len(employees)} employees (as_of={AS_OF}).")


if __name__ == "__main__":
    main()
