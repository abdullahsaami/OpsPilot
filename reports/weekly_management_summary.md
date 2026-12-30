# OpsPilot — Weekly Management Summary

**Operations reference date:** 2026-12-30  
*Illustrative demo data (Northstar Services) — not actual company performance.*

**Reporting window:** 2026-12-24 to 2026-12-30

## Throughput & Execution

- Tasks completed in window: **12**
- Overall completion rate: **58.2%** (110/189)
- SLA compliance: **63.0%** · On-time delivery: **76.4%**
- Average cycle time: **5.1d** (0.9d work + 4.2d wait; 17.0% process cycle efficiency)
- Operational Efficiency Index: **67.5/100**

## Department Bottleneck Ranking

| Department | Score | Avg cycle (d) | Overdue rate (%) | SLA breach (%) | Suggested action |
| --- | ---: | ---: | ---: | ---: | --- |
| Support | 59.1 | 9.3 | 20.7 | 56.1 | Review handoffs: cycle time 9.3d vs 5d target; Apply a WIP limit and expedite the oldest overdue items; Re-check SLA targets against actual capacity and priority mix |
| Operations | 44.5 | 3.9 | 21.4 | 32.4 | Apply a WIP limit and expedite the oldest overdue items; Re-check SLA targets against actual capacity and priority mix |
| Sales | 43.5 | 3.9 | 16.7 | 34.4 | Re-check SLA targets against actual capacity and priority mix |
| Engineering | 37.0 | 3.5 | 14.3 | 25.0 | Re-check SLA targets against actual capacity and priority mix |
| Finance | 32.6 | 3.2 | 10.0 | 22.2 | Re-check SLA targets against actual capacity and priority mix |

## Workforce Capacity

- Average utilization: **76.9%** · Capacity health: **86.7/100**
- Overloaded: **1** · Underutilized: **1** · Utilization spread: **95.8 pp**

## Recommended Reassignments

| Task | From | To | Hours | Reason |
| --- | --- | --- | ---: | --- |
| T-1146 | Ayesha Khan | Sana Malik | 3.6 | Move 3.6h of Customer Onboarding work from Ayesha Khan (126.0% utilized) to Sana Malik (73.3% utilized, 6h remaining headroom) |
| T-1185 | Ayesha Khan | Omar Farooq | 3.1 | Move 3.1h of Escalation Handling work from Ayesha Khan (117.0% utilized) to Omar Farooq (70.2% utilized, 8.8h remaining headroom) |
| T-1122 | Ayesha Khan | Omar Farooq | 2.9 | Move 2.9h of Ticket Resolution work from Ayesha Khan (109.2% utilized) to Omar Farooq (78.0% utilized, 5.9h remaining headroom) |
| T-1129 | Ayesha Khan | Imran Sheikh | 4.5 | Move 4.5h of Customer Onboarding work from Ayesha Khan (102.0% utilized) to Imran Sheikh (69.8% utilized, 7.6h remaining headroom) |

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
