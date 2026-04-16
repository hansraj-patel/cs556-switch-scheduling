"""Part 4 — visualise service time and backlog comparisons.

Reads outputs/summary.json and writes:
  report/graph1_service_time.pdf   — bar chart
  report/graph2_backlog.pdf        — line chart
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt


ROOT = Path(__file__).parent
REPORT = ROOT / "report"
SUMMARY = ROOT / "outputs" / "summary.json"


def main() -> None:
    REPORT.mkdir(exist_ok=True)
    data = json.loads(SUMMARY.read_text())

    algos = ["FIFO", "VOQ-Optimal", "iSLIP"]
    keys = ["fifo", "voq_optimal", "islip"]
    service_times = [data[k]["service_time"] for k in keys]
    backlogs = [data[k]["backlog"] for k in keys]

    # ---------- Graph 1: service time bar chart ----------
    fig, ax = plt.subplots(figsize=(5.5, 3.8))
    colors = ["#d9534f", "#5cb85c", "#428bca"]
    bars = ax.bar(algos, service_times, color=colors, edgecolor="black", linewidth=0.6)
    ax.set_ylabel("Total Service Time (slots)")
    ax.set_title("Total Service Time by Scheduling Discipline")
    ax.set_ylim(0, max(service_times) + 2)
    ax.grid(axis="y", linestyle=":", alpha=0.5)
    for bar, val in zip(bars, service_times):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.15,
            str(val),
            ha="center",
            va="bottom",
            fontweight="bold",
        )
    fig.tight_layout()
    fig.savefig(REPORT / "graph1_service_time.pdf", bbox_inches="tight")
    plt.close(fig)

    # ---------- Graph 2: backlog over time line chart ----------
    fig, ax = plt.subplots(figsize=(6.2, 4.0))
    horizon = max(len(b) for b in backlogs)
    x = list(range(horizon))
    styles = [
        ("FIFO",        "-",  "o", "#d9534f"),
        ("VOQ-Optimal", "--", "s", "#5cb85c"),
        ("iSLIP",       ":",  "^", "#428bca"),
    ]
    for (label, ls, marker, color), b in zip(styles, backlogs):
        padded = b + [0] * (horizon - len(b))
        ax.plot(x, padded, ls, marker=marker, color=color, label=label,
                linewidth=1.6, markersize=5)
    ax.set_xlabel("Time Slot t")
    ax.set_ylabel("Packets Remaining in Switch")
    ax.set_title("Backlog Over Time")
    ax.set_xticks(x)
    ax.set_yticks(range(0, max(max(b) for b in backlogs) + 2))
    ax.grid(linestyle=":", alpha=0.5)
    ax.legend()
    fig.tight_layout()
    fig.savefig(REPORT / "graph2_backlog.pdf", bbox_inches="tight")
    plt.close(fig)

    print(f"Wrote {REPORT / 'graph1_service_time.pdf'}")
    print(f"Wrote {REPORT / 'graph2_backlog.pdf'}")


if __name__ == "__main__":
    main()
