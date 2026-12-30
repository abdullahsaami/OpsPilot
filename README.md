<div align="center">

# 🧭 OpsPilot

### Intelligent Operations Management & Workflow Automation System

**One system to monitor · manage · automate · and optimize business operations**

*A real operations management system — not another notebook of charts.*

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-Data%20Engine-150458?style=for-the-badge&logo=pandas&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![Google Colab](https://img.shields.io/badge/Google%20Colab-Notebooks-F9AB00?style=for-the-badge&logo=googlecolab&logoColor=black)
![Google Sheets](https://img.shields.io/badge/Google%20Sheets-Integration-34A853?style=for-the-badge&logo=google-sheets&logoColor=white)
![Tests](https://img.shields.io/badge/Tests-21%20passing-2ECC71?style=for-the-badge&logo=pytest&logoColor=white)
![CI](https://img.shields.io/badge/CI-GitHub%20Actions-2088FF?style=for-the-badge&logo=githubactions&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-222222?style=for-the-badge&logo=mit&logoColor=white)

<br/>

<img src="docs/images/Dashboard%20Hero.jpeg" alt="OpsPilot dashboard showing 189 tasks, 110 completed, 79 active, 14 overdue and the Operational Efficiency Index" width="920"/>

<sub>🖥️ The OpsPilot operations dashboard — live KPIs and automated management observations from the demo company.</sub>

</div>

---

## 📑 Table of Contents

- [🌟 What is OpsPilot?](#-what-is-opspilot)
- [🖼️ Screenshots & Visuals](#️-screenshots--visuals)
- [🧩 The Seven Modules](#-the-seven-modules)
- [🛠️ Technology Stack](#️-technology-stack)
- [🏗️ Architecture](#️-architecture)
- [🚀 Quick Start — Step by Step](#-quick-start--step-by-step)
  - [🪟 Windows](#-windows)
  - [🍎 macOS](#-macos)
  - [🐧 Linux](#-linux)
  - [☁️ Google Colab (no install)](#️-google-colab-no-install)
- [📊 How to Use It Every Day](#-how-to-use-it-every-day)
- [📁 Sample Dataset](#-sample-dataset)
- [📦 Generated Reports](#-generated-reports)
- [🗂️ Project Structure](#️-project-structure)
- [🧪 Testing](#-testing)
- [📚 Documentation](#-documentation)
- [🗺️ Roadmap](#️-roadmap)
- [⚠️ Known Limitations](#️-known-limitations)
- [📄 License](#-license)

---

## 🌟 What is OpsPilot?

Imagine a small company with **20 employees, 5 departments, ~100 daily tasks, multiple projects, deadlines, priorities and customer requests**. Normally a manager manually checks spreadsheets, asks for updates, misses deadlines, guesses who is overloaded and writes reports by hand.

**OpsPilot automates that manager's brain.** It reads the task register and employee roster, then answers the questions an operations director actually asks:

| A normal dashboard says… | OpsPilot says… |
| --- | --- |
| *"14 tasks are overdue."* | *"14 tasks are overdue. **Support is the bottleneck** (score 59.1/100, 9.3-day cycle vs 5-day target). **Saami is at 126% utilization** while **Taha is at 30%** — here are **4 skill-matched reassignments** you can make today, and 7 tasks need executive escalation."* |

Every number is calculated with an **explicit, documented formula** — no black-box machine learning. Every recommendation is an auditable rule with a threshold in [`src/config.py`](src/config.py).

> 🎯 **Built for a COO / Director of Operations career story:** it demonstrates workflow management, capacity planning, SLA governance, bottleneck analysis, automated reporting and evidence-based simulation — not just Python charts.

---

## 🖼️ Screenshots & Visuals

<div align="center">

### 📊 Live Dashboard & Automated Observations
<img src="docs/images/Dashboard%20Hero.jpeg" alt="OpsPilot dashboard hero" width="880"/>

### 👥 Workforce Capacity & Redistribution
<img src="docs/images/Workforce%20Tab.jpeg" alt="Workforce tab with utilization metrics and employee load table" width="880"/>

### 🧪 What-If Decision Simulation
<img src="docs/images/Simulation%20Tab.jpeg" alt="Simulation tab with employee unavailable scenario" width="880"/>

</div>

### 📈 Analytics Charts (auto-generated)

| 🏢 Department Bottleneck Ranking | 👷 Employee Workload & Capacity |
| :---: | :---: |
| <img src="docs/images/Department%20Bottlenecks.png" width="430"/> | <img src="docs/images/Employee%20Workload.png" width="430"/> |

| 🚨 Escalation Queue by Level |
| :---: |
| <img src="docs/images/Escalation%20Queue.png" width="520"/> |

---

## 🧩 The Seven Modules

| # | Module | What it does | Key file |
| ---: | --- | --- | --- |
| 01 | 📊 **Operations Dashboard** | 17 KPIs, completion/SLA/on-time rates, Operational Efficiency Index, automated observations | [`src/kpis.py`](src/kpis.py) · [`src/intelligence.py`](src/intelligence.py) |
| 02 | ✅ **Task & Workflow Management** | Create/assign/progress tasks, priority→SLA defaults, smart assignment, delayed-workflow grouping | [`src/tasks.py`](src/tasks.py) |
| 03 | 👥 **Workforce Management** | Planned utilization, overload/underload detection, skill-aware task redistribution | [`src/workforce.py`](src/workforce.py) |
| 04 | ⏰ **SLA & Deadline Monitoring** | Dual clock (SLA hours + calendar deadline), delay %, 4-level escalation queue | [`src/sla.py`](src/sla.py) |
| 05 | 🚧 **Bottleneck Detection** | Weighted department score, recurring delayed task types, process-cycle efficiency | [`src/bottlenecks.py`](src/bottlenecks.py) |
| 06 | 📑 **Automated Reporting** | Daily brief, weekly summary, 9 CSVs, 9-sheet Excel, executive PDF, 3 charts | [`src/reporting.py`](src/reporting.py) |
| 07 | 🧪 **Decision Support & Simulation** | Employee absence, ±volume, deadline change, added capacity — before/after KPI deltas | [`src/simulation.py`](src/simulation.py) |

### 🧠 The Operational Intelligence engine

Eight rule-based observations (`OBS-01` → `OBS-08`) turn metrics into **evidence + intervention**:

- 🔴 **OBS-01** Department bottleneck · 🟠 **OBS-02** Workload imbalance · 🚨 **OBS-03** Deadline intervention
- 📉 **OBS-04** SLA below target · 🚫 **OBS-05** Blocked work · 🔁 **OBS-06** Recurring delays
- 🐢 **OBS-07** Waiting-dominated process · 💡 **OBS-08** Reusable capacity

---

## 🛠️ Technology Stack

| Technology | Where it is used |
| --- | --- |
| ![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white) | Core calculation engine, CLI, simulations |
| ![Pandas](https://img.shields.io/badge/Pandas-150458?logo=pandas&logoColor=white) | Data loading, validation, aggregation |
| ![NumPy](https://img.shields.io/badge/NumPy-013243?logo=numpy&logoColor=white) | Numerical calculations |
| ![Matplotlib](https://img.shields.io/badge/Matplotlib-11557C?logo=matplotlib&logoColor=white) | Bottleneck, workload and escalation charts |
| ![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white) | Seven-tab interactive web dashboard |
| ![Google Colab](https://img.shields.io/badge/Google%20Colab-F9AB00?logo=googlecolab&logoColor=black) | Five step-by-step notebooks |
| ![Google Sheets](https://img.shields.io/badge/Google%20Sheets-34A853?logo=google-sheets&logoColor=white) | Optional live operational data source |
| ![Apps Script](https://img.shields.io/badge/Google%20Apps%20Script-4285F4?logo=googleapps&logoColor=white) | Time-driven + on-edit alert automation |
| ![ReportLab](https://img.shields.io/badge/ReportLab-PDF-CC2222?logo=adobeacrobatreader&logoColor=white) | Executive PDF brief |
| ![OpenPyXL](https://img.shields.io/badge/OpenPyXL-Excel-217346?logo=microsoft-excel&logoColor=white) | Multi-sheet Excel workbook |
| ![pytest](https://img.shields.io/badge/pytest-2E9E4B?logo=pytest&logoColor=white) | 21 unit + workflow tests |
| ![GitHub Actions](https://img.shields.io/badge/GitHub%20Actions-CI-2088FF?logo=githubactions&logoColor=white) | Validate → test → report on every push |

---

## 🏗️ Architecture

```
  👩‍💼 Employees / Operations Manager
        │  enter tasks · update status · review performance
        ▼
  📗 Google Sheets  (Stage 1 data source)  ── ⚡ Apps Script triggers / email alerts
        │  (or local CSV files)
        ▼
  🐍 Python core  (src/)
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
        ▼
  📊 Analytics  ·  🚨 Alerts  ·  📑 Reports  ·  💡 Recommendations
        ▼
  🐙 GitHub  (version control · tests · CI · documentation)
```

> 📌 **Colab is for development and demonstration, not a permanently running backend.** For continuous company deployment, scheduled processing moves to Cloud Run / Cloud Scheduler + PostgreSQL with SSO/RBAC — see [`docs/Deployment.md`](docs/Deployment.md).

---

## 🚀 Quick Start — Step by Step

You need **Python 3.10 or newer** (the project is tested on Python 3.14). Check it first:

```bash
python --version      # Windows
python3 --version     # macOS / Linux
```

### 🪟 Windows

**1️⃣ Get the code** — open **PowerShell** or **Windows Terminal**:

```powershell
cd $HOME
git clone https://github.com/abdullahsaami/OpsPilot.git
cd OpsPilot
```

> Don't have Git? Download the ZIP from the green **Code → Download ZIP** button on GitHub, extract it, and `cd` into the extracted folder.

**2️⃣ Create and activate a virtual environment:**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks the activation script, run this once and try again:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

**3️⃣ Install dependencies:**

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

**4️⃣ Verify the installation:**

```powershell
python -m src.cli validate
python -m pytest
```

You should see `Validation passed: 189 tasks, 20 employees` and **21 passed**.

**5️⃣ Generate the full report bundle:**

```powershell
python -m src.cli run --as-of 2026-12-30 --out reports
```

**6️⃣ Launch the dashboard:**

```powershell
python -m src.cli dashboard
```

Your browser opens at **http://localhost:8501** (or the port Streamlit prints). To stop it, press `Ctrl + C` in the terminal.

---

### 🍎 macOS

**1️⃣ Get the code** — open **Terminal** (`⌘ + Space`, type *Terminal*):

```bash
cd ~
git clone https://github.com/abdullahsaami/OpsPilot.git
cd OpsPilot
```

**2️⃣ Create and activate a virtual environment:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

**3️⃣ Install dependencies:**

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

**4️⃣ Verify:**

```bash
python -m src.cli validate
python -m pytest
```

**5️⃣ Generate reports and launch the dashboard:**

```bash
python -m src.cli run --as-of 2026-12-30 --out reports
python -m src.cli dashboard
```

> 🍺 If `python3` or `git` is missing, install Homebrew first (`https://brew.sh`), then `brew install python git`.

---

### 🐧 Linux (Ubuntu / Debian / Fedora)

**1️⃣ Install system prerequisites (Ubuntu/Debian):**

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip git
```

Fedora/RHEL equivalent:

```bash
sudo dnf install -y python3 python3-pip git
```

**2️⃣ Get the code:**

```bash
cd ~
git clone https://github.com/abdullahsaami/OpsPilot.git
cd OpsPilot
```

**3️⃣ Create and activate a virtual environment:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

**4️⃣ Install dependencies:**

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

**5️⃣ Verify, generate reports, launch:**

```bash
python -m src.cli validate
python -m pytest
python -m src.cli run --as-of 2026-12-30 --out reports
python -m src.cli dashboard
```

> 🔧 On a headless server, Streamlit still works over SSH: run it with
> `streamlit run src/dashboard.py --server.address 0.0.0.0` and forward the port
> (`ssh -L 8501:localhost:8501 user@server`).

---

### ☁️ Google Colab (no install)

1. Open [`notebooks/01 - Data Setup.ipynb`](notebooks/01%20-%20Data%20Setup.ipynb) in Google Colab (or upload the five notebooks from the `notebooks/` folder).
2. In the first cell, replace `REPO_URL` with `https://github.com/abdullahsaami/OpsPilot.git` and run the cell — it clones the repo and installs dependencies.
3. Run notebooks **01 → 05** in order:

| Notebook | What you learn |
| --- | --- |
| [01 - Data Setup](notebooks/01%20-%20Data%20Setup.ipynb) | Schema, validation, derived fields, optional Sheets |
| [02 - Data Analysis](notebooks/02%20-%20Data%20Analysis.ipynb) | KPIs, departments, task types, charts |
| [03 - Workflow Automation](notebooks/03%20-%20Workflow%20Automation.ipynb) | Create/assign tasks, redistribution |
| [04 - SLA Monitoring](notebooks/04%20-%20SLA%20Monitoring.ipynb) | SLA clock, escalation queue |
| [05 - Operational Intelligence](notebooks/05%20-%20Operational%20Intelligence.ipynb) | Observations, simulations, report export |

---

### 🔗 Optional: connect live Google Sheets

1. Create a Google Sheet with tabs **`Tasks`**, **`Employees`**, **`Alerts`** and paste the headers from [`data/Sample Data.csv`](data/Sample%20Data.csv) and [`data/Employees.csv`](data/Employees.csv).
2. Create a service account in Google Cloud, enable the **Google Sheets API**, and share the sheet with the service-account email as **Editor**.
3. Set credentials **without ever putting keys in code**:

   - 🪟 PowerShell: `$env:OPSPILOT_SPREADSHEET_ID="..."` and `$env:GOOGLE_APPLICATION_CREDENTIALS="C:\path\key.json"`
   - 🍎🐧 macOS/Linux: `export OPSPILOT_SPREADSHEET_ID="..."` and `export GOOGLE_APPLICATION_CREDENTIALS="/path/key.json"`
   - ☁️ Colab: store both values in **Colab Secrets** (`OPSPILOT_SPREADSHEET_ID`, `OPSPILOT_SERVICE_ACCOUNT_JSON`).

4. Run `python -m src.cli run --sheets`.
5. *(Optional)* Paste [`Apps Script/Code.gs`](Apps%20Script/Code.gs) into **Extensions → Apps Script**, then add a daily trigger for `dailyOpsCheck` and an on-edit trigger for `onTaskEdit`. Set script property `MANAGER_EMAIL` for email digests.

---

## 📊 How to Use It Every Day

```bash
# ✅ Validate your task & employee files
python -m src.cli validate

# 📑 Generate the full report bundle for today
python -m src.cli run --as-of 2026-12-30 --out reports

# 🧪 Test a decision before making it
python -m src.cli simulate --scenario volume_change --pct 30
python -m src.cli simulate --scenario employee_unavailable --employee "Saami"
python -m src.cli simulate --scenario deadline_change --task-ids T-1116 T-1133 --shift-days 7
python -m src.cli simulate --scenario add_capacity --department Support --additional-hours 8

# 🖥️ Open the interactive dashboard
python -m src.cli dashboard
```

**Manager's daily loop:**

1. 📝 Update tasks in the Sheet/CSV (status, dates, blockers).
2. ▶️ Run the pipeline (or the Colab notebook).
3. 👀 Read `Daily Operational Report.md` → observations + alert queue.
4. 🔁 Open `Redistribution.csv` for safe task moves.
5. 🧪 Run a simulation before reassigning people or moving deadlines.
6. 📤 Share `Executive Brief.pdf` or `OpsPilot Report.xlsx` with leadership.

---

## 📁 Sample Dataset

The generator builds **Northstar Services**, a fictional 20-person / 5-department company with deliberately designed operational problems so every rule is demonstrable. Regenerate it any time:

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

- 🏢 **Support is the bottleneck** — 9.3-day average cycle vs a 5-day target, 20.7% of active tasks overdue, 56.1% SLA breach rate.
- ⚖️ **Workload imbalance** — **Saami** holds 15 active tasks (~126% utilized) while **Taha** holds 4 short tasks (~30%). Four skill-matched reassignments are generated automatically.
- 🚨 **Deadline pressure** — 14 overdue tasks, 7 executive-level escalations.

> 🧑‍🤝‍🧑 The 20 names in the demo are placeholders. Replace them in `data/Generate Sample Data.py` (or directly in the CSVs) with your own team.

---

## 📦 Generated Reports

After `python -m src.cli run`, the [`reports/`](reports/) folder contains:

| File | Purpose |
| --- | --- |
| 📄 [Daily Operational Report.md](reports/Daily%20Operational%20Report.md) | One-page daily manager brief |
| 📆 [Weekly Management Summary.md](reports/Weekly%20Management%20Summary.md) | Throughput, bottlenecks, capacity, moves |
| 📕 [Executive Brief.pdf](reports/Executive%20Brief.pdf) | Leadership-ready PDF |
| 📗 [OpsPilot Report.xlsx](reports/OpsPilot%20Report.xlsx) | 9-sheet Excel workbook |
| 📋 `KPIs.csv` · `Alerts.csv` · `Observations.csv` · `Workload.csv` · `Redistribution.csv` · `SLA Summary.csv` · `Department Performance.csv` · `Task Type Delays.csv` · `Tasks Enriched.csv` | Every table as CSV |
| 🖼️ `charts/` | Bottleneck, workload and escalation PNGs |
| 🧪 `simulations/` | Before/after comparison for every what-if run |
| 🧾 [Snapshot.json](reports/Snapshot.json) | Machine-readable KPI + observation snapshot |

---

## 🗂️ Project Structure

```
OpsPilot/
├── 📓 notebooks/
│   ├── 01 - Data Setup.ipynb
│   ├── 02 - Data Analysis.ipynb
│   ├── 03 - Workflow Automation.ipynb
│   ├── 04 - SLA Monitoring.ipynb
│   ├── 05 - Operational Intelligence.ipynb
│   └── Generate Notebooks.py
├── 🐍 src/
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
│   ├── cli.py                    # command-line interface
│   └── dashboard.py              # Streamlit app
├── 🗃️ data/
│   ├── Sample Data.csv           # 189 tasks
│   ├── Employees.csv             # 20 employees
│   └── Generate Sample Data.py   # deterministic generator (seed 42)
├── ⚡ Apps Script/
│   └── Code.gs                   # Sheets trigger automation
├── 📑 reports/                   # generated outputs (committed as samples)
├── 🧪 tests/
│   ├── conftest.py
│   ├── Core Tests.py
│   └── Workflow Tests.py
├── 📚 docs/
│   ├── Metrics Dictionary.md     # every formula explained
│   ├── Architecture.md
│   ├── User Guide.md
│   ├── Deployment.md
│   ├── Interview Guide.md
│   └── images/                   # README screenshots
├── ⚙️ .github/workflows/ci.yml
├── pyproject.toml
├── requirements.txt
├── README.md
├── LICENSE
└── .gitignore
```

---

## 🧪 Testing

```bash
python -m pytest
```

```
.....................   [100%]
21 passed
```

Tests cover: validation rules, exact KPI formulas on hand-built datasets, escalation thresholds, bottleneck scoring, redistribution constraints, all four simulations, report/PDF/Excel generation and Sheets helpers. CI runs the same checks on every push via [`.github/workflows/ci.yml`](.github/workflows/ci.yml).

---

## 📚 Documentation

- 📐 [Metrics Dictionary](docs/Metrics%20Dictionary.md) — the exact formula behind every number
- 🏗️ [Architecture](docs/Architecture.md) — modules, data contract, deployment stages
- 🧭 [User Guide](docs/User%20Guide.md) — CLI, Colab, Sheets and Apps Script setup
- 🚀 [Deployment](docs/Deployment.md) — Stage 3 production architecture (Cloud Run + PostgreSQL + RBAC)
- 🎤 [Interview Guide](docs/Interview%20Guide.md) — how to defend every decision in an operations interview

---

## 🗺️ Roadmap

- [ ] 🕒 Business-hours SLA calendar with holidays
- [ ] 📅 Rolling multi-week capacity horizon + skill matrix UI
- [ ] 🔮 Predictive SLA-risk scoring **after** the rule baseline is validated
- [ ] 🗄️ PostgreSQL repository + audit event log
- [ ] 🔐 SSO and role-based access (employee / manager / executive)
- [ ] ☁️ Scheduled Cloud Run jobs + email/Slack digests

---

## ⚠️ Known Limitations

- SLA/age math uses **calendar hours/days**, not business hours (a documented single-function change in `src/data.py`).
- Utilization compares all active planned hours to one week of capacity; long backlogs suit a rolling horizon.
- Volume simulations clone the existing task mix rather than forecasting arrivals.
- Stages 1–2 have no authentication/database; the production design is documented but not implemented.
- All company data is **illustrative mock data**, not actual company performance.

---

## 📄 License

Released under the [MIT License](LICENSE). Built as a portfolio flagship project to demonstrate operations management, operational intelligence and production-minded Python engineering.

<div align="center">

**⭐ If this project helps you think about operations differently, star the repository.**

*Built with curiosity, pandas, and a lot of overdue tasks.* 🧭

</div>
