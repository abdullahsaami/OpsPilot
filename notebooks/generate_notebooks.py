"""Generate the five OpsPilot Colab notebooks deterministically.

Run from the repository root::

    python notebooks/generate_notebooks.py

Each notebook is valid nbformat 4 JSON with a Colab-compatible setup cell.
"""

from __future__ import annotations

import json
from pathlib import Path

OUT = Path(__file__).resolve().parent

SETUP = """# OpsPilot — Colab setup
# Clone your repository once, then add its root to sys.path.
import sys, os
from pathlib import Path

REPO_URL = "https://github.com/YOUR_USERNAME/OpsPilot.git"  # <-- replace with your fork
REPO_DIR = Path("/content/OpsPilot")
if not REPO_DIR.exists():
    !git clone {REPO_URL} {REPO_DIR}
sys.path.insert(0, str(REPO_DIR))
os.chdir(REPO_DIR)

!pip -q install pandas numpy matplotlib openpyxl reportlab

from datetime import date
import pandas as pd
from src.config import Config
from src.data_processing import load_tasks, load_employees, enrich_tasks
from src.paths import DATA_DIR

CONFIG = Config(as_of=date(2026, 12, 30))
tasks = enrich_tasks(load_tasks(DATA_DIR / "sample_data.csv"),
                     load_employees(DATA_DIR / "employees.csv"), CONFIG)
print(f"Loaded {len(tasks)} tasks | {tasks['is_done'].sum()} done | "
      f"{tasks['is_overdue'].sum()} overdue | as_of={CONFIG.as_of}")
tasks.head()
"""


def md(text: str) -> dict:
    return {"cell_type": "markdown", "metadata": {}, "source": text.strip().splitlines(keepends=True)}


def code(text: str) -> dict:
    return {"cell_type": "code", "execution_count": None, "metadata": {},
            "outputs": [], "source": text.strip().splitlines(keepends=True)}


def write_notebook(name: str, cells: list[dict]) -> None:
    nb = {
        "cells": cells,
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python", "version": "3.11"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }
    (OUT / name).write_text(json.dumps(nb, indent=1, ensure_ascii=False), encoding="utf-8")


NOTEBOOKS = {
    "01_data_setup.ipynb": [
        md("# 01 · Data Setup & Validation\n"
           "The foundation of OpsPilot is a clean operational task register and an employee roster. "
           "Every derived field is computed once in `src/data_processing.py`."),
        code(SETUP),
        md("## Data dictionary and schema validation\n"
           "Validation rejects duplicate IDs, invalid statuses, missing completion dates and broken dates."),
        code("""from src.data_processing import TASK_COLUMNS, EMPLOYEE_COLUMNS
employees = load_employees(DATA_DIR / "employees.csv")
print("Task columns:", TASK_COLUMNS)
print("Employee columns:", EMPLOYEE_COLUMNS)
print("\\nStatus distribution:\\n", tasks["status"].value_counts())
print("\\nDerived flags:", [c for c in tasks.columns if c.startswith("is_")])"""),
        md("## Optional: load live data from Google Sheets\n"
           "Never hardcode credentials. Store the service-account JSON and spreadsheet ID in Colab Secrets."),
        code("""# from google.colab import userdata
# import os
# os.environ["OPSPILOT_SPREADSHEET_ID"] = userdata.get("OPSPILOT_SPREADSHEET_ID")
# os.environ["OPSPILOT_SERVICE_ACCOUNT_JSON"] = userdata.get("OPSPILOT_SERVICE_ACCOUNT_JSON")
# from src.sheets import SheetsClient, SheetsConfig
# client = SheetsClient(SheetsConfig.from_env())
# tasks = enrich_tasks(client.load_tasks(), client.load_employees(), CONFIG)"""),
    ],
    "02_data_analysis.ipynb": [
        md("# 02 · Operations Dashboard & Analysis\n"
           "Headline KPIs, department performance and process-cycle breakdown."),
        code(SETUP),
        code("""from src.kpis import compute_kpis, department_performance
from src.bottleneck_detection import detect_task_type_delays, flow_efficiency

kpis = compute_kpis(tasks, employees, CONFIG)
pd.Series(kpis, name="value")"""),
        code("""department_performance(tasks)"""),
        code("""detect_task_type_delays(tasks).head(10)"""),
        code("""flow_efficiency(tasks)"""),
        md("## Visualizations\n"
           "Charts are generated from the same DataFrames exported in the automated reports."),
        code("""from src.reporting import generate_charts
from IPython.display import Image
paths = generate_charts(tasks, employees, Path("reports/charts"), CONFIG)
Image(filename=str(paths[0]))"""),
    ],
    "03_workflow_automation.ipynb": [
        md("# 03 · Task & Workflow Automation\n"
           "Task creation, intelligent assignment, status transitions and workload redistribution."),
        code(SETUP),
        code("""from src.task_management import TaskManager, delayed_workflows, recommend_assignee

manager = TaskManager(tasks, employees, CONFIG)
tid, updated, reason = manager.create_task(
    title="Resolve urgent onboarding blocker", department="Support",
    task_type="Customer Onboarding", priority="High",
    estimated_hours=4.0, auto_assign=True,
)
print(f"Created {tid}: {reason}")
updated[updated["task_id"] == tid][["task_id", "assignee", "due_date", "sla_hours", "priority"]]"""),
        code("""manager.tasks = manager.update_status(tid, "Done", actual_hours=3.5)
manager.tasks[manager.tasks["task_id"] == tid][["task_id", "status", "completed_date", "actual_hours"]]"""),
        code("""delayed_workflows(manager.tasks).head(10)"""),
        md("## Workforce capacity and skill-aware redistribution"),
        code("""from src.workforce import compute_workload, recommend_redistribution, workload_summary

workload = compute_workload(manager.tasks, employees, CONFIG)
workload_summary(workload, CONFIG)"""),
        code("""pd.DataFrame(recommend_redistribution(manager.tasks, employees, workload, CONFIG))"""),
    ],
    "04_sla_monitoring.ipynb": [
        md("# 04 · SLA & Deadline Monitoring\n"
           "Tracks both SLA hours from creation and calendar due dates, with rule-based escalation."),
        code(SETUP),
        code("""from src.sla_monitoring import generate_alerts, sla_summary
from src.config import Config

summary = sla_summary(tasks)
pd.Series(summary, name="value")"""),
        code("""alerts = generate_alerts(tasks, CONFIG)
print(f"Alert queue: {len(alerts)} items")
alerts.head(12)"""),
        code("""# Escalation distribution
alerts["escalation_label"].value_counts()"""),
        code("""# What changes if we extend the due-soon warning window from 2 to 5 days?
CONFIG_5D = Config(as_of=CONFIG.as_of, due_soon_days=5)
len(generate_alerts(tasks, CONFIG_5D))"""),
        code("""alerts.to_csv("reports/alerts.csv", index=False)
print("Saved reports/alerts.csv")"""),
    ],
    "05_operational_intelligence.ipynb": [
        md("# 05 · Operational Intelligence, Simulation & Reporting\n"
           "Rule-based management observations, what-if decision support and automated report exports."),
        code(SETUP),
        code("""from src.intelligence import generate_observations
from IPython.display import Markdown

observations = generate_observations(tasks, employees, CONFIG)
observations[["severity", "rule_id", "title", "evidence", "recommendation"]]"""),
        md("## What-if decision support\n"
           "Compare operational outcomes before and after a proposed management decision."),
        code("""from src.simulation import simulate_volume_change, simulate_employee_unavailable, \\
                          simulate_deadline_change, simulate_add_capacity

scenarios = [
    simulate_volume_change(tasks, employees, 30, CONFIG),
    simulate_employee_unavailable(tasks, employees, "Ayesha Khan", True, CONFIG),
    simulate_deadline_change(tasks, employees, tasks[tasks["is_overdue"]]["task_id"].head(5).tolist(), 7, config=CONFIG),
    simulate_add_capacity(tasks, employees, 8, department="Support", config=CONFIG),
]
for result in scenarios:
    print(f"\\n{result.description}\\n  -> {result.verdict}")
    for note in result.notes:
        print("   *", note)
scenarios[0].comparison_table()"""),
        md("## Automated report bundle\n"
           "Generates Markdown, CSV, multi-sheet Excel, PDF executive brief and PNG charts."),
        code("""from src.reporting import run_full_reporting
from IPython.display import Markdown

paths = run_full_reporting(tasks, employees, "reports", CONFIG)
paths"""),
        code("""Markdown(Path("reports/daily_operational_report.md").read_text(encoding="utf-8"))"""),
    ],
}


def main() -> None:
    for name, cells in NOTEBOOKS.items():
        write_notebook(name, cells)
    print(f"Generated {len(NOTEBOOKS)} notebooks in {OUT}")


if __name__ == "__main__":
    main()
