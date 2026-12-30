"""Command-line entry point for running the OpsVeyor pipeline.

Examples (from the repository root)::

    python -m src.cli validate
    python -m src.cli run --as-of 2026-12-30 --out reports/
    python -m src.cli simulate --scenario volume_change --pct 30
    python -m src.cli simulate --scenario employee_unavailable --employee "Saami"
    python -m src.cli dashboard
"""

from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

import pandas as pd

from src.config import Config
from src.data import load_employees, load_tasks
from src.intelligence import generate_observations
from src.kpis import compute_kpis
from src.reporting import run_full_reporting
from src.simulation import run_scenario

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_TASKS = ROOT / "data" / "Sample Data.csv"
DEFAULT_EMPLOYEES = ROOT / "data" / "Employees.csv"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="OpsVeyor intelligent operations management system")
    sub = parser.add_subparsers(dest="command", required=True)

    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--tasks", type=Path, default=DEFAULT_TASKS)
    common.add_argument("--employees", type=Path, default=DEFAULT_EMPLOYEES)
    common.add_argument("--as-of", type=date.fromisoformat, default=date(2026, 12, 30),
                        help="Reference date in YYYY-MM-DD (default: demo date 2026-12-30)")
    common.add_argument("--due-soon-days", type=int, default=2)

    p_val = sub.add_parser("validate", parents=[common], help="Validate input datasets")
    p_val.add_argument("--sheets", action="store_true", help="Load from Google Sheets instead of CSV")

    p_run = sub.add_parser("run", parents=[common], help="Run full pipeline and write report bundle")
    p_run.add_argument("--out", type=Path, default=ROOT / "reports")

    p_sim = sub.add_parser("simulate", parents=[common], help="Run a what-if scenario")
    p_sim.add_argument("--scenario", required=True,
                       choices=["employee_unavailable", "volume_change", "deadline_change", "add_capacity"])
    p_sim.add_argument("--employee", help="Employee name for employee_unavailable / add_capacity")
    p_sim.add_argument("--reassign", action="store_true", default=True)
    p_sim.add_argument("--no-reassign", dest="reassign", action="store_false")
    p_sim.add_argument("--pct", type=float, default=30.0, help="Volume change percentage, e.g. 30 or -10")
    p_sim.add_argument("--task-ids", nargs="+", default=[], help="Task IDs for deadline_change")
    p_sim.add_argument("--shift-days", type=int, default=0)
    p_sim.add_argument("--new-due-date", type=date.fromisoformat)
    p_sim.add_argument("--additional-hours", type=float, default=8.0)
    p_sim.add_argument("--department", help="Department for add_capacity")
    p_sim.add_argument("--out", type=Path, default=ROOT / "reports" / "simulations")

    sub.add_parser("dashboard", help="Launch the Streamlit dashboard (Stage 2)")
    return parser


def load_inputs(args: argparse.Namespace, config: Config) -> tuple[pd.DataFrame, pd.DataFrame]:
    if getattr(args, "sheets", False):
        from src.sheets import SheetsClient, SheetsConfig
        client = SheetsClient(SheetsConfig.from_env())
        raw_tasks = client.load_tasks()
        raw_employees = client.load_employees()
    else:
        raw_tasks = load_tasks(args.tasks)
        raw_employees = load_employees(args.employees)
    from src.data import enrich_tasks
    return enrich_tasks(raw_tasks, raw_employees, config), raw_employees


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "dashboard":
        import subprocess, sys
        app = ROOT / "src" / "dashboard.py"
        return subprocess.call([sys.executable, "-m", "streamlit", "run", str(app)])

    config = Config(as_of=args.as_of, due_soon_days=args.due_soon_days)
    tasks, employees = load_inputs(args, config)

    if args.command == "validate":
        kpis = compute_kpis(tasks, employees, config)
        print(f"Validation passed: {len(tasks)} tasks, {len(employees)} employees, as_of={config.as_of}")
        print(f"Completion rate: {kpis['completion_rate_pct']}% | Overdue: {kpis['overdue_tasks']} | "
              f"OEI: {kpis['operational_efficiency_index']}/100")
        return 0

    if args.command == "run":
        paths = run_full_reporting(tasks, employees, args.out, config)
        kpis = compute_kpis(tasks, employees, config)
        obs = generate_observations(tasks, employees, config)
        print(f"Reports written to {args.out}")
        print(f"Total {kpis['total_tasks']} | Completed {kpis['completed_tasks']} | "
              f"Overdue {kpis['overdue_tasks']} | OEI {kpis['operational_efficiency_index']}/100")
        print(f"Observations: {len(obs)} | Files generated: "
              f"{len(paths['markdown']) + len(paths['csv']) + len(paths['charts']) + 3}")
        return 0

    if args.command == "simulate":
        scenario = {"type": args.scenario}
        if args.scenario == "employee_unavailable":
            if not args.employee:
                parser.error("--employee is required for employee_unavailable")
            scenario.update(employee_name=args.employee, reassign=args.reassign)
        elif args.scenario == "volume_change":
            scenario["pct_change"] = args.pct
        elif args.scenario == "deadline_change":
            if not args.task_ids:
                parser.error("--task-ids is required for deadline_change")
            scenario.update(task_ids=args.task_ids, shift_days=args.shift_days,
                            new_due_date=args.new_due_date.isoformat() if args.new_due_date else None)
        elif args.scenario == "add_capacity":
            scenario.update(additional_hours_per_week=args.additional_hours,
                            employee_name=args.employee, department=args.department)
        result = run_scenario(tasks, employees, scenario, config)
        args.out.mkdir(parents=True, exist_ok=True)
        titles = {
            "employee_unavailable": "Employee Unavailable",
            "volume_change": "Volume Change",
            "deadline_change": "Deadline Change",
            "add_capacity": "Add Capacity",
        }
        slug = f"{titles[args.scenario]} {config.as_of.isoformat()}"
        (args.out / f"{slug}.md").write_text(
            "# OpsVeyor — What-If Simulation\n\n"
            f"**Scenario:** {result.description}\n\n"
            f"**Verdict:** {result.verdict}\n\n"
            "## Notes\n" + "\n".join(f"- {n}" for n in result.notes)
            + "\n\n## KPI Comparison\n"
            + result.comparison_table().to_markdown(index=False)
            + "\n", encoding="utf-8")
        result.comparison_table().to_csv(args.out / f"{slug} Comparison.csv", index=False)
        result.workload_comparison.to_csv(args.out / f"{slug} Workload.csv", index=False)
        print(result.description)
        print(result.verdict)
        for note in result.notes:
            print("  -", note)
        print(f"Saved simulation to {args.out}")
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
