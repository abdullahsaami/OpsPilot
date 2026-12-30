# Stage 3 — Production Deployment Notes

Stage 1 (Colab + Google Sheets) and Stage 2 (Streamlit) are implemented in this
repository. Stage 3 is a documented architecture for deploying OpsPilot inside a
real company. It is intentionally *not* faked in the portfolio code.

## Why Colab is not a backend

Google Colab is an interactive notebook runtime with ephemeral VMs, no
guaranteed uptime, no request authentication, and no scheduling SLA. It is the
right tool for analysis, demonstration and prototyping — not for a system that
a 20-person company depends on every morning.

## Recommended Stage 3 architecture

```
Users (browser)
   |  HTTPS + SSO (Google Workspace / Microsoft Entra ID)
   v
Streamlit / FastAPI app on Cloud Run  (stateless, autoscaled)
   |  role-based access control: employee / manager / executive
   v
Cloud SQL (PostgreSQL)  <-->  Cloud Scheduler (daily 07:00 report job)
   |                              |
   v                              v
Cloud Storage (PDF/Excel reports)  Pub/Sub (escalation notifications)
```

## Required production controls

| Concern | Implementation |
| --- | --- |
| Authentication | Google SSO / OIDC; never a shared password |
| Authorization (RBAC) | Employee sees own tasks; manager sees department; executive sees all + simulations |
| Data persistence | PostgreSQL with task, employee, event-log and report-run tables |
| Secrets | Secret Manager; workload identity, no JSON keys on disk |
| Scheduling | Cloud Scheduler -> Cloud Run job running `python -m src.cli run` |
| Auditability | Append-only event log for status changes and reassignment decisions |
| Logging & monitoring | Structured logs, job failure alerts, data-validation failure metrics |
| Backups | Automated Cloud SQL backups + point-in-time recovery |
| Testing | CI running `pytest` and schema validation on every PR |

## Migration path from the current codebase

The calculation layer (`src/kpis.py`, `src/workforce.py`, `src/sla_monitoring.py`,
`src/bottleneck_detection.py`, `src/intelligence.py`, `src/simulation.py`) is
pure pandas-in / dict-or-DataFrame-out and needs no rewrite. Replace
`src/sheets.py` with a SQL repository implementing the same `load_tasks()` /
`load_employees()` interface, add an auth middleware around `src/dashboard.py`,
and schedule the existing `src.cli run` entry point.

## Security hygiene checklist

- [ ] No credentials in notebooks, `.env` examples with real values, or GitHub
- [ ] `.gitignore` excludes `*.json` service accounts, `.env`, local reports
- [ ] Least-privilege service accounts (only the specific sheet or dataset)
- [ ] Input validation on every write (`src/data_processing.py:validate_tasks`)
- [ ] Human approval before automated task reassignment or deadline changes
