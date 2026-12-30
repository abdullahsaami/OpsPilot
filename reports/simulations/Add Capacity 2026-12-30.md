# OpsVeyor — What-If Simulation

**Scenario:** Add 8h/week to each active employee in Support

**Verdict:** overdue_tasks: 14 -> 14; sla_compliance_rate_pct: 63.0 -> 63.0; operational_efficiency_index: 67.5 -> 67.3; overloaded_count: 1 -> 1

## Notes
- Total weekly capacity increases by 40h.

## KPI Comparison
| metric                       |   baseline |   simulated |   delta |
|:-----------------------------|-----------:|------------:|--------:|
| total_tasks                  |      189   |       189   |     0   |
| active_tasks                 |       79   |        79   |     0   |
| overdue_tasks                |       14   |        14   |     0   |
| due_soon_tasks               |        9   |         9   |     0   |
| completion_rate_pct          |       58.2 |        58.2 |     0   |
| sla_compliance_rate_pct      |       63   |        63   |     0   |
| on_time_delivery_rate_pct    |       76.4 |        76.4 |     0   |
| operational_efficiency_index |       67.5 |        67.3 |    -0.2 |
| capacity_health_score        |       86.7 |        85   |    -1.7 |
| overloaded_count             |        1   |         1   |     0   |
| underutilized_count          |        1   |         2   |     1   |
| average_utilization_pct      |       76.9 |        73   |    -3.9 |
| unassigned_tasks             |        0   |       nan   |   nan   |
| capacity_deficit_hours       |        0   |       nan   |   nan   |
