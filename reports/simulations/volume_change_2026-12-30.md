# OpsPilot — What-If Simulation

**Scenario:** Task volume change: +30%

**Verdict:** overdue_tasks: 14 -> 18; sla_compliance_rate_pct: 63.0 -> 67.1; operational_efficiency_index: 67.5 -> 65.0; overloaded_count: 1 -> 9; capacity_deficit_hours: 0.0

## Notes
- Added 24 active task(s) (+30% volume), cloned from the existing active mix with unchanged due offsets.
- Cloned tasks start with a zero-hour SLA clock on the reference date; treat capacity shortfalls and overdue counts as the primary signals, not the SLA compliance delta.
- Planned load moves from 577.8h to 727h against 752h weekly capacity (deficit 0h); overloaded employees: 1 -> 9.

## KPI Comparison
| metric                       |   baseline |   simulated |   delta |
|:-----------------------------|-----------:|------------:|--------:|
| total_tasks                  |      189   |       213   |    24   |
| active_tasks                 |       79   |       103   |    24   |
| overdue_tasks                |       14   |        18   |     4   |
| due_soon_tasks               |        9   |        11   |     2   |
| completion_rate_pct          |       58.2 |        51.6 |    -6.6 |
| sla_compliance_rate_pct      |       63   |        67.1 |     4.1 |
| on_time_delivery_rate_pct    |       76.4 |        76.4 |     0   |
| operational_efficiency_index |       67.5 |        65   |    -2.5 |
| capacity_health_score        |       86.7 |        76.8 |    -9.9 |
| overloaded_count             |        1   |         9   |     8   |
| underutilized_count          |        1   |         1   |     0   |
| average_utilization_pct      |       76.9 |        96.2 |    19.3 |
| unassigned_tasks             |        0   |       nan   |   nan   |
| capacity_deficit_hours       |        0   |         0   |     0   |
