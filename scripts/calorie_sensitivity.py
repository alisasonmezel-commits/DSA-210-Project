"""An extra, exploratory calorie-rate comparison at comparable workload.

This is NOT a new primary hypothesis or a replacement for the Huawei Welch test.
It uses the matched ride sample from the heart-rate analysis, with complete
calorie rate, so that the unadjusted and adjusted comparisons can be distinguished.
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

from eda import CAL, GROUPS
from hypothesis_tests import welch
from regression_analysis import common_support, design, fit_ols, paired


def summarize(data, label, trend=False):
    x, names = design(data, trend=trend)
    fit = fit_ols(x, data[CAL].to_numpy(float))
    i = names.index("menstruation_marked")
    difference = fit["beta"][i]
    rows = []
    for name, cov in [("classical", fit["covariance"]), ("HC3", fit["hc3"])]:
        se = np.sqrt(cov[i, i])
        critical = stats.t.ppf(.975, fit["df"])
        rows.append(dict(model=label, covariance=name, n=len(data),
                         marked_n=int((data.calendar_group == GROUPS[0]).sum()),
                         other_n=int((data.calendar_group == GROUPS[1]).sum()),
                         difference_kcal_min=difference, ci95_low=difference-critical*se,
                         ci95_high=difference+critical*se,
                         raw_p=2*stats.t.sf(abs(difference/se), fit["df"]),
                         r2=fit["r2"], power_coefficient_per_10w=fit["beta"][names.index("power_per_10w")]))
    return rows


def run(frame):
    data = paired(frame).dropna(subset=[CAL])
    marked, other = [data.loc[data.calendar_group == g, CAL].to_numpy() for g in GROUPS]
    w = welch(marked, other)
    rows = [dict(model="matched_unadjusted_welch", covariance="Welch", n=len(data),
                 marked_n=len(marked), other_n=len(other),
                 difference_kcal_min=w["mean_difference"], ci95_low=w["ci95_low"],
                 ci95_high=w["ci95_high"], raw_p=w["p_value"])]
    rows.extend(summarize(data, "matched_adjusted"))
    support, _ = common_support(data)
    rows.extend(summarize(support, "common_power_range"))
    rows.extend(summarize(data, "chronological_trend", trend=True))
    return pd.DataFrame(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    results = run(pd.read_csv(args.input))
    results.to_csv(args.output_dir / "calorie_sensitivity_results.csv", index=False,
                   float_format="%.8f")
    print(results.round(4).to_string(index=False))
    print("Exploratory after the primary analysis; not included in the three-test Holm family.")


if __name__ == "__main__":
    main()
