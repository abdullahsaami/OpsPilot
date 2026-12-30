# OpsVeyor — What-If Simulation

**Scenario:** Changed due date for 2 task(s) by +7 day(s).

**Verdict:** overdue_tasks: 14 -> 12; sla_compliance_rate_pct: 63.0 -> 63.0; operational_efficiency_index: 67.5 -> 67.5; overloaded_count: 1 -> 1

## Notes
- Changed due date for 2 task(s) by +7 day(s).
- Overdue counts change immediately; SLA clock (hours since creation) is unaffected by deadline edits.

## KPI Comparison
| metric                       |   baseline |   simulated |   delta |
|:-----------------------------|-----------:|------------:|--------:|
| total_tasks                  |      189   |       189   |       0 |
| active_tasks                 |       79   |        79   |       0 |
| overdue_tasks                |       14   |        12   |      -2 |
| due_soon_tasks               |        9   |        11   |       2 |
| completion_rate_pct          |       58.2 |        58.2 |       0 |
| sla_compliance_rate_pct      |       63   |        63   |       0 |
| on_time_delivery_rate_pct    |       76.4 |        76.4 |       0 |
| operational_efficiency_index |       67.5 |        67.5 |       0 |
| capacity_health_score        |       86.7 |        86.7 |       0 |
| overloaded_count             |        1   |         1   |       0 |
| underutilized_count          |        1   |         1   |       0 |
| average_utilization_pct      |       76.9 |        76.9 |       0 |
| unassigned_tasks             |        0   |       nan   |     nan |
| capacity_deficit_hours       |        0   |       nan   |     nan |
