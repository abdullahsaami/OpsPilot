# OpsPilot — Daily Operational Report

**Operations reference date:** 2026-12-30  
*Illustrative demo data (Northstar Services) — not actual company performance.*

## Operations Overview

| Metric | Value |
| --- | ---: |
| Total tasks | 189 |
| Completed | 110 |
| Active | 79 |
| Overdue | 14 |
| Due within 2 days | 9 |
| Completion rate (%) | 58.2 |
| SLA compliance (%) | 63.0 |
| On-time delivery (%) | 76.4 |
| Avg cycle time (days) | 5.1 |
| Operational Efficiency Index (/100) | 67.5 |

## Automated Management Observations

### [Critical] Deadline intervention  (`OBS-03`)
- **Evidence:** 14 overdue tasks (17.7% of active), 9 due within 2 day(s), 7 executive-level escalation(s). Highest priority IDs: T-1116, T-1133, T-1165.
- **Recommended action:** Notify the listed owners and their department managers today; re-baseline deadlines only after confirming capacity. Run the SLA monitoring tab for the full 27-item alert queue.
- **Impacted:** Operations, Support, Sales, Finance, Engineering · **Source:** `sla_monitoring`

### [High] Support department bottleneck  (`OBS-01`)
- **Evidence:** Bottleneck score 59.1/100 (threshold 35); avg cycle 9.3d vs 5d target, 20.7% of active tasks overdue, 56.1% SLA breach rate.
- **Recommended action:** Review handoffs: cycle time 9.3d vs 5d target; Apply a WIP limit and expedite the oldest overdue items; Re-check SLA targets against actual capacity and priority mix. Prioritize Escalation Handling work and cap new intake until the 6 overdue items are cleared.
- **Impacted:** Support · **Source:** `bottleneck_detection`

### [High] Workload imbalance  (`OBS-02`)
- **Evidence:** Utilization spread 95.8 pp; 1 overloaded, 1 underutilized of 20 employees.
- **Recommended action:** Ayesha Khan carries 15 active tasks (126% utilized) while Liam Carter has 4 (30.2%). Start with T-1146: Ayesha Khan -> Sana Malik (3.6h, skill match). 4 safe reassignment(s) identified in total.
- **Impacted:** Ayesha Khan, Liam Carter · **Source:** `workforce`

### [High] SLA compliance below target  (`OBS-04`)
- **Evidence:** 63% compliant vs 90% target (70 of 189 breached; average delay on breached tasks 94.7%).
- **Recommended action:** Audit SLA targets by priority and department; tighten intake for repeat breach categories.
- **Impacted:** All departments · **Source:** `sla_monitoring`

### [Medium] Blocked work requires dependency removal  (`OBS-05`)
- **Evidence:** 4 blocked active tasks (5.1% of active); most common blocker: 'Dependent on engineering hotfix' (2 tasks).
- **Recommended action:** Assign an owner to each external dependency and review blockers in the daily stand-up; blocked time should not count against employee throughput.
- **Impacted:** Operations, Finance, Engineering · **Source:** `task_management`

### [Medium] Recurring delays in Escalation Handling  (`OBS-06`)
- **Evidence:** 3 of 6 active Escalation Handling tasks overdue (33.3%), concentrated in Support; avg cycle 11d.
- **Recommended action:** Standardize the intake checklist and define a clear definition-of-done for this task type.
- **Impacted:** Support / Escalation Handling · **Source:** `bottleneck_detection`

### [Low] Waiting dominates the process cycle  (`OBS-07`)
- **Evidence:** Average completed task takes 5.1d, of which 0.9d is active work and 4.2d is queue/handoff wait (17% process cycle efficiency).
- **Recommended action:** Remove approval layers and set a same-day start target for new work; measure queue days weekly.
- **Impacted:** All departments · **Source:** `bottleneck_detection`

### [Info] Reusable capacity available  (`OBS-08`)
- **Evidence:** 18 employees have >= 4h headroom (182.5h total); largest reserves: Liam Carter, Imran Sheikh, Fatima Noor.
- **Recommended action:** Use the workforce tab's skill-aware redistribution list before authorizing overtime or new hires.
- **Impacted:** Liam Carter, Imran Sheikh, Fatima Noor · **Source:** `workforce`

## Priority Alert Queue (27 items)

| Level | Task | Owner | Dept | Type | Message |
| ---: | --- | --- | --- | --- | --- |
| L3 | T-1116 | Hamza Tariq | Operations | Deadline Breach | T-1116 is 6 day(s) overdue and 150% beyond its 96h SLA. |
| L3 | T-1133 | Ayesha Khan | Support | Deadline Breach | T-1133 is 5 day(s) overdue and 125% beyond its 96h SLA. |
| L3 | T-1165 | Alex Morgan | Sales | Deadline Breach | T-1165 is 4 day(s) overdue and 75% beyond its 96h SLA. |
| L3 | T-1119 | Ayesha Khan | Support | Deadline Breach | T-1119 is 6 day(s) overdue and 60% beyond its 120h SLA. |
| L3 | T-1139 | Aisha Rahman | Finance | Deadline Breach | T-1139 is 5 day(s) overdue and 80% beyond its 120h SLA. |
| L3 | T-1137 | Zainab Ali | Operations | Deadline Breach | T-1137 is 3 day(s) overdue and 133.3% beyond its 72h SLA. |
| L3 | T-1154 | Ayesha Khan | Support | Deadline Breach | T-1154 is 6 day(s) overdue and 250% beyond its 48h SLA. |
| L2 | T-1162 | Ayesha Khan | Support | Deadline Breach | T-1162 is 3 day(s) overdue and 25% beyond its 96h SLA. |
| L2 | T-1175 | Daniel Chen | Engineering | Deadline Breach | T-1175 is 2 day(s) overdue and 0% beyond its 96h SLA. |
| L2 | T-1131 | Ayesha Khan | Support | Deadline Breach | T-1131 is 3 day(s) overdue and 0% beyond its 120h SLA. |
| L2 | T-1160 | Alex Morgan | Sales | Deadline Breach | T-1160 is 3 day(s) overdue and 20% beyond its 120h SLA. |
| L1 | T-1176 | Hamza Tariq | Operations | Deadline Breach | T-1176 is 1 day(s) overdue and 0% beyond its 96h SLA. |
