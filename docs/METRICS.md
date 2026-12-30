# Metrics & Calculation Dictionary

Every number OpsPilot reports is derived from the raw task register and employee
roster using the formulas below. There are no hidden weights, no black-box
models and no estimated magic constants. All thresholds are centralized in
`src/config.py`.

## 1. Timing conventions

| Symbol | Definition |
| --- | --- |
| `as_of` | Reference date for evaluation (`Config.as_of`). Fixed to `2026-12-30` in the demo so every figure is reproducible. |
| `age_days` | `(as_of - created_date).days` for any task. |
| `days_to_due` | `(due_date - as_of).days`. Negative means past the customer deadline. |
| `cycle_time_days` | `(completed_date - created_date).days`, valid for `Done` tasks. |
| `queue_days` | `(started_date - created_date).days`, valid when `started_date` exists. |
| `elapsed_hours` | `age_days * 24` (open tasks). |
| `resolution_hours` | `cycle_time_days * 24` (completed tasks). |
| `sla_hours_clock` | `resolution_hours` if `Done`, otherwise `elapsed_hours`. |

**Deliberate simplification:** SLA and cycle times use calendar hours/days, not
business hours or holiday calendars. This keeps the model auditable from raw
CSV data. To adapt for a real company with business-hours SLAs, replace the
`(date2 - date1)` subtractions in `src/data_processing.py:enrich_tasks` with a
business-day calendar function; no downstream module needs to change.

## 2. Status & compliance flags

| Field | Formula |
| --- | --- |
| `is_done` | `status == "Done"` |
| `is_active` | `status in {"Backlog", "In Progress", "In Review", "Blocked"}` |
| `is_overdue` | `is_active AND days_to_due < 0` |
| `overdue_days` | `max(0, -days_to_due)` when `is_overdue`, else `0` |
| `is_due_soon` | `is_active AND 0 <= days_to_due <= due_soon_days` (default `2`) |
| `is_blocked` | `status == "Blocked"` |
| `sla_breached` | `sla_hours_clock > sla_hours` |
| `sla_compliant` | `NOT sla_breached` |
| `sla_delay_pct` | `max(0, sla_hours_clock - sla_hours) / sla_hours * 100` |
| `on_time_delivery` | `is_done AND completed_date <= due_date` |
| `completed_in_window` | `is_done AND as_of - 7d < completed_date <= as_of` |

Two distinct commitments are monitored: **SLA target** (hours from creation)
and **customer deadline** (calendar date). A task can meet its SLA but miss its
deadline, or vice versa; both are reported separately.

## 3. Headline KPIs (`src/kpis.py`)

| KPI | Formula |
| --- | --- |
| Total tasks | `count(rows)` |
| Completed tasks | `count(is_done)` |
| Active tasks | `count(is_active)` |
| Overdue tasks | `count(is_overdue)` |
| Completion rate | `completed / total * 100` |
| SLA compliance rate | `count(sla_compliant) / total * 100` |
| On-time delivery rate | `count(on_time_delivery) / completed * 100` |
| Average cycle time | `mean(cycle_time_days for done tasks)` |
| Throughput (7 days) | `count(completed_in_window)` |
| Overdue rate of active | `overdue / active * 100` |
| Average WIP age | `mean(age_days for active tasks)` |

### Operational Efficiency Index (OEI)

A single 0–100 composite for management, with explicit weights from `Config`:

```
capacity_health = mean( clip(100 - |utilization_i - 85|, 0, 100) )

OEI = 0.35 * completion_rate
    + 0.30 * sla_compliance_rate
    + 0.20 * on_time_delivery_rate
    + 0.15 * capacity_health
```

`capacity_health` rewards utilization near the 85% target and penalizes both
overload and idle capacity. The weights express a management priority: finish
work (35%), honor service commitments (30%), meet deadlines (20%), and use
people well (15%). No ML is involved.

## 4. Workforce (`src/workforce.py`)

```
active_hours_i     = sum(estimated_hours for active tasks assigned to i)
utilization_pct_i  = active_hours_i / capacity_hours_per_week_i * 100
headroom_hours_i   = capacity_hours_per_week_i - active_hours_i
```

| Status | Condition (defaults) |
| --- | --- |
| Overloaded | `utilization_pct > 100%` |
| Underutilized | `utilization_pct < 60%` |
| Balanced | `60% <= utilization_pct <= 100%` |

**Why `estimated_hours` of active tasks?** Utilization measures *forward-looking
planned demand* against one week of capacity, not historical logged time. Done
tasks are excluded so completing work does not artificially inflate current load.

**Redistribution rule (greedy, deterministic):**
1. Process overloaded employees in descending utilization order.
2. Only move low-risk tasks: active, not blocked, not `In Review`, not overdue,
   `days_to_due > due_soon_days`, priority `Medium`/`Low`. Sort by priority rank
   ascending, then days-to-due descending, then hours descending, then ID.
3. A receiver must have the exact `task_type` in their `skills`, enough
   `headroom_hours` for the full task, and must not become overloaded.
4. Choose the receiver minimizing `|projected_utilization - 85%|`.

## 5. SLA escalation (`src/sla_monitoring.py`)

Escalation level is the maximum of deadline lateness and SLA breach severity:

| Level | Label | Trigger (any) |
| ---: | --- | --- |
| 0 | Watch / On Track | `is_due_soon` or no breach |
| 1 | Owner Reminder | `overdue_days >= 1` OR `sla_delay_pct > 0` |
| 2 | Manager Escalation | `overdue_days >= 2` OR `sla_delay_pct >= 50%` OR (`priority == Critical` AND `overdue_days >= 1`) |
| 3 | Executive Escalation | `overdue_days >= 4` OR `sla_delay_pct >= 100%` |

The alert queue includes overdue, due-soon and blocked active tasks, sorted by
level descending, priority descending, then `days_to_due` ascending.

## 6. Bottleneck detection (`src/bottleneck_detection.py`)

For each department:

```
cycle_component   = min(100, avg_cycle_time_days / target_cycle_days * 100)   # target = 5d
overdue_component = min(100, overdue_rate_of_active_pct)
sla_component     = min(100, sla_breach_rate_pct)

bottleneck_score = 0.35 * cycle_component
                 + 0.35 * overdue_component
                 + 0.30 * sla_component
```

Higher score = worse bottleneck. Score `>= 35` triggers the department
bottleneck observation (`OBS-01`). `>= 60` elevates severity to Critical.

**Process cycle efficiency** for completed tasks:

```
processing_days = actual_hours / 8                    # 8h workday
wait_days       = max(0, cycle_time_days - processing_days)
PCE             = sum(processing_days) / sum(cycle_time_days) * 100
```

A low PCE means elapsed time is dominated by queueing and handoffs, not work.

## 7. Operational Intelligence rules (`src/intelligence.py`)

| Rule | Trigger | Severity |
| --- | --- | --- |
| `OBS-01` | Any department `bottleneck_score >= 35` (top ranked) | High, or Critical if `>= 60` |
| `OBS-02` | `utilization_spread_pp >= 40` or any overloaded employee | High if spread `>= 60` or `>= 2` overloaded, else Medium |
| `OBS-03` | `overdue_tasks > 0` or `due_soon_tasks >= 3` | Critical if `level3 >= 2` or `overdue >= 15`, else Action |
| `OBS-04` | `sla_compliance_rate < 90%` | High if gap `>= 15 pp`, else Medium |
| `OBS-05` | `blocked_tasks > 0` | Medium |
| `OBS-06` | Task type with `>= 2` overdue and delay rate `>= 20%` | Medium |
| `OBS-07` | `PCE < 50%` and at least one completed task | Low |
| `OBS-08` | `>= 1` overloaded employee and `>= 1` employee with `>= 4h` headroom | Info |

Every observation carries its exact `evidence` string, `metrics` dictionary,
`impacted_entities` and `source_module`.

## 8. What-if simulation (`src/simulation.py`)

Each scenario copies the task (or employee) frame, applies one structural
change, re-runs `enrich_tasks` and `compute_kpis` with the *same* formulas as the
dashboard, and reports baseline vs simulated deltas:

* `employee_unavailable`: reassign active work by skill and headroom; any work
  that cannot be absorbed is marked `UNASSIGNED` and reported as uncovered risk.
* `volume_change`: clone (or remove) active tasks, preserving due offsets and
  department/type/assignee mix; reports capacity deficit and overload count.
  *Caveat:* cloned tasks start with a zero-hour SLA clock, so interpret the
  SLA compliance delta cautiously; capacity and overdue count are primary.
* `deadline_change`: shift selected `due_date` values; overdue counts change,
  SLA clock (hours since creation) does not.
* `add_capacity`: increase weekly capacity for one employee or a department;
  recomputes utilization, capacity health and OEI.
