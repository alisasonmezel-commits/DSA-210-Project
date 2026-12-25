"""Exploratory two-sided Welch tests for power and energy expenditure.

Run after prepare_data.py. Heart rate adjusted for power is analyzed
separately by regression.
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

from eda import CAL, GROUPS, POWER, SOURCES, filtered

MIN_GROUP_N = 5
ALPHA = 0.05


def describe(values):
    values = np.asarray(values, dtype=float)
    n = len(values)
    if not n:
        return dict(n=0, mean=np.nan, sd=np.nan, median=np.nan,
                    minimum=np.nan, maximum=np.nan, iqr_outliers=0)
    q1, q3 = np.percentile(values, [25, 75])
    iqr = q3 - q1
    return dict(n=n, mean=float(values.mean()),
                sd=float(values.std(ddof=1)) if n > 1 else np.nan,
                median=float(np.median(values)), minimum=float(values.min()),
                maximum=float(values.max()),
                iqr_outliers=int(np.sum((values < q1 - 1.5 * iqr) |
                                        (values > q3 + 1.5 * iqr))))


def welch(marked, other, minimum_n=MIN_GROUP_N):
    """Difference is marked minus other. Intervals are nominal, unadjusted."""
    a, b = np.asarray(marked, dtype=float), np.asarray(other, dtype=float)
    sa, sb = describe(a), describe(b)
    na, nb = sa["n"], sb["n"]
    delta = sa["mean"] - sb["mean"]
    row = {f"marked_{k}": v for k, v in sa.items()}
    row.update({f"other_{k}": v for k, v in sb.items()})
    row.update(mean_difference=delta, status="descriptive_only",
               t_stat=np.nan, welch_df=np.nan, p_value=np.nan,
               ci95_low=np.nan, ci95_high=np.nan, hedges_g=np.nan)
    if min(na, nb) < minimum_n:
        return row
    va, vb = sa["sd"]**2, sb["sd"]**2
    se2 = va / na + vb / nb
    if not np.isfinite(se2) or se2 <= 0:
        return row
    df = se2**2 / ((va / na)**2 / (na - 1) + (vb / nb)**2 / (nb - 1))
    result = stats.ttest_ind(a, b, equal_var=False, alternative="two-sided")
    t = delta / np.sqrt(se2)
    ci_half = stats.t.ppf(1 - ALPHA / 2, df) * np.sqrt(se2)
    pooled_sd = np.sqrt(((na - 1) * va + (nb - 1) * vb) / (na + nb - 2))
    # Small-sample correction for the pooled-SD standardized mean difference.
    correction = 1 - 3 / (4 * (na + nb - 2) - 1)
    g = correction * delta / pooled_sd if pooled_sd > 0 else np.nan
    assert np.isclose(t, result.statistic)
    assert np.isclose(df, result.df)
    row.update(status="tested_exploratory", t_stat=t, welch_df=df,
               p_value=float(result.pvalue), ci95_low=delta - ci_half,
               ci95_high=delta + ci_half, hedges_g=g)
    return row


def comparison(data, metric, source, column, unit, analysis_unit="ride"):
    data = data.dropna(subset=[column])
    if analysis_unit == "day":
        data = data.groupby(["date", "calendar_group"], as_index=False)[column].mean()
    samples = [data.loc[data.calendar_group == g, column].to_numpy() for g in GROUPS]
    return {"metric": metric, "source": source, "unit": unit,
            "analysis_unit": analysis_unit, **welch(*samples)}


def run(frame):
    if frame.ride_id.duplicated().any():
        raise ValueError("Duplicate ride IDs")
    eligible = filtered(frame)
    rows = [comparison(eligible.loc[eligible.power_source == src], "average_power", src,
                       POWER, "W") for src in SOURCES]
    rows.append(comparison(eligible, "active_calories_per_min", "Huawei Health", CAL, "kcal/min"))
    # Sensitivity: avoid counting multiple rides recorded on the same day twice.
    rows.append(comparison(eligible, "active_calories_per_min", "Huawei Health",
                           CAL, "kcal/min", analysis_unit="day"))
    return pd.DataFrame(rows)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input", required=True, type=Path)
    p.add_argument("--output-dir", required=True, type=Path)
    args = p.parse_args()
    results = run(pd.read_csv(args.input))
    args.output_dir.mkdir(parents=True, exist_ok=True)
    results.to_csv(args.output_dir / "welch_test_results.csv", index=False, float_format="%.8f")
    print(results[["metric", "source", "analysis_unit", "marked_n", "other_n",
                   "mean_difference", "t_stat", "welch_df", "p_value",
                   "ci95_low", "ci95_high", "hedges_g", "status"]].to_string(index=False))
    print("Raw p-values only; joint Holm correction follows the adjusted heart-rate analysis.")


if __name__ == "__main__":
    main()
