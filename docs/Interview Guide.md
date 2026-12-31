# Interview Defense Guide

The goal is not to prove you know Python. It is to prove you understand how a
business operates, how to measure it, how to find problems and how to support
decisions with evidence. Every answer below maps to a specific file and formula.

## 30-second project pitch

> "I independently designed and built OpsVeyor, an operations management system
> for a 20-person company. It integrates workflow tracking, SLA monitoring,
> workforce capacity analysis, bottleneck detection, rule-based management
> observations and what-if simulation. Unlike a dashboard that just reports 14
> overdue tasks, it identifies *why* — for example, that Support has a
> bottleneck and one employee is at 126% utilization — and recommends specific
> skill-matched reassignments. I built it in Python with pandas, Google Sheets
> integration, a Streamlit interface, automated PDF/Excel reports and 29 automated
> tests."

## Questions you should be able to answer

| Question | Where to point | Core answer |
| --- | --- | --- |
| Why not machine learning? | `docs/Architecture.md`, `src/intelligence.py` | The business problem is deterministic and auditable. A manager must be able to challenge a threshold; a black-box score they cannot explain will not be trusted. Rules first, predictions only after the process is understood. |
| How is "overdue" defined? | `src/data.py:enrich_tasks` | Active task with `due_date < as_of`. `days_to_due` is `(due_date - as_of).days`. |
| What is the difference between SLA breach and deadline miss? | `docs/Metrics Dictionary.md` §2–3 | SLA is hours from creation (`sla_hours`); deadline is a calendar date (`due_date`). Both are tracked independently, because a task can meet one and miss the other. |
| How do you calculate employee utilization? | `src/workforce.py:compute_workload` | Sum of `estimated_hours` for active tasks divided by weekly capacity. Planned forward-looking demand, not historical logged hours. |
| Why use estimated hours instead of actual hours? | `docs/Metrics Dictionary.md` §4 | Completed work should not inflate current load; utilization is a capacity-planning measure of committed future work. |
| How does reassignment avoid breaking work? | `docs/Metrics Dictionary.md` §4, `src/workforce.py:recommend_redistribution` | Only low-risk tasks move (Medium/Low, not blocked, not in review, not overdue, not due soon). Receiver must have the exact skill and enough headroom without becoming overloaded. |
| What is the Operational Efficiency Index? | `src/kpis.py:compute_kpis` | 0.35·completion + 0.30·SLA compliance + 0.20·on-time delivery + 0.15·capacity health, where capacity health = mean clip(100 − |util − 85|, 0, 100). Weights are explicit management priorities. |
| How is a bottleneck ranked? | `src/bottlenecks.py` | 0.35·cycle component + 0.35·overdue rate + 0.30·SLA breach rate, each normalized to 0–100. Components are shown alongside the score so the ranking is auditable. |
| What makes this decision support rather than reporting? | `src/intelligence.py`, `src/simulation.py` | Eight rule-based observations attach evidence, impacted entities and a concrete intervention; four what-if scenarios recompute the same KPIs before and after a proposed change. |
| Why calendar days instead of business hours? | `docs/Metrics Dictionary.md` §1 | Deliberate, documented simplification for a portfolio dataset. Swapping in a business-day calendar is a local change in `enrich_tasks()`; all downstream modules stay the same. |
| Why Colab + Sheets and not a production backend? | `docs/Deployment.md` | Colab is for development/demo, not a permanently running backend. Stage 3 would move scheduling to Cloud Run + PostgreSQL + SSO/RBAC while keeping the pure calculation layer. |
| How do you handle credentials? | `src/sheets.py`, `Apps Script/Code.gs` | Environment variables / Colab Secrets / Secret Manager; no keys in the repo. |
| How do you know the calculations are correct? | `tests/Core Tests.py`, `tests/Workflow Tests.py`, `tests/Ingest Tests.py`, `tests/UI Tests.py` | 29 pytest tests, including exact hand-verified formulas on tiny datasets, invariants on the demo company (189 tasks, 14 overdue, 1 overloaded, 1 underutilized), upload mapping, and regression tests proving the card layout/navigation survive deployment. |

## Whiteboard walkthrough (5 minutes)

1. **Input:** raw task register + employee roster (16 + 7 columns).
2. **Enrich:** one function derives `is_overdue`, `is_due_soon`, `sla_breached`,
   `sla_delay_pct`, `cycle_time_days`, `on_time_delivery`.
3. **Aggregate:** KPIs, department bottleneck scores, utilization, escalation queue.
4. **Interpret:** observation rules turn metrics into evidence + intervention.
5. **Decide:** what-if scenarios compare baseline vs simulated KPIs.
6. **Deliver:** Markdown daily brief, weekly summary, Excel workbook, PDF, charts.

## Honest limitations to volunteer

* Calendar-day SLA clock (no business-hours/holiday calendar yet).
* Utilization assumes one week of capacity against all active planned work; for
  multi-week backlogs a rolling horizon would be more accurate.
* Volume simulations clone existing tasks rather than forecasting arrivals.
* No authentication or database in Stages 1–2; documented in `Deployment.md`.
* Sample company data is illustrative, not actual company performance.
