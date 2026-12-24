"""Extend the EDA with phase summaries and power comparability checks.

Run after eda.py using the private merged ride table.
"""
import argparse
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
import numpy as np
import pandas as pd

from eda import (filtered, save, stats_row, GROUPS, COLORS, LABELS, SOURCES,
                 HR, POWER, CAL, CAD, DURATION, LOAD)

PHASES = ["menstruation", "follicular_after_menses", "ovulation_window",
          "luteal_before_pms", "pms"]
PHASE_NAMES = ["Menstruation", "Follicular*", "Ovulation*", "Luteal*", "PMS"]
PHASE_COLORS = ["#C84D63", "#70A5A2", "#578DB4", "#9789B5", "#D49A5B"]


def phase_panel(ax, data, value, title, units):
    labels = []
    for i, (phase, name, color) in enumerate(zip(PHASES, PHASE_NAMES, PHASE_COLORS)):
        vals = data.loc[data.calendar_phase_estimate == phase, value].dropna().to_numpy()
        labels.append(f"{name} (n={len(vals)})")
        if len(vals):
            offsets = np.random.default_rng(i + 71).uniform(-.13, .13, len(vals))
            ax.scatter(vals, i + offsets, c=color, s=37, alpha=.76,
                       edgecolor="white", linewidth=.4, zorder=3)
            ax.scatter(np.median(vals), i, c="#243943", marker="D", s=45,
                       edgecolor="white", linewidth=.65, zorder=4)
    ax.set_yticks(range(len(PHASES)), labels)
    ax.set_ylim(-.5, len(PHASES)-.5)
    ax.invert_yaxis()
    ax.set_title(title, loc="left", pad=11)
    ax.set_xlabel(units)
    ax.grid(axis="x")
    ax.set_axisbelow(True)


def phase_plot(data, out):
    fig, axes = plt.subplots(2, 2, figsize=(13.5, 9.1))
    fig.subplots_adjust(top=.79, bottom=.12, left=.19, right=.96, wspace=.55, hspace=.50)
    phase_panel(axes[0, 0], data, HR, "Average heart rate (unadjusted)", "bpm")
    phase_panel(axes[0, 1], data.loc[data.power_source == SOURCES[0]], POWER,
                "Average power · CYCPLUS", "W")
    phase_panel(axes[1, 0], data, CAL, "Estimated active calories per minute", "kcal/min")
    phase_panel(axes[1, 1], data.loc[data.power_source == SOURCES[1]], POWER,
                "Average power · Zwift", "W")
    lo, hi = data[POWER].min(), data[POWER].max()
    margin = max((hi - lo) * .08, 1)
    for ax in [axes[0, 1], axes[1, 1]]:
        ax.set_xlim(lo - margin, hi + margin)
    save(fig, out / "eda_05_phase_comparisons.png", "Performance across estimated calendar periods",
         "Colored dots are individual eligible rides; dark diamonds show group medians. Sample sizes are shown for every outcome.",
         "* Calendar-based period estimates, not confirmed hormonal phases. Unclassified rides are excluded; small groups are descriptive only.")


def common_power(paired, out):
    rows = []
    for source in SOURCES:
        data = paired.loc[paired.power_source == source]
        groups = [data.loc[data.calendar_group == g, POWER].dropna() for g in GROUPS]
        low = max(v.min() for v in groups)
        high = min(v.max() for v in groups)
        for group, vals in zip(GROUPS, groups):
            rows.append({"source": source, "calendar_group": group, "n": len(vals),
                         "minimum_w": vals.min(), "maximum_w": vals.max(),
                         "common_min_w": low, "common_max_w": high,
                         "n_in_common_range": int(vals.between(low, high).sum()) if low <= high else 0})
    frame = pd.DataFrame(rows)
    frame.to_csv(out / "eda_power_overlap.csv", index=False)
    return frame


def comparability_plot(paired, overlap, out):
    fig, axes = plt.subplots(1, 2, figsize=(13, 6.6),
                             gridspec_kw={"width_ratios": [1.13, 1]})
    fig.subplots_adjust(top=.76, bottom=.21, left=.17, right=.95, wspace=.35)
    ax = axes[0]
    for i, source in enumerate(SOURCES):
        sub = overlap.loc[overlap.source == source]
        low, high = sub.iloc[0][["common_min_w", "common_max_w"]]
        if low <= high:
            ax.fill_betweenx([i*3-.45, i*3+1.45], low, high, color="#B8CDD2", alpha=.35)
        for j, row in enumerate(sub.itertuples()):
            y = i*3+j
            ax.plot([row.minimum_w, row.maximum_w], [y, y], lw=5,
                    color=COLORS[row.calendar_group], solid_capstyle="round")
            ax.scatter([row.minimum_w, row.maximum_w], [y,y], c=COLORS[row.calendar_group], s=30)
    ax.set_yticks([0,1,3,4], ["CYCPLUS · marked", "CYCPLUS · other",
                              "Zwift · marked", "Zwift · other"])
    ax.invert_yaxis()
    ax.set_xlabel("Average power range (W)")
    ax.set_title("Observed overlap by source", loc="left", pad=16)
    ax.grid(axis="x")
    ax.set_axisbelow(True)
    ax.text(.02, -.20, "Shaded bands = shared observed power range", transform=ax.transAxes,
            fontsize=9, color="#52656D")

    ax = axes[1]
    monthly = pd.crosstab(paired.date.str.slice(0, 7), paired.power_source).reindex(columns=SOURCES, fill_value=0)
    labels = pd.to_datetime(monthly.index + "-01").strftime("%b")
    x = np.arange(len(monthly))
    bottom = np.zeros(len(monthly))
    for source, color in zip(SOURCES, ["#527FAD", "#819C77"]):
        vals = monthly[source].to_numpy()
        bars = ax.bar(x, vals, bottom=bottom, color=color, width=.63, label=source)
        ax.bar_label(bars, labels=[str(v) if v else "" for v in vals], label_type="center",
                     color="white", fontsize=10, weight="bold")
        bottom += vals
    ax.set_xticks(x, labels)
    ax.set_ylabel("Matched rides")
    ax.set_title("Recording source over time", loc="left", pad=16)
    ax.legend(frameon=False, fontsize=9)
    ax.yaxis.set_major_locator(MaxNLocator(integer=True))
    ax.grid(axis="y")
    ax.set_axisbelow(True)
    save(fig, out / "eda_06_power_comparability.png", "Can the rides be compared at similar power?",
         "The observed common power range and recording period help identify limitations before the adjusted heart-rate analysis.",
         "Ranges are descriptive, not confidence intervals. The source and training period differ, so pooled comparisons may be misleading.")


def phase_summary(data, out):
    rows = []
    for column, label, unit in [(HR, "Average heart rate", "bpm"),
                                (CAL, "Estimated active calories per minute", "kcal/min"),
                                (DURATION, "Huawei duration", "min"),
                                (LOAD, "Huawei training load", "score")]:
        for phase in PHASES:
            vals = data.loc[data.calendar_phase_estimate == phase, column].dropna()
            rows.append(stats_row(label, unit, "Huawei Health", phase, vals))
    for source in SOURCES:
        for column, label, unit in [(POWER, "Average power", "W"), (CAD, "Average cadence", "rpm")]:
            for phase in PHASES:
                vals = data.loc[(data.calendar_phase_estimate == phase) & (data.power_source == source), column].dropna()
                rows.append(stats_row(label, unit, source, phase, vals))
    frame = pd.DataFrame(rows).rename(columns={"calendar_group": "calendar_phase_estimate"})
    frame.to_csv(out / "eda_phase_statistics.csv", index=False, float_format="%.3f")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input", required=True, type=Path)
    p.add_argument("--output-dir", required=True, type=Path)
    args = p.parse_args()
    data = filtered(pd.read_csv(args.input))
    paired = data.loc[data.source_status == "matched"].dropna(subset=[HR, POWER])
    args.output_dir.mkdir(parents=True, exist_ok=True)
    phase_plot(data, args.output_dir)
    overlap = common_power(paired, args.output_dir)
    comparability_plot(paired, overlap, args.output_dir)
    phase_summary(data, args.output_dir)
    print("Secondary phase and comparability plots generated; no hypotheses tested.")


if __name__ == "__main__":
    main()
