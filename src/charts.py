"""Compact, on-brand matplotlib figures used inside the Streamlit dashboard.

The exported report charts live in src/reporting.py; these figures are sized for
the web UI and share the same restrained enterprise palette.
"""

from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ACCENT = "#8A8172"   # warm stone for ordinary series
DANGER = "#B23A24"   # signal vermilion for what needs action
WARN = "#A9822F"
GRID = "#ECE6D8"
INK = "#2A251D"
MUTED = "#756C5D"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9,
    "text.color": INK,
    "axes.edgecolor": "#d0d7de",
    "axes.labelcolor": INK,
    "xtick.color": MUTED,
    "ytick.color": INK,
    "axes.titlecolor": INK,
})


def _finish(fig, ax, horizontal: bool = True):
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color("#d0d7de")
    ax.grid(axis="x" if horizontal else "y", color=GRID, linewidth=0.9)
    ax.set_axisbelow(True)
    fig.tight_layout()
    return fig


def bottleneck_figure(dept_df, threshold: float = 35.0):
    df = dept_df.sort_values("bottleneck_score")
    colors = [DANGER if flag else ACCENT for flag in df["is_bottleneck"]]
    fig, ax = plt.subplots(figsize=(7.4, 3.1))
    ax.barh(df["department"], df["bottleneck_score"], color=colors, height=0.62, zorder=3)
    ax.axvline(threshold, color=MUTED, linestyle="--", linewidth=1.1, zorder=2)
    ax.set_xlabel("Bottleneck score (0-100)")
    ax.set_xlim(0, max(100, float(df["bottleneck_score"].max()) + 6))
    return _finish(fig, ax)


def workload_figure(workload_df):
    df = workload_df.sort_values("utilization_pct")
    palette = {"Overloaded": DANGER, "Underutilized": "#C9BFA9", "Balanced": ACCENT}
    colors = [palette.get(s, ACCENT) for s in df["load_status"]]
    fig, ax = plt.subplots(figsize=(7.4, 4.6))
    ax.barh(df["name"], df["utilization_pct"], color=colors, height=0.62, zorder=3)
    ax.axvline(100, color=DANGER, linestyle="--", linewidth=1.1, zorder=2)
    ax.axvline(85, color="#B7AE9E", linestyle=":", linewidth=1.2, zorder=2)
    ax.set_xlabel("Planned utilization (%)")
    return _finish(fig, ax)


def escalation_figure(alerts_df):
    if alerts_df is None or len(alerts_df) == 0:
        fig, ax = plt.subplots(figsize=(7.4, 2.2))
        ax.text(0.5, 0.5, "No active alerts", ha="center", va="center", color=MUTED)
        ax.axis("off")
        return fig
    order = ["Watch", "Owner Reminder", "Manager Escalation", "Executive Escalation"]
    counts = alerts_df["escalation_label"].value_counts().reindex(order).fillna(0)
    colors = ["#E7E0CF", "#C9BFA9", "#8F846C", DANGER]
    fig, ax = plt.subplots(figsize=(7.4, 2.7))
    ax.bar(counts.index, counts.values, color=colors, width=0.6, zorder=3)
    ax.set_ylabel("Tasks")
    ax.tick_params(axis="x", labelsize=8.5)
    return _finish(fig, ax, horizontal=False)
