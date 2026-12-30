# OpsPilot — What-If Simulation

**Scenario:** Employee absence: Ayesha Khan (reassign=True)

**Verdict:** overdue_tasks: 14 -> 14; sla_compliance_rate_pct: 63.0 -> 63.0; operational_efficiency_index: 67.5 -> 67.3; overloaded_count: 1 -> 0; unassigned_tasks: 3

## Notes
- Ayesha Khan has 15 active task(s) worth 50.4h.
- Reassigned 12 task(s) by skill and headroom; 3 could not be absorbed without overloading peers.
- 3 task(s) worth 10.7h have no qualified owner with headroom; this is the uncovered capacity risk requiring manager intervention.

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
| overloaded_count             |        1   |         0   |    -1   |
| underutilized_count          |        1   |         2   |     1   |
| average_utilization_pct      |       76.9 |        75.8 |    -1.1 |
| unassigned_tasks             |        3   |         3   |     0   |
| capacity_deficit_hours       |        0   |       nan   |   nan   |
