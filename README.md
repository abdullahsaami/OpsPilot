<div align="center">

# <img src="docs/icons/compass.svg" width="40" height="40" align="absmiddle" alt=""/> OpsVeyor

### Intelligent Operations Management & Workflow Automation System

**One system to monitor · manage · automate · and optimize business operations**

*A real operations management system — not another notebook of charts.*

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-Data%20Engine-150458?style=for-the-badge&logo=pandas&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![Google Colab](https://img.shields.io/badge/Google%20Colab-Notebooks-F9AB00?style=for-the-badge&logo=googlecolab&logoColor=black)
![Google Sheets](https://img.shields.io/badge/Google%20Sheets-Integration-34A853?style=for-the-badge&logo=google-sheets&logoColor=white)
![Tests](https://img.shields.io/badge/Tests-30%20passing-2ECC71?style=for-the-badge&logo=pytest&logoColor=white)
![CI](https://img.shields.io/badge/CI-GitHub%20Actions-2088FF?style=for-the-badge&logo=githubactions&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-222222?style=for-the-badge&logo=mit&logoColor=white)

<br/>

<img src="docs/images/Dashboard%20Hero.jpeg" alt="OpsVeyor dashboard showing 189 tasks, 110 completed, 79 active, 14 overdue and the Operational Efficiency Index" width="920"/>

<sub><img src="docs/icons/monitor.svg" width="18" height="18" align="absmiddle" alt=""/> The OpsVeyor operations dashboard — live KPIs and automated management observations from the demo company.</sub>

</div>

---

## Start here — choose your path

<img src="docs/icons/guide-nontechnical.svg" width="440" alt="For Non-Technical Users"/>

**No installation, no Python — this path is for managers and operations teams.**

1. Open the live app: **[https://opsveyor.streamlit.app/](https://opsveyor.streamlit.app/)**
2. On the start screen, choose **Explore demo company** (sample **SADA** data) or **Upload my file**.
3. Upload your task export from Google Sheets, Excel, Asana, Jira or Trello (CSV or XLSX). Columns are mapped automatically — adjust them in the mapping expander only if a column is not recognised. Starting from scratch? Download the **CSV template** from the start card or sidebar.
4. Upload an employee roster if you have one; otherwise OpsVeyor builds a roster from the owner column (department, inferred skills, 40 h/week capacity).
5. Use the pill buttons (**01–09**) to move between sections. Read the **Dashboard** cards and management observations, then open **04 SLA & Deadlines**, **03 Workforce**, **05 Bottlenecks**, **08 Approvals** (approve or return reviewed work) and **09 Calendar** (today / next 14 days). Press **Full screen** in the top toolbar to hide the sidebar and use the whole screen.
6. In **02 Tasks & Workflows**, edit cells directly in the spreadsheet grid, add rows, then **Save edits** or **Download edited CSV**. Open **07 Simulation** before reassigning work or moving a deadline, then download the report from **06 Reports**.

<img src="docs/images/Start Screen.jpeg" width="900" alt="OpsVeyor start screen with demo company and upload choices"/>

<img src="docs/images/Dashboard Hero.jpeg" width="900" alt="OpsVeyor dashboard with KPI cards and management observations"/>

<table>
  <tr>
    <td width="50%"><img src="docs/images/Workforce Tab.jpeg" width="440" alt="Workforce capacity and redistribution"/></td>
    <td width="50%"><img src="docs/images/Simulation Tab.jpeg" width="440" alt="What-if simulation panel"/></td>
  </tr>
</table>

> Uploaded files are processed inside your own session and are not stored by the app.

<img src="docs/icons/guide-technical.svg" width="440" alt="For Technical Users"/>

**This path is for developers, data analysts and contributors.**

1. Install **Python 3.10+** and **Git**.
2. Clone and enter the repository:
   ```bash
   git clone https://github.com/abdullahsaami/OpsVeyor.git
   cd OpsVeyor
   ```
3. Create and activate a virtual environment:
   - Windows PowerShell: `python -m venv .venv` then `.venv\Scripts\Activate.ps1`
   - macOS / Linux: `python3 -m venv .venv` then `source .venv/bin/activate`
4. Install dependencies: `pip install -r requirements.txt`
5. Verify and run:
   ```bash
   python -m src.cli validate
   python -m pytest
   python -m src.cli run --as-of 2026-12-30
   python -m src.cli dashboard
   ```
6. Explore the five notebooks in [`notebooks/`](notebooks/), connect Google Sheets via [`docs/User Guide.md`](docs/User%20Guide.md), and deploy your own URL with [`docs/Production Deployment.md`](docs/Production%20Deployment.md).

**Further technical reading:** [Full OS install guide](#-quick-start--step-by-step) · [Metrics dictionary](docs/Metrics%20Dictionary.md) · [Architecture](docs/Architecture.md) · [Production deployment](docs/Production%20Deployment.md) · [Interview guide](docs/Interview%20Guide.md)

---

## <img src="docs/icons/report.svg" width="18" height="18" align="absmiddle" alt=""/> Table of Contents

- [<img src="docs/icons/star.svg" width="18" height="18" align="absmiddle" alt=""/> What is OpsVeyor?](#what-is-opsveyor)
- [<img src="docs/icons/image.svg" width="18" height="18" align="absmiddle" alt=""/> Screenshots & Visuals](#screenshots--visuals)
- [<img src="docs/icons/layers.svg" width="18" height="18" align="absmiddle" alt=""/> The Workspace Sections](#the-workspace-sections)
- [<img src="docs/icons/wrench.svg" width="18" height="18" align="absmiddle" alt=""/> Technology Stack](#technology-stack)
- [<img src="docs/icons/building.svg" width="18" height="18" align="absmiddle" alt=""/> Architecture](#architecture)
- [<img src="docs/icons/rocket.svg" width="18" height="18" align="absmiddle" alt=""/> Quick Start — Step by Step](#quick-start--step-by-step)
  - [<img src="docs/icons/windows.svg" width="18" height="18" align="absmiddle" alt=""/> Windows](#windows)
  - [<img src="docs/icons/apple.svg" width="18" height="18" align="absmiddle" alt=""/> macOS](#macos)
  - [<img src="docs/icons/terminal.svg" width="18" height="18" align="absmiddle" alt=""/> Linux](#linux)
  - [<img src="docs/icons/cloud.svg" width="18" height="18" align="absmiddle" alt=""/> Google Colab (no install)](#google-colab-no-install)
- [<img src="docs/icons/chart.svg" width="18" height="18" align="absmiddle" alt=""/> How to Use It Every Day](#how-to-use-it-every-day)
- [<img src="docs/icons/folder.svg" width="18" height="18" align="absmiddle" alt=""/> Sample Dataset](#sample-dataset)
- [<img src="docs/icons/package.svg" width="18" height="18" align="absmiddle" alt=""/> Generated Reports](#generated-reports)
- [<img src="docs/icons/archive.svg" width="18" height="18" align="absmiddle" alt=""/> Project Structure](#project-structure)
- [<img src="docs/icons/flask.svg" width="18" height="18" align="absmiddle" alt=""/> Testing](#testing)
- [<img src="docs/icons/book.svg" width="18" height="18" align="absmiddle" alt=""/> Documentation](#documentation)
- [<img src="docs/icons/map.svg" width="18" height="18" align="absmiddle" alt=""/> Roadmap](#roadmap)
- [<img src="docs/icons/warning.svg" width="18" height="18" align="absmiddle" alt=""/> Known Limitations](#known-limitations)
- [<img src="docs/icons/file.svg" width="18" height="18" align="absmiddle" alt=""/> License](#license)

---

## <img src="docs/icons/star.svg" width="18" height="18" align="absmiddle" alt=""/> What is OpsVeyor?

Imagine a small company with **20 employees, 5 departments, ~100 daily tasks, multiple projects, deadlines, priorities and customer requests**. Normally a manager manually checks spreadsheets, asks for updates, misses deadlines, guesses who is overloaded and writes reports by hand.

**OpsVeyor automates that manager's brain.** It reads the task register and employee roster, then answers the questions an operations director actually asks:

| A normal dashboard says… | OpsVeyor says… |
| --- | --- |
| *"14 tasks are overdue."* | *"14 tasks are overdue. **Support is the bottleneck** (score 59.1/100, 9.3-day cycle vs 5-day target). **Saami is at 126% utilization** while **Taha is at 30%** — here are **4 skill-matched reassignments** you can make today, and 7 tasks need executive escalation."* |

Every number is calculated with an **explicit, documented formula** — no black-box machine learning. Every recommendation is an auditable rule with a threshold in [`src/config.py`](src/config.py).

> <img src="docs/icons/target.svg" width="18" height="18" align="absmiddle" alt=""/> **Built for a COO / Director of Operations career story:** it demonstrates workflow management, capacity planning, SLA governance, bottleneck analysis, automated reporting and evidence-based simulation — not just Python charts.

---

## <img src="docs/icons/image.svg" width="18" height="18" align="absmiddle" alt=""/> Screenshots & Visuals

<div align="center">

### <img src="docs/icons/chart.svg" width="18" height="18" align="absmiddle" alt=""/> Live Dashboard & Automated Observations
<img src="docs/images/Dashboard%20Hero.jpeg" alt="OpsVeyor dashboard hero" width="880"/>

### <img src="docs/icons/users.svg" width="18" height="18" align="absmiddle" alt=""/> Workforce Capacity & Redistribution
<img src="docs/images/Workforce%20Tab.jpeg" alt="Workforce tab with utilization metrics and employee load table" width="880"/>

### <img src="docs/icons/flask.svg" width="18" height="18" align="absmiddle" alt=""/> What-If Decision Simulation
<img src="docs/images/Simulation%20Tab.jpeg" alt="Simulation section with employee unavailable scenario" width="880"/>

### <img src="docs/icons/monitor.svg" width="18" height="18" align="absmiddle" alt=""/> Mobile Layout (automatic)
<img src="docs/images/Mobile%20Dashboard.jpeg" alt="OpsVeyor dashboard on a phone with two-across KPI cards and pill navigation" width="340"/>

</div>

> **Responsive by design:** the workspace fills the browser width (press **Full screen** to hide the sidebar), KPI cards auto-fit (four across on desktop, three on tablet, two on phones), every chart, table, form and the spreadsheet editor sits in a bordered card, and the seven section pill buttons are bound to the URL (`?page=…`) so refreshing on any device keeps your place and the card layout.

### <img src="docs/icons/trend-up.svg" width="18" height="18" align="absmiddle" alt=""/> Analytics Charts (auto-generated)

| <img src="docs/icons/building.svg" width="18" height="18" align="absmiddle" alt=""/> Department Bottleneck Ranking | <img src="docs/icons/user.svg" width="18" height="18" align="absmiddle" alt=""/> Employee Workload & Capacity |
| :---: | :---: |
| <img src="docs/images/Department%20Bottlenecks.svg" width="430"/> | <img src="docs/images/Employee%20Workload.svg" width="430"/> |

| <img src="docs/icons/alert.svg" width="18" height="18" align="absmiddle" alt=""/> Escalation Queue by Level |
| :---: |
| <img src="docs/images/Escalation%20Queue.svg" width="520"/> |

---

## <img src="docs/icons/layers.svg" width="18" height="18" align="absmiddle" alt=""/> The Workspace Sections

| # | Module | What it does | Key file |
| ---: | --- | --- | --- |
| 01 | <img src="docs/icons/chart.svg" width="18" height="18" align="absmiddle" alt=""/> **Operations Dashboard** | 17 KPIs, completion/SLA/on-time rates, Operational Efficiency Index, automated observations | [`src/kpis.py`](src/kpis.py) · [`src/intelligence.py`](src/intelligence.py) |
| 02 | <img src="docs/icons/check.svg" width="18" height="18" align="absmiddle" alt=""/> **Task & Workflow Management** | Create/assign/progress tasks, priority→SLA defaults, smart assignment, delayed-workflow grouping | [`src/tasks.py`](src/tasks.py) |
| 03 | <img src="docs/icons/users.svg" width="18" height="18" align="absmiddle" alt=""/> **Workforce Management** | Planned utilization, overload/underload detection, skill-aware task redistribution | [`src/workforce.py`](src/workforce.py) |
| 04 | <img src="docs/icons/clock.svg" width="18" height="18" align="absmiddle" alt=""/> **SLA & Deadline Monitoring** | Dual clock (SLA hours + calendar deadline), delay %, 4-level escalation queue | [`src/sla.py`](src/sla.py) |
| 05 | <img src="docs/icons/funnel.svg" width="18" height="18" align="absmiddle" alt=""/> **Bottleneck Detection** | Weighted department score, recurring delayed task types, process-cycle efficiency | [`src/bottlenecks.py`](src/bottlenecks.py) |
| 06 | <img src="docs/icons/report.svg" width="18" height="18" align="absmiddle" alt=""/> **Automated Reporting** | Daily brief, weekly summary, 9 CSVs, 9-sheet Excel, executive PDF, 3 charts | [`src/reporting.py`](src/reporting.py) |
| 07 | <img src="docs/icons/flask.svg" width="18" height="18" align="absmiddle" alt=""/> **Decision Support & Simulation** | Employee absence, ±volume, deadline change, added capacity — before/after KPI deltas | [`src/simulation.py`](src/simulation.py) |
| 08 | <img src="docs/icons/check.svg" width="18" height="18" align="absmiddle" alt=""/> **Approvals Inbox** | Tasks waiting in review with one-click approve or return-to-progress actions | [`src/dashboard.py`](src/dashboard.py) |
| 09 | <img src="docs/icons/calendar.svg" width="18" height="18" align="absmiddle" alt=""/> **Operating Calendar** | Due-today, next-7-days, next-14-days and overdue-now agenda | [`src/dashboard.py`](src/dashboard.py) |

### <img src="docs/icons/chip.svg" width="18" height="18" align="absmiddle" alt=""/> The Operational Intelligence engine

Eight rule-based observations (`OBS-01` → `OBS-08`) turn metrics into **evidence + intervention**:

- <img src="docs/icons/dot.svg" width="18" height="18" align="absmiddle" alt=""/> **OBS-01** Department bottleneck · <img src="docs/icons/dot-outline.svg" width="18" height="18" align="absmiddle" alt=""/> **OBS-02** Workload imbalance · <img src="docs/icons/alert.svg" width="18" height="18" align="absmiddle" alt=""/> **OBS-03** Deadline intervention
- <img src="docs/icons/trend-down.svg" width="18" height="18" align="absmiddle" alt=""/> **OBS-04** SLA below target · <img src="docs/icons/ban.svg" width="18" height="18" align="absmiddle" alt=""/> **OBS-05** Blocked work · <img src="docs/icons/repeat.svg" width="18" height="18" align="absmiddle" alt=""/> **OBS-06** Recurring delays
- <img src="docs/icons/clock.svg" width="18" height="18" align="absmiddle" alt=""/> **OBS-07** Waiting-dominated process · <img src="docs/icons/bulb.svg" width="18" height="18" align="absmiddle" alt=""/> **OBS-08** Reusable capacity

---

## <img src="docs/icons/wrench.svg" width="18" height="18" align="absmiddle" alt=""/> Technology Stack

| Technology | Where it is used |
| --- | --- |
| ![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white) | Core calculation engine, CLI, simulations |
| ![Pandas](https://img.shields.io/badge/Pandas-150458?logo=pandas&logoColor=white) | Data loading, validation, aggregation |
| ![NumPy](https://img.shields.io/badge/NumPy-013243?logo=numpy&logoColor=white) | Numerical calculations |
| ![Matplotlib](https://img.shields.io/badge/Matplotlib-11557C?logo=matplotlib&logoColor=white) | Bottleneck, workload and escalation charts |
| ![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white) | Responsive card workspace: pill navigation, spreadsheet editor, upload mapping |
| ![Google Colab](https://img.shields.io/badge/Google%20Colab-F9AB00?logo=googlecolab&logoColor=black) | Five step-by-step notebooks |
| ![Google Sheets](https://img.shields.io/badge/Google%20Sheets-34A853?logo=google-sheets&logoColor=white) | Optional live operational data source |
| ![Apps Script](https://img.shields.io/badge/Google%20Apps%20Script-4285F4?logo=googleapps&logoColor=white) | Time-driven + on-edit alert automation |
| ![ReportLab](https://img.shields.io/badge/ReportLab-PDF-CC2222?logo=adobeacrobatreader&logoColor=white) | Executive PDF brief |
| ![OpenPyXL](https://img.shields.io/badge/OpenPyXL-Excel-217346?logo=microsoft-excel&logoColor=white) | Multi-sheet Excel workbook |
| ![pytest](https://img.shields.io/badge/pytest-2E9E4B?logo=pytest&logoColor=white) | 30 unit + workflow + UI tests |
| ![GitHub Actions](https://img.shields.io/badge/GitHub%20Actions-CI-2088FF?logo=githubactions&logoColor=white) | Validate → test → report on every push |

---

## <img src="docs/icons/building.svg" width="18" height="18" align="absmiddle" alt=""/> Architecture

```
  [Manager] Employees / Operations Manager
        │  enter tasks · update status · review performance
        ↓
  [Sheets]  Google Sheets  (Stage 1 data source)  ── [Auto]  Apps Script triggers / email alerts
        │  (or local CSV files)
        ↓
  [Python]  Python core  (src/)
        ├── data.py            validation + single source of derived fields
        ├── config.py          all thresholds & KPI weights
        ├── kpis.py            dashboard KPIs + Efficiency Index
        ├── tasks.py           task lifecycle + smart assignment
        ├── workforce.py       capacity, utilization, redistribution
        ├── sla.py             SLA clock + escalation queue
        ├── bottlenecks.py     department / task-type bottlenecks
        ├── intelligence.py    OBS-01…OBS-08 management observations
        ├── simulation.py      4 deterministic what-if scenarios
        ├── reporting.py       Markdown · CSV · Excel · PDF · charts
        ├── sheets.py          optional Google Sheets API adapter
        ├── cli.py             command-line pipeline
        └── dashboard.py      Streamlit UI (same engine, no duplicate logic)
        ↓
  [Chart]  Analytics  ·  [Alert]  Alerts  ·  [Report]  Reports  ·  [Idea]  Recommendations
        ↓
  [GitHub]  GitHub  (version control · tests · CI · documentation)
```

> <img src="docs/icons/pin.svg" width="18" height="18" align="absmiddle" alt=""/> **Colab is for development and demonstration, not a permanently running backend.** For continuous company deployment, scheduled processing moves to Cloud Run / Cloud Scheduler + PostgreSQL with SSO/RBAC — see [`docs/Deployment.md`](docs/Deployment.md).

---

## <img src="docs/icons/cloud.svg" width="18" height="18" align="absmiddle" alt=""/> Use it in your browser — no Python needed

**Live app:** [https://opsveyor.streamlit.app/](https://opsveyor.streamlit.app/)

The redesigned web console is built for non-technical managers:

1. Open the app and choose **Upload my file** in the sidebar.
2. Drop a CSV or Excel export from Google Sheets, Asana, Jira or Trello.
3. Columns are mapped automatically (adjust in the expander if needed); an employee roster is inferred from the owner column when you don't upload one.
4. Explore the card-based dashboard, SLA queue, workload, bottlenecks and what-if simulations, then download the report.

A ready-to-fill **CSV template** is available from the sidebar. To publish your own free public URL, follow the click-by-click guide in [`docs/Production Deployment.md`](docs/Production%20Deployment.md) (Streamlit Community Cloud, about 5 minutes). The cloud entry point is [`streamlit_app.py`](streamlit_app.py).

---

## <img src="docs/icons/rocket.svg" width="18" height="18" align="absmiddle" alt=""/> Quick Start — Step by Step

You need **Python 3.10 or newer** (the project is tested on Python 3.14). Check it first:

```bash
python --version      # Windows
python3 --version     # macOS / Linux
```

### <img src="docs/icons/windows.svg" width="18" height="18" align="absmiddle" alt=""/> Windows

**1. Get the code** — open **PowerShell** or **Windows Terminal**:

```powershell
cd $HOME
git clone https://github.com/abdullahsaami/OpsVeyor.git
cd OpsVeyor
```

> Don't have Git? Download the ZIP from the green **Code → Download ZIP** button on GitHub, extract it, and `cd` into the extracted folder.

**2. Create and activate a virtual environment:**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks the activation script, run this once and try again:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

**3. Install dependencies:**

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

**4. Verify the installation:**

```powershell
python -m src.cli validate
python -m pytest
```

You should see `Validation passed: 189 tasks, 20 employees` and **30 passed**.

**5. Generate the full report bundle:**

```powershell
python -m src.cli run --as-of 2026-12-30 --out reports
```

**6. Launch the dashboard:**

```powershell
python -m src.cli dashboard
```

Your browser opens at **http://localhost:8501** (or the port Streamlit prints). To stop it, press `Ctrl + C` in the terminal.

---

### <img src="docs/icons/apple.svg" width="18" height="18" align="absmiddle" alt=""/> macOS

**1. Get the code** — open **Terminal** (`Cmd + Space`, type *Terminal*):

```bash
cd ~
git clone https://github.com/abdullahsaami/OpsVeyor.git
cd OpsVeyor
```

**2. Create and activate a virtual environment:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

**3. Install dependencies:**

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

**4. Verify:**

```bash
python -m src.cli validate
python -m pytest
```

**5. Generate reports and launch the dashboard:**

```bash
python -m src.cli run --as-of 2026-12-30 --out reports
python -m src.cli dashboard
```

> <img src="docs/icons/bulb.svg" width="18" height="18" align="absmiddle" alt=""/> If `python3` or `git` is missing, install Homebrew first (`https://brew.sh`), then `brew install python git`.

---

### <img src="docs/icons/terminal.svg" width="18" height="18" align="absmiddle" alt=""/> Linux (Ubuntu / Debian / Fedora)

**1. Install system prerequisites (Ubuntu/Debian):**

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip git
```

Fedora/RHEL equivalent:

```bash
sudo dnf install -y python3 python3-pip git
```

**2. Get the code:**

```bash
cd ~
git clone https://github.com/abdullahsaami/OpsVeyor.git
cd OpsVeyor
```

**3. Create and activate a virtual environment:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

**4. Install dependencies:**

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

**5. Verify, generate reports, launch:**

```bash
python -m src.cli validate
python -m pytest
python -m src.cli run --as-of 2026-12-30 --out reports
python -m src.cli dashboard
```

> <img src="docs/icons/wrench.svg" width="18" height="18" align="absmiddle" alt=""/> On a headless server, Streamlit still works over SSH: run it with
> `streamlit run src/dashboard.py --server.address 0.0.0.0` and forward the port
> (`ssh -L 8501:localhost:8501 user@server`).

---

### <img src="docs/icons/cloud.svg" width="18" height="18" align="absmiddle" alt=""/> Google Colab (no install)

1. Open [`notebooks/01 - Data Setup.ipynb`](notebooks/01%20-%20Data%20Setup.ipynb) in Google Colab (or upload the five notebooks from the `notebooks/` folder).
2. In the first cell, replace `REPO_URL` with `https://github.com/abdullahsaami/OpsVeyor.git` and run the cell — it clones the repo and installs dependencies.
3. Run notebooks **01 → 05** in order:

| Notebook | What you learn |
| --- | --- |
| [01 - Data Setup](notebooks/01%20-%20Data%20Setup.ipynb) | Schema, validation, derived fields, optional Sheets |
| [02 - Data Analysis](notebooks/02%20-%20Data%20Analysis.ipynb) | KPIs, departments, task types, charts |
| [03 - Workflow Automation](notebooks/03%20-%20Workflow%20Automation.ipynb) | Create/assign tasks, redistribution |
| [04 - SLA Monitoring](notebooks/04%20-%20SLA%20Monitoring.ipynb) | SLA clock, escalation queue |
| [05 - Operational Intelligence](notebooks/05%20-%20Operational%20Intelligence.ipynb) | Observations, simulations, report export |

---

### <img src="docs/icons/link.svg" width="18" height="18" align="absmiddle" alt=""/> Optional: connect live Google Sheets

1. Create a Google Sheet with tabs **`Tasks`**, **`Employees`**, **`Alerts`** and paste the headers from [`data/Sample Data.csv`](data/Sample%20Data.csv) and [`data/Employees.csv`](data/Employees.csv).
2. Create a service account in Google Cloud, enable the **Google Sheets API**, and share the sheet with the service-account email as **Editor**.
3. Set credentials **without ever putting keys in code**:

   - <img src="docs/icons/windows.svg" width="18" height="18" align="absmiddle" alt=""/> PowerShell: `$env:OPSVEYOR_SPREADSHEET_ID="..."` and `$env:GOOGLE_APPLICATION_CREDENTIALS="C:\path\key.json"`
   - <img src="docs/icons/apple.svg" width="18" height="18" align="absmiddle" alt=""/><img src="docs/icons/terminal.svg" width="18" height="18" align="absmiddle" alt=""/> macOS/Linux: `export OPSVEYOR_SPREADSHEET_ID="..."` and `export GOOGLE_APPLICATION_CREDENTIALS="/path/key.json"`
   - <img src="docs/icons/cloud.svg" width="18" height="18" align="absmiddle" alt=""/> Colab: store both values in **Colab Secrets** (`OPSVEYOR_SPREADSHEET_ID`, `OPSVEYOR_SERVICE_ACCOUNT_JSON`).

4. Run `python -m src.cli run --sheets`.
5. *(Optional)* Paste [`Apps Script/Code.gs`](Apps%20Script/Code.gs) into **Extensions → Apps Script**, then add a daily trigger for `dailyOpsCheck` and an on-edit trigger for `onTaskEdit`. Set script property `MANAGER_EMAIL` for email digests.

---

## <img src="docs/icons/chart.svg" width="18" height="18" align="absmiddle" alt=""/> How to Use It Every Day

```bash
# Validate your task & employee files
python -m src.cli validate

# Generate the full report bundle for today
python -m src.cli run --as-of 2026-12-30 --out reports

# Test a decision before making it
python -m src.cli simulate --scenario volume_change --pct 30
python -m src.cli simulate --scenario employee_unavailable --employee "Saami"
python -m src.cli simulate --scenario deadline_change --task-ids T-1116 T-1133 --shift-days 7
python -m src.cli simulate --scenario add_capacity --department Support --additional-hours 8

# Open the interactive dashboard
python -m src.cli dashboard
```

**Manager's daily loop:**

1. <img src="docs/icons/edit.svg" width="18" height="18" align="absmiddle" alt=""/> Upload the latest export, then update tasks directly in the **02 Tasks & Workflows** spreadsheet grid (edit cells, add rows) and **Save edits** / **Download edited CSV**.
2. Run the pipeline (or open the Colab notebook / web console).
3. <img src="docs/icons/eye.svg" width="18" height="18" align="absmiddle" alt=""/> Read `Daily Operational Report.md` → observations + alert queue.
4. <img src="docs/icons/repeat.svg" width="18" height="18" align="absmiddle" alt=""/> Open `Redistribution.csv` for safe task moves.
5. <img src="docs/icons/flask.svg" width="18" height="18" align="absmiddle" alt=""/> Run a simulation before reassigning people or moving deadlines.
6. <img src="docs/icons/send.svg" width="18" height="18" align="absmiddle" alt=""/> Share `Executive Brief.pdf` or `OpsVeyor Report.xlsx` with leadership.

---

## <img src="docs/icons/folder.svg" width="18" height="18" align="absmiddle" alt=""/> Sample Dataset

The generator builds **SADA**, a fictional 20-person / 5-department company with deliberately designed operational problems so every rule is demonstrable. Regenerate it any time:

```bash
python "data/Generate Sample Data.py"
```

| Fact | Value |
| --- | ---: |
| Total tasks | **189** |
| Completed | **110** |
| Active | **79** |
| Overdue | **14** |
| Due within 2 days | **9** |
| Blocked | **4** |
| Completion rate | **58.2%** |
| SLA compliance | **63.0%** |
| On-time delivery | **76.4%** |
| Operational Efficiency Index | **67.5 / 100** |

**The designed story:**

- <img src="docs/icons/building.svg" width="18" height="18" align="absmiddle" alt=""/> **Support is the bottleneck** — 9.3-day average cycle vs a 5-day target, 20.7% of active tasks overdue, 56.1% SLA breach rate.
- <img src="docs/icons/scales.svg" width="18" height="18" align="absmiddle" alt=""/> **Workload imbalance** — **Saami** holds 15 active tasks (~126% utilized) while **Taha** holds 4 short tasks (~30%). Four skill-matched reassignments are generated automatically.
- <img src="docs/icons/alert.svg" width="18" height="18" align="absmiddle" alt=""/> **Deadline pressure** — 14 overdue tasks, 7 executive-level escalations.

> <img src="docs/icons/users.svg" width="18" height="18" align="absmiddle" alt=""/> The 20 names in the demo are placeholders. Replace them in `data/Generate Sample Data.py` (or directly in the CSVs) with your own team.

---

## <img src="docs/icons/package.svg" width="18" height="18" align="absmiddle" alt=""/> Generated Reports

After `python -m src.cli run`, the [`reports/`](reports/) folder contains:

| File | Purpose |
| --- | --- |
| <img src="docs/icons/file.svg" width="18" height="18" align="absmiddle" alt=""/> [Daily Operational Report.md](reports/Daily%20Operational%20Report.md) | One-page daily manager brief |
| <img src="docs/icons/calendar.svg" width="18" height="18" align="absmiddle" alt=""/> [Weekly Management Summary.md](reports/Weekly%20Management%20Summary.md) | Throughput, bottlenecks, capacity, moves |
| <img src="docs/icons/file.svg" width="18" height="18" align="absmiddle" alt=""/> [Executive Brief.pdf](reports/Executive%20Brief.pdf) | Leadership-ready PDF |
| <img src="docs/icons/grid.svg" width="18" height="18" align="absmiddle" alt=""/> [OpsVeyor Report.xlsx](reports/OpsVeyor%20Report.xlsx) | 9-sheet Excel workbook |
| <img src="docs/icons/report.svg" width="18" height="18" align="absmiddle" alt=""/> `KPIs.csv` · `Alerts.csv` · `Observations.csv` · `Workload.csv` · `Redistribution.csv` · `SLA Summary.csv` · `Department Performance.csv` · `Task Type Delays.csv` · `Tasks Enriched.csv` | Every table as CSV |
| <img src="docs/icons/image.svg" width="18" height="18" align="absmiddle" alt=""/> `charts/` | Bottleneck, workload and escalation charts (vector SVG + PNG) |
| <img src="docs/icons/flask.svg" width="18" height="18" align="absmiddle" alt=""/> `simulations/` | Before/after comparison for every what-if run |
| <img src="docs/icons/receipt.svg" width="18" height="18" align="absmiddle" alt=""/> [Snapshot.json](reports/Snapshot.json) | Machine-readable KPI + observation snapshot |

---

## <img src="docs/icons/archive.svg" width="18" height="18" align="absmiddle" alt=""/> Project Structure

```
OpsVeyor/
├── notebooks/
│   ├── 01 - Data Setup.ipynb
│   ├── 02 - Data Analysis.ipynb
│   ├── 03 - Workflow Automation.ipynb
│   ├── 04 - SLA Monitoring.ipynb
│   ├── 05 - Operational Intelligence.ipynb
│   └── Generate Notebooks.py
├── src/
│   ├── config.py                 # all thresholds & weights
│   ├── paths.py
│   ├── data.py                   # validation + derived fields
│   ├── kpis.py                   # KPIs + Efficiency Index
│   ├── tasks.py                  # task lifecycle + assignment
│   ├── workforce.py              # capacity + redistribution
│   ├── sla.py                    # SLA + escalations
│   ├── bottlenecks.py            # bottleneck + flow analysis
│   ├── intelligence.py           # OBS-01…OBS-08 rules
│   ├── simulation.py             # what-if engine
│   ├── reporting.py              # all export formats
│   ├── sheets.py                 # Google Sheets adapter
│   ├── ingest.py                 # CSV/Excel upload + column mapping
│   ├── ui_theme.py               # Operations Ledger design system
│   ├── charts.py                 # dashboard figures
│   ├── cli.py                    # command-line interface
│   └── dashboard.py              # Streamlit card console
├── data/
│   ├── Sample Data.csv           # 189 tasks
│   ├── Employees.csv             # 20 employees
│   └── Generate Sample Data.py   # deterministic generator (seed 42)
├── Apps Script/
│   └── Code.gs                   # Sheets trigger automation
├── reports/                            # generated outputs (committed as samples)
├── tests/
│   ├── conftest.py
│   ├── Core Tests.py
│   ├── Workflow Tests.py
│   ├── Ingest Tests.py
│   └── UI Tests.py
├── docs/
│   ├── Metrics Dictionary.md     # every formula explained
│   ├── Architecture.md
│   ├── User Guide.md
│   ├── Deployment.md
│   ├── Production Deployment.md  # publish + office workflow + video script
│   ├── LinkedIn Update Kit.md
│   ├── Interview Guide.md
│   ├── icons/                    # black-and-white SVG icon set
│   └── images/                   # README screenshots
├── .github/workflows/ci.yml
├── .streamlit/config.toml        # hosted theme (warm ledger)
├── streamlit_app.py              # Streamlit Cloud entry point
├── pyproject.toml
├── requirements.txt
├── README.md
├── LICENSE
└── .gitignore
```

---

## <img src="docs/icons/flask.svg" width="18" height="18" align="absmiddle" alt=""/> Testing

```bash
python -m pytest
```

```
..............................   [100%]
30 passed
```

Tests cover: validation rules, exact KPI formulas on hand-built datasets, escalation thresholds, bottleneck scoring, redistribution constraints, all four simulations, report/PDF/Excel generation, Sheets helpers, CSV/Excel upload mapping, and the permanent card layout + URL-persisted navigation. CI runs the same checks on every push via [`.github/workflows/ci.yml`](.github/workflows/ci.yml).

---

## <img src="docs/icons/book.svg" width="18" height="18" align="absmiddle" alt=""/> Documentation

- <img src="docs/icons/ruler.svg" width="18" height="18" align="absmiddle" alt=""/> [Metrics Dictionary](docs/Metrics%20Dictionary.md) — the exact formula behind every number
- <img src="docs/icons/building.svg" width="18" height="18" align="absmiddle" alt=""/> [Architecture](docs/Architecture.md) — modules, data contract, deployment stages
- <img src="docs/icons/compass.svg" width="18" height="18" align="absmiddle" alt=""/> [User Guide](docs/User%20Guide.md) — CLI, Colab, Sheets and Apps Script setup
- <img src="docs/icons/rocket.svg" width="18" height="18" align="absmiddle" alt=""/> [Deployment](docs/Deployment.md) — Stage 3 production architecture (Cloud Run + PostgreSQL + RBAC)
- <img src="docs/icons/cloud.svg" width="18" height="18" align="absmiddle" alt=""/> [Production Deployment & Go-Live](docs/Production%20Deployment.md) — publish a free public URL, office workflow, refresh/reboot troubleshooting, and demo-video script
- <img src="docs/icons/link.svg" width="18" height="18" align="absmiddle" alt=""/> [LinkedIn Update Kit](docs/LinkedIn%20Update%20Kit.md) — exact project fields, skills, featured items and announcement post
- <img src="docs/icons/mic.svg" width="18" height="18" align="absmiddle" alt=""/> [Interview Guide](docs/Interview%20Guide.md) — how to defend every decision in an operations interview

---

## <img src="docs/icons/map.svg" width="18" height="18" align="absmiddle" alt=""/> Roadmap

- [ ] <img src="docs/icons/clock.svg" width="18" height="18" align="absmiddle" alt=""/> Business-hours SLA calendar with holidays
- [ ] <img src="docs/icons/calendar.svg" width="18" height="18" align="absmiddle" alt=""/> Rolling multi-week capacity horizon + skill matrix UI
- [ ] <img src="docs/icons/spark.svg" width="18" height="18" align="absmiddle" alt=""/> Predictive SLA-risk scoring **after** the rule baseline is validated
- [ ] <img src="docs/icons/database.svg" width="18" height="18" align="absmiddle" alt=""/> PostgreSQL repository + audit event log
- [ ] <img src="docs/icons/lock.svg" width="18" height="18" align="absmiddle" alt=""/> SSO and role-based access (employee / manager / executive)
- [ ] <img src="docs/icons/cloud.svg" width="18" height="18" align="absmiddle" alt=""/> Scheduled Cloud Run jobs + email/Slack digests

---

## <img src="docs/icons/warning.svg" width="18" height="18" align="absmiddle" alt=""/> Known Limitations

- SLA/age math uses **calendar hours/days**, not business hours (a documented single-function change in `src/data.py`).
- Utilization compares all active planned hours to one week of capacity; long backlogs suit a rolling horizon.
- Volume simulations clone the existing task mix rather than forecasting arrivals.
- Stages 1–2 have no authentication/database; the production design is documented but not implemented.
- All company data is **illustrative mock data**, not actual company performance.

---

## <img src="docs/icons/file.svg" width="18" height="18" align="absmiddle" alt=""/> License

Released under the [MIT License](LICENSE). Built as a portfolio flagship project to demonstrate operations management, operational intelligence and production-minded Python engineering.

<div align="center">

**<img src="docs/icons/star.svg" width="18" height="18" align="absmiddle" alt=""/> If this project helps you think about operations differently, star the repository.**

*Built with curiosity, pandas, and a lot of overdue tasks.* <img src="docs/icons/compass.svg" width="18" height="18" align="absmiddle" alt=""/>

</div>
