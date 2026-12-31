# User Guide

## Quick start (local)

```bash
git clone <your-repo-url> OpsVeyor
cd OpsVeyor
python -m pip install -r requirements.txt

python -m src.cli validate
python -m src.cli run --as-of 2026-12-30 --out reports/
python -m pytest -q
python -m src.cli dashboard
```

The `run` command produces 17 artifacts in `reports/`:
`Daily Operational Report.md`, `Weekly Management Summary.md`, 9 CSV tables,
`OpsVeyor Report.xlsx` (9 sheets), `Executive Brief.pdf`, `Snapshot.json`,
and 3 chart pairs (vector SVG + PNG) in `reports/charts/`.

## Web console (no Python) — for managers

Live app: **https://opsveyor.streamlit.app/** (or run `python -m src.cli dashboard` locally).

1. On the start screen, choose **Explore demo company** (bundled SADA dataset) or **Upload my file**. Shared links with `?page=…` open directly in that section.
2. Upload a CSV/Excel export from Google Sheets, Excel, Asana, Jira or Trello. Columns are mapped automatically; adjust them in the **Column mapping** expander only if needed. Download the **CSV template** from the start card or sidebar to start from scratch.
3. Optionally upload an employee roster; otherwise one is inferred from the owner column (40 h/week).
4. Use the top toolbar (**Full screen** hides the sidebar and expands the workspace; **Reset view** returns to the dashboard) and the nine pill buttons — **01 Dashboard** through **09 Calendar** (including **08 Approvals** for review decisions). The selected section is stored in the URL (`?page=03+Workforce`), so refreshing or reopening the link on any device returns to the same section. Sidebar **Settings** controls the SLA compliance target, target utilisation, bottleneck alert score, target cycle time and due-soon window.
5. The layout is card-based and full-width at every size: KPI cards auto-fit, and every chart, table, form and the spreadsheet editor sits in its own bordered card. On phones the sidebar collapses to the `»` button, KPI cards stay two-across, and section pills wrap.
6. In **02 Tasks & Workflows**, edit cells directly in the spreadsheet grid (dropdowns for status/priority/assignee, date pickers), add rows at the bottom, then **Save edits** or **Download edited CSV**. Row deletions apply only when filters are clear; **Reset data** reloads the uploaded/demo source.
7. Export results from **06 Reports** (Markdown, Excel workbook, PDF brief and CSV tables — all generated in the browser; the CLI also writes the full bundle).

## Colab quick start

1. Open `notebooks/01 - Data Setup.ipynb` in Google Colab.
2. Replace `REPO_URL` with your own GitHub fork and run the setup cell.
3. Run notebooks `01` through `05` in order. They all use the same `src/` package.

## Common CLI commands

```bash
# Validate custom CSVs
python -m src.cli validate --tasks path/to/tasks.csv --employees path/to/Employees.csv

# Full report for any reference date
python -m src.cli run --as-of 2026-12-30 --out reports/

# Scenario: +30% task volume
python -m src.cli simulate --scenario volume_change --pct 30

# Scenario: employee absence with skill-aware redistribution
python -m src.cli simulate --scenario employee_unavailable --employee "Saami"

# Scenario: extend two overdue deadlines by 7 days
python -m src.cli simulate --scenario deadline_change --task-ids T-1116 T-1133 --shift-days 7

# Scenario: +8h/week capacity for the Support department
python -m src.cli simulate --scenario add_capacity --department Support --additional-hours 8

# Load live data from Google Sheets instead of CSV (requires credentials in env)
python -m src.cli run --sheets
```

## Daily manager workflow (Stage 1)

1. Enter or update tasks in the `Tasks` tab of your Google Sheet (or in CSV).
2. Run `python -m src.cli run --sheets` (or the notebooks in Colab).
3. Review `Daily Operational Report.md` → Operations Overview + Automated
   Management Observations + Priority Alert Queue.
4. Open `Redistribution.csv` for concrete, skill-compatible task moves.
5. Use `python -m src.cli simulate ...` to test a decision before executing it.
6. Share `Executive Brief.pdf` or `OpsVeyor Report.xlsx` with leadership.

## Google Sheets setup

1. Create a Google Sheet with tabs `Tasks`, `Employees`, and `Alerts`.
   Paste the header rows from `data/Sample Data.csv` and `data/Employees.csv`.
2. Create a Google Cloud service account, enable the Google Sheets API, and
   share the sheet with the service account's email as Editor.
3. Store credentials securely:
   * Local: `GOOGLE_APPLICATION_CREDENTIALS=/path/to/key.json` and
     `OPSVEYOR_SPREADSHEET_ID=<sheet-id>`
   * Colab: Colab Secrets `OPSVEYOR_SERVICE_ACCOUNT_JSON` and
     `OPSVEYOR_SPREADSHEET_ID`
4. Optional: paste `Apps Script/Code.gs` into Extensions → Apps Script and
   install a daily trigger for `dailyOpsCheck` plus an on-edit trigger for
   `onTaskEdit`. Set script property `MANAGER_EMAIL` for email digests.

**Never commit a service-account key or spreadsheet ID to GitHub.**

## Reading the demo data

`data/Generate Sample Data.py` builds a fictional 20-person company
("SADA") with deliberate pathologies:

* 189 tasks: 110 completed, 79 active, 14 overdue, 9 due soon, 4 blocked.
* Support is the primary bottleneck (avg cycle ~9.3 days vs 5-day target).
* Saami holds 15 active tasks (~126% utilization); Taha holds 4
  short tasks (~30% utilization). Four safe, skill-matched reassignments exist.

Regenerate at any time with `python "data/Generate Sample Data.py"` (quotes are required because the filename contains spaces).
