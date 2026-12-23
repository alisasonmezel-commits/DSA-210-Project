"""Create preliminary exploratory plots and descriptive statistics.

Run after prepare_data.py, using the private merged CSV:
    python scripts/eda.py --input outputs/private/cycling_merged_private.csv --output-dir outputs/private/eda
"""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
import numpy as np
import pandas as pd

GROUPS = ["menstruation_marked", "other_calendar_day"]
LABELS = {"menstruation_marked": "Menstruation-marked", "other_calendar_day": "Other calendar days"}
COLORS = {"menstruation_marked": "#C84D63", "other_calendar_day": "#39738A"}
SOURCES = ["CYCPLUS Fit", "Zwift Companion"]
PHASES = ["menstruation", "follicular_after_menses", "ovulation_window", "luteal_before_pms", "pms", "unclassified"]
PHASE_NAMES = ["Menstruation", "Post-menses follicular*", "Ovulation window*", "Pre-PMS luteal*", "PMS", "Unclassified"]
HR = "huawei_avg_heart_rate_bpm"
POWER = "power_avg_power_w"
CAL = "active_calories_per_min"
CAD = "power_avg_cadence_rpm"
DURATION = "huawei_duration_minutes"
LOAD = "huawei_training_load"

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 11, "axes.titlesize": 13,
    "axes.titleweight": "bold", "axes.labelsize": 10, "axes.spines.top": False,
    "axes.spines.right": False, "axes.edgecolor": "#B8C3C7",
    "axes.labelcolor": "#263840", "xtick.color": "#425760", "ytick.color": "#425760",
    "text.color": "#20343D", "figure.facecolor": "white", "axes.facecolor": "white",
    "grid.color": "#DDE5E7", "grid.linewidth": 0.6,
})


def save(fig, path, title, subtitle, footnote):
    fig.text(0.04, 0.965, title, fontsize=20, weight="bold", va="top")
    fig.text(0.04, 0.921, subtitle, fontsize=11, color="#52656D", va="top")
    fig.text(0.04, 0.025, footnote, fontsize=9, color="#52656D", va="bottom")
    fig.savefig(path, dpi=160, bbox_inches=None, facecolor="white")
    plt.close(fig)


def filtered(frame):
    """Keep dated indoor rides of at least ten minutes for the primary EDA."""
    return frame.loc[(frame["ride_type"] == "indoor")
                     & (frame["calendar_group"].isin(GROUPS))
                     & (frame["short_ride_flag"] == 0)].copy()


def coverage_plot(all_rides, eligible, paired, output):
    fig, axes = plt.subplots(1, 2, figsize=(12, 6.8), gridspec_kw={"width_ratios": [1.03, 1]})
    fig.subplots_adjust(top=.79, bottom=.20, left=.24, right=.95, wspace=.54)
    labels = ["Combined ride rows", "Calendar-linked", "Primary EDA eligible", "Paired HR + power"]
    values = [len(all_rides), all_rides["calendar_group"].isin(GROUPS).sum(), len(eligible), len(paired)]
    ax = axes[0]
    bars = ax.barh(labels[::-1], values[::-1], color=["#C84D63", "#39738A", "#39738A", "#9AB6C1"])
    ax.bar_label(bars, padding=5, fontsize=11, weight="bold")
    ax.set_xlim(0, max(values) * 1.18)
    ax.set_title("Record coverage", loc="left", pad=16)
    ax.set_xlabel("Number of rides")
    ax.grid(axis="x")
    ax.set_axisbelow(True)
    ax = axes[1]
    counts = eligible["calendar_phase_estimate"].value_counts().reindex(PHASES, fill_value=0)
    bars = ax.barh(PHASE_NAMES[::-1], counts.to_numpy()[::-1],
                   color=["#B9C7CB", "#D49A5B", "#9789B5", "#578DB4", "#70A5A2", "#C84D63"])
    ax.bar_label(bars, padding=4, weight="bold")
    ax.set_xlim(0, max(counts) * 1.25)
    ax.set_title("Calendar phase coverage", loc="left", pad=16)
    ax.set_xlabel("Number of eligible rides")
    ax.grid(axis="x")
    ax.set_axisbelow(True)
    save(fig, output / "eda_01_coverage.png", "Data coverage and calendar groups",
         "A first check of completeness and the number of observations available for each comparison.",
         "* App-based estimates; unclassified days are kept out of the detailed phase comparisons. Counts are not independent participants.")


def distributions_plot(eligible, output):
    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    fig.subplots_adjust(top=.80, bottom=.12, left=.09, right=.96, wspace=.28, hspace=.55)
    panels = [
        (axes[0, 0], eligible[HR].dropna(), "Average heart rate", "bpm", "#39738A"),
        (axes[0, 1], eligible.loc[eligible["power_source"] == SOURCES[0], POWER].dropna(), "Average power · CYCPLUS", "W", "#527FAD"),
        (axes[1, 0], eligible[CAL].dropna(), "Active calories per minute", "kcal/min", "#C58E57"),
        (axes[1, 1], eligible.loc[eligible["power_source"] == SOURCES[1], POWER].dropna(), "Average power · Zwift", "W", "#819C77"),
    ]
    power_min = eligible[POWER].min()
    power_max = eligible[POWER].max()
    power_bins = np.linspace(power_min - 1, power_max + 1, 11)
    for ax, values, title, units, color in panels:
        ax.hist(values, bins=power_bins if units == "W" else 10, color=color, edgecolor="white")
        if len(values):
            ax.axvline(values.median(), color="#20343D", linestyle="--", linewidth=1.5,
                       label=f"Median {values.median():.1f}")
            ax.legend(frameon=False, fontsize=9, loc="upper right")
        ax.set_title(f"{title}  (n={len(values)})", loc="left")
        ax.set_xlabel(units)
        ax.set_ylabel("Rides")
        ax.yaxis.set_major_locator(MaxNLocator(integer=True))
        ax.grid(axis="y")
        ax.set_axisbelow(True)
    save(fig, output / "eda_02_distributions.png", "Distribution of the main outcomes",
         "Histograms of available indoor ride measurements; power is shown separately by recording source.",
         "Only dated indoor rides lasting at least 10 minutes are used. Wearable active calories are estimated values.")


def hr_power_plot(paired, output):
    fig, axes = plt.subplots(1, 2, figsize=(12, 6.5), sharex=True, sharey=True)
    fig.subplots_adjust(top=.73, bottom=.15, left=.08, right=.96, wspace=.12)
    for ax, source in zip(axes, SOURCES):
        data = paired.loc[paired["power_source"] == source]
        for group in GROUPS:
            subset = data.loc[data["calendar_group"] == group]
            ax.scatter(subset[POWER], subset[HR], s=51, c=COLORS[group],
                       edgecolor="white", linewidth=.6, alpha=.86, label=f"{LABELS[group]} (n={len(subset)})")
        ax.set_title(source, loc="left", pad=10)
        ax.set_xlabel("Average power (W)")
        ax.grid(alpha=.8)
        ax.set_axisbelow(True)
        ax.legend(frameon=False, fontsize=9, loc="best")
    axes[0].set_ylabel("Average heart rate (bpm)")
    save(fig, output / "eda_03_heart_rate_power.png", "Heart rate versus cycling power",
         "Each point is a matched ride. Separate panels avoid treating power measurements from different sources as interchangeable.",
         "Descriptive scatterplots only: differences at comparable power require a later adjusted analysis; no causal or statistical conclusion is implied.")


def comparison_panel(ax, data, column, title, unit):
    vals = [data.loc[data["calendar_group"] == group, column].dropna().to_numpy() for group in GROUPS]
    for i, values in enumerate(vals, start=1):
        if not len(values):
            continue
        group = GROUPS[i-1]
        # Keep every observation visible; jitter is deterministic for reproducibility.
        jitter = np.random.default_rng(100 + i).uniform(-.075, .075, len(values))
        ax.scatter(i + jitter, values, s=26, c=COLORS[group], alpha=.58,
                   edgecolor="white", linewidth=.35, zorder=3)
        ax.boxplot(values, positions=[i], widths=.34, patch_artist=True, showfliers=False,
                   boxprops={"facecolor": COLORS[group], "alpha": .22, "edgecolor": COLORS[group]},
                   medianprops={"color": "#273B43", "linewidth": 2},
                   whiskerprops={"color": COLORS[group]}, capprops={"color": COLORS[group]})
    ax.set_xticks([1, 2], [f"Menstruation\n(n={len(vals[0])})", f"Other days\n(n={len(vals[1])})"])
    ax.set_xlim(.55, 2.45)
    ax.set_title(title, loc="left")
    ax.set_ylabel(unit)
    ax.grid(axis="y")
    ax.set_axisbelow(True)


def comparison_plot(eligible, output):
    fig, axes = plt.subplots(2, 2, figsize=(12, 8.4))
    fig.subplots_adjust(top=.80, bottom=.12, left=.09, right=.96, wspace=.29, hspace=.57)
    comparison_panel(axes[0, 0], eligible, HR, "Average heart rate (unadjusted)", "bpm")
    comparison_panel(axes[0, 1], eligible.loc[eligible["power_source"] == SOURCES[0]], POWER,
                     "Average power · CYCPLUS", "W")
    comparison_panel(axes[1, 0], eligible, CAL, "Estimated active calories per minute", "kcal/min")
    comparison_panel(axes[1, 1], eligible.loc[eligible["power_source"] == SOURCES[1]], POWER,
                     "Average power · Zwift", "W")
    # Power panels share the same scale for a consistent visual comparison.
    power_min, power_max = eligible[POWER].min(), eligible[POWER].max()
    margin = max((power_max - power_min) * .06, 1)
    for ax in (axes[0, 1], axes[1, 1]):
        ax.set_ylim(power_min - margin, power_max + margin)
    save(fig, output / "eda_04_group_comparisons.png", "Preliminary menstrual-calendar comparison",
         "Boxplots show medians and interquartile ranges; dots show individual rides and sample sizes appear beneath the groups.",
         "Unadjusted descriptive comparisons. Small groups, repeated observations, workout intensity and recording source may influence results.")


def descriptive_statistics(eligible, output):
    rows = []
    metrics = [(HR, "Average heart rate", "bpm"), (CAL, "Estimated active calories per minute", "kcal/min"),
               (DURATION, "Huawei duration", "min"), (LOAD, "Huawei training load", "score")]
    for column, label, unit in metrics:
        for group in GROUPS:
            values = eligible.loc[eligible["calendar_group"] == group, column].dropna()
            rows.append(stats_row(label, unit, "Huawei Health", group, values))
    for source in SOURCES:
        data = eligible.loc[eligible["power_source"] == source]
        for column, label, unit in [(POWER, "Average power", "W"), (CAD, "Average cadence", "rpm")]:
            for group in GROUPS:
                values = data.loc[data["calendar_group"] == group, column].dropna()
                rows.append(stats_row(label, unit, source, group, values))
    pd.DataFrame(rows).to_csv(output / "eda_descriptive_statistics.csv", index=False, float_format="%.3f")


def stats_row(label, unit, source, group, values):
    return {"metric": label, "unit": unit, "source": source, "calendar_group": group,
            "n": len(values), "mean": values.mean(), "median": values.median(),
            "sample_sd": values.std(ddof=1), "q1": values.quantile(.25),
            "q3": values.quantile(.75), "min": values.min(), "max": values.max()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    args = parser.parse_args()
    frame = pd.read_csv(args.input)
    if frame["ride_id"].duplicated().any():
        raise ValueError("Ride IDs must be unique")
    eligible = filtered(frame)
    paired = eligible.loc[eligible["source_status"] == "matched"].dropna(subset=[HR, POWER])
    args.output_dir.mkdir(parents=True, exist_ok=True)
    coverage_plot(frame, eligible, paired, args.output_dir)
    distributions_plot(eligible, args.output_dir)
    hr_power_plot(paired, args.output_dir)
    comparison_plot(eligible, args.output_dir)
    descriptive_statistics(eligible, args.output_dir)
    print(f"Combined rides: {len(frame)}; eligible indoor rides: {len(eligible)}; paired HR and power: {len(paired)}")


if __name__ == "__main__":
    main()
