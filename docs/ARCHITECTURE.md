# OpsPilot Architecture

```
Employees / Operations Manager
  |  enter tasks, update status, review performance
  v
Google Sheets  (Stage 1 central operational data source)
  |  Google Apps Script trigger-based alerts  (apps_script/Code.gs)
  v
Python core  (src/)
  |-- data_processing.py   validation + single source of derived fields
  |-- config.py            all thresholds and KPI weights
  |-- kpis.py              dashboard KPIs + Operational Efficiency Index
  |-- task_management.py   task lifecycle + skill-aware assignment
  |-- workforce.py         capacity, utilization, redistribution
  |-- sla_monitoring.py    SLA clock, escalation levels, alert queue
  |-- bottleneck_detection.py  department/task-type bottlenecks, PCE
  |-- intelligence.py      rule-based management observations (OBS-01..08)
  |-- simulation.py        4 deterministic what-if scenarios
  |-- reporting.py         Markdown / CSV / Excel / PDF / charts
  |-- sheets.py            optional Google Sheets v4 API adapter
  |-- dashboard.py         Streamlit UI (Stage 2)
  |-- cli.py               reproducible command-line pipeline
  v
Analytics | Alerts | Reports | Recommendations
  v
GitHub (version-controlled, tested, documented portfolio repository)
```

## Design principles

1. **One calculation layer.** `enrich_tasks()` computes every derived flag once.
   No module re-implements "overdue" or "SLA breached", so a KPI shown in the
   notebook, CLI, dashboard and PDF is guaranteed to match.
2. **Rule-based before predictive.** Every observation and recommendation is an
   explicit, threshold-driven rule. A manager can challenge a threshold, and a
   recruiter can read the code in five minutes. Machine learning can be added
   later once the underlying business process is understood.
3. **Immutable transformations.** `TaskManager` and simulation functions copy
   DataFrames rather than mutating inputs in place, making before/after
   comparisons and tests deterministic.
4. **Secrets never in source.** `src/sheets.py` reads credentials from
   environment variables / Colab Secrets; `apps_script/Code.gs` contains no IDs
   or keys.

## Deployment stages

| Stage | Implementation | Status in this repo |
| --- | --- | --- |
| 1 | CSV or Google Sheets + 5 Colab notebooks | Implemented (`notebooks/`, `src/sheets.py`, `apps_script/Code.gs`) |
| 2 | Streamlit interactive dashboard + automated workflows | Implemented (`src/dashboard.py`, `apps_script/Code.gs`) |
| 3 | Production deployment, auth/RBAC, database, scheduled jobs | Documented in `docs/DEPLOYMENT.md` |

**Important engineering distinction:** Colab is excellent for developing and
demonstrating this system, but it is not a permanently running company backend.
Continuous company deployment belongs on a managed scheduler (Cloud Run jobs,
Cloud Functions, or GitHub Actions + a real database) with service-account
secrets and role-based access control.

## Data contract

`data/sample_data.csv` — 16 columns, one row per task (see `TASK_COLUMNS`).
`data/employees.csv` — 7 columns, one row per employee (see `EMPLOYEE_COLUMNS`).
`data/generate_sample_data.py` regenerates both deterministically with seed 42.
