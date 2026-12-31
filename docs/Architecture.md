# OpsVeyor Architecture

```
Employees / Operations Manager
  |  enter tasks, update status, review performance
  v
Google Sheets  (Stage 1 central operational data source)
  |  Google Apps Script trigger-based alerts  (Apps Script/Code.gs)
  v
Python core  (src/)
  |-- data.py   validation + single source of derived fields
  |-- config.py            all thresholds and KPI weights
  |-- kpis.py              dashboard KPIs + Operational Efficiency Index
  |-- tasks.py   task lifecycle + skill-aware assignment
  |-- workforce.py         capacity, utilization, redistribution
  |-- sla.py    SLA clock, escalation levels, alert queue
  |-- bottlenecks.py  department/task-type bottlenecks, PCE
  |-- intelligence.py      rule-based management observations (OBS-01..08)
  |-- simulation.py        4 deterministic what-if scenarios
  |-- reporting.py         Markdown / CSV / Excel / PDF / charts
  |-- sheets.py            optional Google Sheets v4 API adapter
  |-- ingest.py            CSV/Excel upload + automatic column mapping
  |-- ui_theme.py          Operations Ledger design system (inline-critical cards)
  |-- charts.py            compact dashboard figures
  |-- dashboard.py         Streamlit card console (Stage 2): native bordered
  |                        containers, auto-fit KPI grid, pill-button navigation
  |                        bound to the URL (?page=...) so refresh keeps layout
  |-- cli.py               reproducible command-line pipeline
  |-- streamlit_app.py     Streamlit Community Cloud entry point (repo root)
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
   environment variables / Colab Secrets; `Apps Script/Code.gs` contains no IDs
   or keys.
5. **Deployment-proof cards.** Deployed Streamlit can strip injected `<style>`
   blocks, so KPI/observation cards carry inline layout styles and every table,
   chart, form group and the spreadsheet editor sits in a native bordered
   container. The workspace is full-width; the KPI grid uses
   `repeat(auto-fit, minmax(...))`, giving four-across on desktop, three on
   tablet and two on phones without any media-query dependency. Navigation
   uses native pill buttons bound to `?page=...`, so a refresh on any device
   restores the same section and card layout. A start gate offers Demo vs
   Upload before the dashboard opens, uploaded files are mirrored into session
   bytes so Focus/full-screen mode never loses them, and task edits are applied
   through the same validation/engine path before download.

## Deployment stages

| Stage | Implementation | Status in this repo |
| --- | --- | --- |
| 1 | CSV or Google Sheets + 5 Colab notebooks | Implemented (`notebooks/`, `src/sheets.py`, `Apps Script/Code.gs`) |
| 2 | Streamlit interactive card dashboard + upload/workflows | Implemented (`src/dashboard.py`, `src/ui_theme.py`, `src/charts.py`, `src/ingest.py`, `streamlit_app.py`, `.streamlit/config.toml`, `Apps Script/Code.gs`) |
| 3 | Production deployment, auth/RBAC, database, scheduled jobs | Documented in `docs/Deployment.md` |

**Important engineering distinction:** Colab is excellent for developing and
demonstrating this system, but it is not a permanently running company backend.
Continuous company deployment belongs on a managed scheduler (Cloud Run jobs,
Cloud Functions, or GitHub Actions + a real database) with service-account
secrets and role-based access control.

## Data contract

`data/Sample Data.csv` — 16 columns, one row per task (see `TASK_COLUMNS`).
`data/Employees.csv` — 7 columns, one row per employee (see `EMPLOYEE_COLUMNS`).
`data/Generate Sample Data.py` regenerates both deterministically with seed 42.
