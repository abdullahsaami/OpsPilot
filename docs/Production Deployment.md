# Production Deployment & Go-Live Guide

OpsVeyor is now a complete, tested application with a web UI, CSV/Excel upload,
automatic column mapping, reports and simulations. The code is production-shaped;
the only things that require **your** accounts are hosting and a public URL.

---

## 1. What already works without any setup

- Runs locally on Windows, macOS and Linux (`python -m src.cli dashboard`).
- Opens the bundled demo company with one command.
- Accepts **your own CSV/Excel task export** directly in the sidebar — no Python
  knowledge needed by the manager once the app is running.
- Auto-maps common columns from Google Sheets, Asana, Jira and Trello.
- Generates Markdown, CSV, Excel and PDF reports.
- 25 automated tests + GitHub Actions CI.

## 2. Publish a public website (about 5 minutes, free)

Streamlit Community Cloud is the fastest host and runs the same code.

1. Make sure the latest code is pushed to
   `https://github.com/abdullahsaami/OpsVeyor`.
2. Open **https://share.streamlit.io** and click **Sign in** → **Continue with GitHub**.
   Authorize Streamlit to read the OpsVeyor repository when asked.
3. Click **Create app** (or **New app**).
4. Fill in:
   - **Repository:** `abdullahsaami/OpsVeyor`
   - **Branch:** `main`
   - **Main file path:** `streamlit_app.py`
   - **App URL (optional):** choose something like `opsveyor`
5. Click **Deploy!**. The first build takes 2–4 minutes (it installs
   `requirements.txt`).
6. When it finishes you get a permanent URL such as
   `https://opsveyor.streamlit.app`.
7. Open the app, switch the sidebar to **Upload my file**, and test with
   `data/Sample Data.csv` (or the template downloaded from the sidebar).

If the deploy fails, open the **Manage app → Logs** panel and paste the error;
the most common fix is confirming the main file is `streamlit_app.py` at the
repository root.

**Refresh and layout behavior.** The section pill buttons are bound to the URL
(`?page=03+Workforce`), so refreshing or reopening a link restores the same
section. KPI/observation cards use inline styles and every table/chart uses a
native bordered container, so the card layout survives redeploys and phones
(two KPI cards per row) instead of collapsing to plain stacked lines.

**If the site still shows the old layout:** redeploys take 2–4 minutes after a
push. Hard-refresh the browser (`Ctrl + Shift + R`) and wait for the warm ledger
theme (cream sidebar). If it persists, open **Manage app → ⋮ → Reboot app**.

### Updating the live site

Every `git push` to `main` automatically redeploys the app. No manual action.

### Custom domain (optional)

Streamlit Community Cloud supports a custom subdomain in **Settings → General**.
A full custom domain (e.g. `opsveyor.yourcompany.com`) is easier with the app
containerized on Cloud Run / Render — see the architecture notes in
[`docs/Deployment.md`](Deployment.md).

## 3. Using it in a real office (weekly workflow)

1. Export tasks from Sheets / Asana / Jira / Trello to CSV or Excel.
2. Open the OpsVeyor website → **Upload my file** on the start screen → drop the export.
3. Check the auto column mapping (only needed if a column is not recognized).
4. Optionally upload the employee roster; otherwise OpsVeyor builds one from the
   assignee column with 40 h/week capacity and inferred skills.
5. Press **Full screen** in the top toolbar for a distraction-free workspace, then review the Dashboard, SLA queue, Workforce, Bottlenecks, Approvals and Calendar sections using the pill buttons.
6. In **02 Tasks & Workflows**, edit the spreadsheet grid directly and **Save edits** / **Download edited CSV** so you carry a clean copy forward. No file yet? Use **Start from blank template** on the start screen, add rows in the grid, save, and every section updates. Tune targets in sidebar **Settings**.
7. In **06 Reports**, download Markdown, Excel, PDF and CSV outputs directly in the browser (the CLI also writes the full bundle).
8. Use **07 Simulation** before proposing staffing or deadline changes.

Data is processed in the app session and is not stored on the server in the
upload version. For a shared database, login and scheduled email reports, use
the Stage 3 architecture in [`docs/Deployment.md`](Deployment.md).

## 4. Google Sheets live connection (optional, advanced)

1. Create a Google Cloud project and enable the **Google Sheets API**.
2. Create a service account and download its JSON key.
3. Share the target Sheet with the service-account email as **Editor**.
4. In Streamlit Cloud → **Manage app → Settings → Secrets**, add:

```toml
OPSVEYOR_SPREADSHEET_ID = "your-sheet-id"
OPSVEYOR_SERVICE_ACCOUNT_JSON = '''{ ...full service account json... }'''
```

Never commit the key. Locally use environment variables as described in the
[`docs/User Guide.md`](User%20Guide.md).

## 5. What only you can do manually

| Step | Why it needs you |
| --- | --- |
| Sign in to streamlit.io with your GitHub | OAuth authorization on your account |
| Click **Deploy** and choose the URL | Creates the hosted app under your account |
| Add Streamlit secrets (if using Sheets) | Keys must stay in your account |
| Record the demo video with your voice | Your portfolio/personal brand |
| Post the live link on LinkedIn | Your profile |

---

## 6. 90-second demo video script (record with Loom or Windows `Win + G`)

**0:00–0:10 — Hook.** *"Most operations managers still find overdue tasks by
scrolling spreadsheets. OpsVeyor does it automatically — and tells you what to do."*

**0:10–0:25 — Dashboard.** Show the 8 KPI cards, then the observation cards.
Read one example: *"14 tasks overdue; Support is the bottleneck; one lead is at
126% utilization."*

**0:25–0:45 — Workforce.** Open Workforce: utilization chart, then the
redistribution table. *"It proposes exact skill-matched moves with before/after
utilization."*

**0:45–1:00 — SLA + Bottlenecks.** Show the escalation queue and department
chart.

**1:00–1:18 — Simulation.** Run **Volume change +30%**. *"Before hiring or
reassigning, I can see overload jump from 1 to 9 people."*

**1:18–1:30 — Your own data + reports.** Switch to **Upload my file**, upload
the sample CSV, then show Reports and the Excel/PDF outputs. End on the GitHub
repo and live URL.

**Recording tips:** close unrelated tabs, use 1080p, move the mouse slowly,
pause 1 second on each result, and keep the terminal out of frame unless showing
one command.
