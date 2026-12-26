"""Adjusted heart-rate analysis and Holm correction for the planned tests.

All output tables are aggregate. The diagnostic plots contain ride-level
residuals and are intended for local inspection only.
"""
import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

from eda import DURATION, GROUPS, HR, POWER, SOURCES, filtered
from hypothesis_tests import run as run_welch

ALPHA = .05


def holm(p_values):
    """Holm adjusted p-values in original order (including ties)."""
    p = np.asarray(p_values, dtype=float)
    if p.ndim != 1 or not np.all(np.isfinite(p)) or np.any((p < 0) | (p > 1)):
        raise ValueError("Expected finite p-values between 0 and 1")
    order = np.argsort(p, kind="stable")
    sorted_adjusted = np.minimum(1, np.maximum.accumulate(
        p[order] * np.arange(len(p), 0, -1)))
    adjusted = np.empty_like(p)
    adjusted[order] = sorted_adjusted
    return adjusted


def fit_ols(x, y):
    """OLS via QR; classical and HC3 covariance matrices."""
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    n, k = x.shape
    if n <= k or np.linalg.matrix_rank(x) != k:
        raise ValueError("Insufficient observations or rank-deficient design")
    q, r = np.linalg.qr(x, mode="reduced")
    beta = np.linalg.solve(r, q.T @ y)
    fitted = x @ beta
    residual = y - fitted
    h = np.sum(q**2, axis=1)
    if np.any(h >= 1 - 1e-10):
        raise ValueError("Unit leverage makes HC3 unavailable")
    inv_r = np.linalg.solve(r, np.eye(k))
    bread = inv_r @ inv_r.T
    df = n - k
    sse = float(residual @ residual)
    mse = sse / df
    sst = float(np.sum((y-y.mean())**2))
    weighted = q * (residual / (1-h))[:, None]
    hc3_covariance = inv_r @ (weighted.T @ weighted) @ inv_r.T
    return dict(beta=beta, fitted=fitted, residual=residual, leverage=h,
                covariance=mse * bread, hc3=hc3_covariance, df=df,
                r2=1-sse/sst, adjusted_r2=1-(sse/df)/(sst/(n-1)),
                rmse=np.sqrt(mse))


def paired(frame):
    if frame.ride_id.duplicated().any():
        raise ValueError("Duplicate ride IDs")
    return (filtered(frame).loc[lambda d: (d.source_status == "matched") &
                d.power_source.isin(SOURCES)]
            .dropna(subset=[HR, POWER, DURATION, "date"])
            .sort_values("date").reset_index(drop=True))


def common_support(data):
    """Retain rides within the intersection of both group power ranges by source."""
    keep = pd.Series(False, index=data.index)
    rows = []
    for source in SOURCES:
        sub = data.loc[data.power_source == source]
        groups = [sub.loc[sub.calendar_group == g, POWER] for g in GROUPS]
        if any(v.empty for v in groups):
            continue
        lo = max(v.min() for v in groups)
        hi = min(v.max() for v in groups)
        idx = sub.index[sub[POWER].between(lo, hi)]
        keep.loc[idx] = True
        retained = data.loc[idx]
        rows.append(dict(source=source, lower_w=lo, upper_w=hi,
                         marked_n=int((retained.calendar_group == GROUPS[0]).sum()),
                         other_n=int((retained.calendar_group == GROUPS[1]).sum())))
    return data.loc[keep].copy(), pd.DataFrame(rows)


def design(data, trend=False):
    power = (data[POWER] - data[POWER].mean()) / 10
    duration = (data[DURATION] - data[DURATION].mean()) / 10
    columns = [np.ones(len(data)), (data.calendar_group == GROUPS[0]).astype(float),
               power, (data.power_source == SOURCES[1]).astype(float), duration]
    names = ["intercept", "menstruation_marked", "power_per_10w",
             "zwift_vs_cycplus", "duration_per_10min"]
    if trend:
        dates = pd.to_datetime(data.date)
        days = (dates - dates.min()).dt.days.astype(float)
        columns.append((days - days.mean()) / 30)
        names.append("elapsed_per_30days")
    return np.column_stack(columns), names


def model_summary(data, label, trend=False):
    x, names = design(data, trend)
    y = data[HR].to_numpy(float)
    fit = fit_ols(x, y)
    n, k = x.shape
    rows = []
    tcrit = stats.t.ppf(.975, fit["df"])
    for cov_type, cov in [("classical", fit["covariance"]), ("HC3", fit["hc3"])]:
        se = np.sqrt(np.diag(cov))
        t_value = fit["beta"] / se
        p = 2 * stats.t.sf(np.abs(t_value), fit["df"])
        for i, name in enumerate(names):
            rows.append(dict(model=label, covariance=cov_type, term=name,
                             n=n, marked_n=int((data.calendar_group == GROUPS[0]).sum()),
                             other_n=int((data.calendar_group == GROUPS[1]).sum()),
                             df=fit["df"], estimate_bpm=fit["beta"][i],
                             se=se[i], t_stat=t_value[i], raw_p=p[i],
                             ci95_low=fit["beta"][i]-tcrit*se[i],
                             ci95_high=fit["beta"][i]+tcrit*se[i],
                             r2=fit["r2"], adjusted_r2=fit["adjusted_r2"],
                             residual_rmse_bpm=fit["rmse"]))
    standardized = (x[:, 1:] - x[:, 1:].mean(axis=0)) / x[:, 1:].std(axis=0)
    condition = float(np.linalg.cond(standardized))
    e = fit["residual"]
    cook = (e**2 / (k * fit["rmse"]**2)) * fit["leverage"] / (1-fit["leverage"])**2
    # Breusch-Pagan LM: auxiliary regression of squared residuals on predictors.
    squared = e**2
    aux = x @ np.linalg.lstsq(x, squared, rcond=None)[0]
    bp_lm = n * (1 - np.sum((squared-aux)**2) / np.sum((squared-squared.mean())**2))
    diagnostics = dict(model=label, n=n, residual_shapiro_p=stats.shapiro(e).pvalue,
                       breusch_pagan_p=stats.chi2.sf(bp_lm, k-1),
                       chronological_residual_lag1_r=np.corrcoef(e[:-1], e[1:])[0,1],
                       standardized_predictor_condition=condition,
                       max_cooks_distance=float(cook.max()),
                       cooks_over_4_over_n=int((cook > 4/n).sum()))
    return pd.DataFrame(rows), diagnostics, fit


def plot_diagnostics(fit, output):
    e = fit["residual"]
    fig, ax = plt.subplots(1, 3, figsize=(13,4))
    ax[0].scatter(fit["fitted"], e, alpha=.75)
    ax[0].axhline(0, color="grey", linestyle="--")
    ax[0].set(xlabel="Fitted average heart rate (bpm)", ylabel="Residual (bpm)", title="Residuals vs fitted")
    stats.probplot(e, dist="norm", plot=ax[1])
    ax[1].set_title("Normal Q-Q")
    ax[2].plot(np.arange(1,len(e)+1), e, marker=".", linewidth=1)
    ax[2].axhline(0, color="grey", linestyle="--")
    ax[2].set(xlabel="Chronological ride order (not equal time intervals)", ylabel="Residual (bpm)", title="Residuals in ride order")
    fig.tight_layout()
    fig.savefig(output, dpi=150)
    plt.close(fig)


def run(frame, output):
    data = paired(frame)
    support, overlap = common_support(data)
    models = [("primary", data, False),
              ("common_power_range", support, False),
              ("omit_aligned_end", data.loc[data.match_rule != "date_aligned_end"], False),
              ("chronological_trend", data, True)]
    tables, diagnostics = [], []
    for label, subset, trend in models:
        result, check, fit = model_summary(subset, label, trend)
        tables.append(result)
        diagnostics.append(check)
        if label == "primary":
            plot_diagnostics(fit, output / "regression_diagnostics_private.png")
    coefficients = pd.concat(tables, ignore_index=True)
    hr_p = coefficients.loc[(coefficients.model == "primary") &
                            (coefficients.covariance == "classical") &
                            (coefficients.term == "menstruation_marked"), "raw_p"].item()
    welch = run_welch(frame)
    power_p = welch.loc[(welch.source == "Zwift Companion") & (welch.analysis_unit == "ride"), "p_value"].item()
    cal_p = welch.loc[(welch.source == "Huawei Health") & (welch.analysis_unit == "ride"), "p_value"].item()
    family = pd.DataFrame({"comparison": ["Adjusted average heart rate", "Zwift average power",
                                        "Huawei estimated active calories/min"],
                           "raw_p": [hr_p, power_p, cal_p]})
    family["holm_p"] = holm(family.raw_p)
    family["reject_h0_at_0_05"] = family.holm_p <= ALPHA
    for name, table in [("regression_results", coefficients), ("regression_diagnostics", pd.DataFrame(diagnostics)),
                        ("regression_common_support", overlap), ("holm_results", family)]:
        table.to_csv(output / (name + ".csv"), index=False, float_format="%.8f")
    return coefficients, pd.DataFrame(diagnostics), overlap, family


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    coefficients, diagnostics, support, family = run(pd.read_csv(args.input), args.output_dir)
    print(coefficients.loc[coefficients.term == "menstruation_marked"].round(4).to_string(index=False))
    print(diagnostics.round(4).to_string(index=False))
    print(support.to_string(index=False))
    print(family.round(4).to_string(index=False))


if __name__ == "__main__":
    main()
