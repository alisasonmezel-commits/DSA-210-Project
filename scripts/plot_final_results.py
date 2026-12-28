"""Plot the three primary effect estimates using aggregate result tables only."""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import MaxNLocator


def primary_rows(welch, regression, holm):
    hr = regression.loc[(regression.model == "primary") &
                        (regression.covariance == "classical") &
                        (regression.term == "menstruation_marked")].iloc[0]
    power = welch.loc[(welch.source == "Zwift Companion") &
                      (welch.analysis_unit == "ride")].iloc[0]
    calories = welch.loc[(welch.source == "Huawei Health") &
                         (welch.analysis_unit == "ride")].iloc[0]
    return [
        ("Adjusted heart rate", "bpm", hr.estimate_bpm, hr.ci95_low, hr.ci95_high,
         "Adjusted average heart rate", hr.marked_n, hr.other_n),
        ("Average power (Zwift)", "W", power.mean_difference, power.ci95_low, power.ci95_high,
         "Zwift average power", power.marked_n, power.other_n),
        ("Active calories/min (Huawei)", "kcal/min", calories.mean_difference,
         calories.ci95_low, calories.ci95_high, "Huawei estimated active calories/min",
         calories.marked_n, calories.other_n),
    ]


def plot(welch, regression, holm, output):
    rows = primary_rows(welch, regression, holm)
    p_values = holm.set_index("comparison").holm_p
    fig, axes = plt.subplots(3, 1, figsize=(10.2, 6.9))
    fig.subplots_adjust(top=.78, bottom=.15, left=.32, right=.96, hspace=1.13)
    fig.patch.set_facecolor("white")
    fig.text(.055, .955, "Cycling performance: estimated differences",
             fontsize=21, weight="bold", color="#233943", va="top")
    fig.text(.055, .899, "Menstruation-marked days minus other days | nominal 95% confidence intervals",
             fontsize=11, color="#52656D", va="top")
    all_contain_zero = all(lo <= 0 <= hi for _, _, _, lo, hi, *_ in rows)
    all_nonsig = all(p_values.loc[key] > .05 for _, _, _, _, _, key, _, _ in rows)
    if all_contain_zero and all_nonsig:
        takeaway = "All intervals include zero; none of the three Holm-adjusted tests is significant."
    else:
        takeaway = "The dashed line is zero difference; use Holm-adjusted p-values for the primary decisions."
    fig.text(.055, .842, takeaway, fontsize=11, color="#39738A", weight="bold", va="top")
    for ax, row in zip(axes, rows):
        name, unit, effect, lo, hi, key, n_marked, n_other = row
        bound = max(abs(effect), abs(lo), abs(hi), 1e-8) * 1.11
        ax.set_xlim(-bound, bound)
        ax.set_ylim(-.55, .55)
        ax.axvline(0, ls="--", color="#B7C3CA", lw=1.5)
        ax.errorbar(effect, 0, xerr=[[effect-lo], [hi-effect]],
                    fmt="o", markersize=8, color="#C84D63", capsize=5, lw=2.4, zorder=3)
        ax.grid(axis="x", alpha=.2)
        ax.set_yticks([])
        ax.xaxis.set_major_locator(MaxNLocator(nbins=5))
        for edge in ("left", "top", "right"):
            ax.spines[edge].set_visible(False)
        ax.spines["bottom"].set_color("#B8C3C7")
        ax.tick_params(axis="x", labelsize=10, colors="#425760")
        ax.set_xlabel(f"Difference ({unit})", fontsize=10, labelpad=3, color="#425760")
        ax.text(-.42, .8, name, transform=ax.transAxes, fontsize=11.5,
                weight="bold", color="#233943", va="center")
        ax.text(-.42, .38, f"{int(n_marked)} marked / {int(n_other)} other rides",
                transform=ax.transAxes, fontsize=10, color="#52656D", va="center")
        p = p_values.loc[key]
        digits = 3 if unit == "kcal/min" else 2
        ax.set_title(f"{effect:+.{digits}f} [{lo:.{digits}f}, {hi:.{digits}f}] {unit}   |   Holm p = {p:.3f}",
                     fontsize=11, color="#233943", loc="left", pad=6)
    fig.text(.055, .045,
             "Separate units and scales. Intervals rely on approximate independence; all records are from one cyclist.",
             color="#52656D", fontsize=9)
    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output, dpi=160, facecolor="white")
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--welch", type=Path, required=True)
    parser.add_argument("--regression", type=Path, required=True)
    parser.add_argument("--holm", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    plot(pd.read_csv(args.welch), pd.read_csv(args.regression),
         pd.read_csv(args.holm), args.output)


if __name__ == "__main__":
    main()
