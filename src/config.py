"""Central configuration for OpsPilot.

Every threshold used by a detection or recommendation rule lives here so that
the system is transparent and easy to tune for a real company.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date


VALID_STATUSES = ("Backlog", "In Progress", "In Review", "Blocked", "Done")
ACTIVE_STATUSES = ("Backlog", "In Progress", "In Review", "Blocked")
VALID_PRIORITIES = ("Critical", "High", "Medium", "Low")

PRIORITY_WEIGHT = {"Critical": 4, "High": 3, "Medium": 2, "Low": 1}
PRIORITY_SLA_HOURS = {"Critical": 48, "High": 72, "Medium": 96, "Low": 120}


@dataclass(frozen=True)
class Config:
    """Tunable operating parameters with explicit business meanings."""

    as_of: date = field(default_factory=date.today)
    due_soon_days: int = 2                 # window for "approaching deadline" alerts
    overloaded_utilization_pct: float = 100.0
    underutilized_utilization_pct: float = 60.0
    target_utilization_pct: float = 85.0    # healthy utilization target
    target_cycle_days: float = 5.0          # department benchmark cycle time
    bottleneck_alert_score: float = 35.0    # min bottleneck score to raise observation
    imbalance_gap_pp: float = 40.0          # percentage-point gap for workload observation
    sla_compliance_target_pct: float = 90.0
    throughput_window_days: int = 7

    # Operational Efficiency Index weights (must sum to 1.0)
    w_completion: float = 0.35
    w_sla: float = 0.30
    w_on_time: float = 0.20
    w_capacity: float = 0.15

    def __post_init__(self) -> None:
        total = self.w_completion + self.w_sla + self.w_on_time + self.w_capacity
        if abs(total - 1.0) > 1e-9:
            raise ValueError(f"Efficiency index weights must sum to 1.0, got {total}")


DEFAULT_CONFIG = Config()
