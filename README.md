# OpsPilot

**Intelligent Operations Management & Workflow Automation System**

*One system to monitor, manage, automate and optimize business operations.*

OpsPilot is a portfolio flagship project built to demonstrate **operations
management thinking**, not just data science. It models a 20-person,
5-department service company and automates the daily work of an operations
manager: monitoring KPIs, tracking SLAs and deadlines, balancing workforce
capacity, detecting bottlenecks, generating management reports and comparing
operational outcomes before a decision is made.

> **Reporting vs. decision support:** A normal dashboard says *"14 tasks are
> overdue."* OpsPilot says *"14 tasks are overdue; Support is the primary
> bottleneck (59.1/100, 9.3-day average cycle against a 5-day target), Ayesha
> Khan is at 126% utilization while Liam Carter is at 30%, and here are 4
> skill-compatible task reassignments you can make today."*

---

## Business problem

In a small company, a manager manually chases spreadsheets, asks for updates,
spots deadlines too late, guesses who is overloaded and assembles weekly
reports. Decisions are made from gut feel because the cost of compiling evidence
is high. OpsPilot centralizes the operational record and turns it into
**auditable observations and concrete interventions**.

## Features — seven interconnected modules

| # | Module | What it does | Code |
| --- | --- | --- | --- |
| 01 | **Operations Dashboard** | 17 KPIs, completion rate, SLA compliance, on-time delivery, Operational Efficiency Index, automated observations | `src/kpis.py`, `src/intelligence.py` |
| 02 | **Task & Workflow Management** | Create/assign/progress tasks, priority + SLA defaults, skill-aware assignment, delayed workflow grouping | `src/task_management.py` |
| 03 | **Workforce Management** | Planned utilization, overload/underload detection, greedy skill + headroom redistribution recommendations | `src/workforce.py` |
| 04 | **SLA & Deadline Monitoring** | Dual clock (SLA hours + calendar due date), delay percentages, 4-level escalation queue | `src/sla_monitoring.py` |
| 05 | **Bottleneck Detection** | Weighted department bottleneck score, recurring delayed task types, process cycle efficiency | `src/bottleneck_detection.py` |
| 06 | **Automated Reporting** | Daily brief, weekly summary, 9 CSV tables, 9-sheet Excel, executive PDF, 3 charts | `src/reporting.py` |
| 07 | **Decision Support & Simulation** | Employee absence, ±volume, deadline change, added capacity — before/after KPI deltas | `src/simulation.py` |

**Operational Intelligence:** eight explicit, rule-based observations
(`OBS-01` … `OBS-08`) rank management issues by severity and attach evidence,
impacted entities and a recommended action. No black-box ML: every rule and
threshold lives in `src/config.py` and every formula is documented in
[`docs/METRICS.md`](docs/METRICS.md).

## Architecture

```
Employees / Operations Manager
  |  enter tasks, update status, review performance
  v
Google Sheets (Stage 1 data source) ── Apps Script trigger alerts
  v
Python core (src/)  →  data_processing → kpis / workforce / sla / bottleneck
                                      → intelligence → simulation → reporting
  v
Analytics · Alerts · Reports · Recommendations
  v
Streamlit dashboard (Stage 2)  |  GitHub (version-controlled, tested)
```

Full design: [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).

## Repository structure

```
OpsPilot/
├── notebooks/
│   ├── 01_data_setup.ipynb               # Colab setup, validation, Sheets option
│   ├── 02_data_analysis.ipynb            # KPIs, departments, charts
│   ├── 03_workflow_automation.ipynb      # TaskManager, assignment, redistribution
│   ├── 04_sla_monitoring.ipynb           # SLA clock, escalations, alerts
│   ├── 05_operational_intelligence.ipynb # Observations, simulations, reports
│   └── generate_notebooks.py
├── src/
│   ├── config.py, paths.py
│   ├── data_processing.py, kpis.py
│   ├── task_management.py, workforce.py, sla_monitoring.py
│   ├── bottleneck_detection.py, intelligence.py, simulation.py
│   ├── reporting.py, sheets.py, dashboard.py, cli.py
├── data/
│   ├── sample_data.csv        # 189 tasks (110 done, 79 active, 14 overdue)
│   ├── employees.csv          # 20 employees across 5 departments
│   └── generate_sample_data.py
├── apps_script/Code.gs        # Trigger-based Google Sheets automation
├── reports/                   # Generated demo reports & charts
├── tests/                     # 21 pytest tests
├── docs/                      # Metrics, architecture, user & interview guides
├── requirements.txt, LICENSE, .gitignore
└── README.md
```

## Installation

```bash
git clone <your-repo-url> OpsPilot
cd OpsPilot
python -m pip install -r requirements.txt
python -m src.cli validate
python -m src.cli run --as-of 2026-12-30 --out reports/
python -m pytest -q
```

Launch the interactive dashboard:

```bash
python -m src.cli dashboard
```

### Google Colab launch

1. Open `notebooks/01_data_setup.ipynb` in [Google Colab](https://colab.research.google.com).
2. Set `REPO_URL` in the setup cell to your GitHub fork.
3. Run notebooks `01` → `05` in order.

## Sample operational dataset

`data/generate_sample_data.py` deterministically generates **Northstar
Services**, a fictional 20-person company with deliberate pathologies so every
detection rule is demonstrable:

* 189 tasks across 5 departments: 110 completed, 79 active, **14 overdue**,
  9 due within 2 days, 4 blocked.
* **Support bottleneck:** 9.3-day average cycle time vs 5-day target, 20.7%
  of active tasks overdue, 56.1% SLA breach rate.
* **Workload imbalance:** Ayesha Khan holds 15 active tasks (126% utilized)
  while Liam Carter holds 4 short tasks (30.2%). Four safe, skill-matched
  reassignments are recommended automatically.
* **SLA compliance:** 63.0% vs 90% target → High-priority observation.

Illustrative mock data — not actual company performance.

## Demo outputs

Running `python -m src.cli run` produces the full report bundle in `reports/`:

* [`daily_operational_report.md`](reports/daily_operational_report.md) — overview, observations, priority alert queue
* [`weekly_management_summary.md`](reports/weekly_management_summary.md) — throughput, bottleneck ranking, reassignments
* [`executive_brief.pdf`](reports/executive_brief.pdf) — executive PDF brief
* [`ops_pilot_report.xlsx`](reports/ops_pilot_report.xlsx) — 9-sheet Excel workbook
* `*.csv` — enriched tasks, alerts, observations, department performance, workload, etc.
* [`charts/chart_department_bottlenecks.png`](reports/charts/chart_department_bottlenecks.png),
  [`charts/chart_employee_workload.png`](reports/charts/chart_employee_workload.png),
  [`charts/chart_escalation_queue.png`](reports/charts/chart_escalation_queue.png)

### Example what-if result

`python -m src.cli simulate --scenario volume_change --pct 30`

```
Task volume change: +30%
overdue_tasks: 14 -> 18; sla_compliance_rate_pct: 63.0 -> 67.1; operational_efficiency_index: 67.5 -> 65.0
  - Added 24 active task(s) (+30% volume), cloned from the existing active mix with unchanged due offsets.
  - Planned load moves from 577.8h to 727h against 752h weekly capacity (deficit 0h); overloaded employees: 1 -> 9.
```

## Documentation

* [`docs/METRICS.md`](docs/METRICS.md) — exact formula for every KPI, flag, score and rule
* [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) — system design and deployment stages
* [`docs/USER_GUIDE.md`](docs/USER_GUIDE.md) — CLI, Colab, Sheets and Apps Script setup
* [`docs/DEPLOYMENT.md`](docs/DEPLOYMENT.md) — Stage 3 production architecture
* [`docs/INTERVIEW_GUIDE.md`](docs/INTERVIEW_GUIDE.md) — how to defend every decision in an interview

## Known limitations

* Calendar-day SLA clock, not business-hours/holiday calendars (documented
  single-point change in `enrich_tasks`).
* Utilization compares all active planned hours to one week of capacity; a
  multi-week rolling horizon is better for long backlogs.
* Volume simulations clone existing active tasks rather than forecasting arrivals.
* Stages 1–2 have no authentication or database; Stage 3 architecture is
  documented but not implemented.
* Sample data is illustrative, not real company performance.

## Future improvements

* Business-hours SLA calendar and holiday schedules.
* Rolling multi-week capacity horizon plus skill-profile matrices.
* Predictive SLA risk scoring *after* the rule-based baseline is validated.
* PostgreSQL repository, SSO/RBAC, audit event log and Cloud Run scheduled jobs.

## License

MIT — see [`LICENSE`](LICENSE).
