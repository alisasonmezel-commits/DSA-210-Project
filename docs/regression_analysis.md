# Adjusted heart-rate analysis and multiple testing

## Model

To compare average heart rate at a similar cycling workload, I fit the planned multiple linear regression using the 57 matched indoor rides with complete heart rate, average power, duration and calendar-group data. There are 9 rides on menstruation-marked days and 48 on other calendar days; all 57 are on different days, but they are repeated observations of one cyclist.

The response is Huawei average heart rate (bpm). The predictors are the menstruation marker (1 for marked days, 0 otherwise), average power in 10 W units, ride duration in 10-minute units and a power-source indicator (1 for Zwift and 0 for CYCPLUS). Power and duration are centered at their sample means. The calendar coefficient therefore estimates a difference in bpm holding the other modeled variables constant. The model assumes a common linear power and duration slope across sources and groups. It does not establish a causal hormonal effect.

H0: the adjusted calendar-group coefficient is zero.  
HA: the coefficient differs from zero.

The primary model uses ordinary least squares with two-sided t-tests and nominal 95% confidence intervals. HC3 heteroskedasticity-robust standard errors are a sensitivity check, using the same residual degrees of freedom for the t reference. The classical p-value is used in the preplanned primary test family; HC3 and other sensitivity fits are not separate primary tests.

## Primary regression results

| Predictor | Coefficient (bpm) | Standard error | Nominal 95% CI | Raw p-value |
| --- | ---: | ---: | --- | ---: |
| Intercept | 148.59 | 0.73 | [147.13, 150.05] | <0.001 |
| Menstruation-marked day | -2.68 | 1.54 | [-5.76, 0.40] | 0.0871 |
| Average power (per 10 W) | +3.29 | 0.33 | [2.64, 3.95] | <0.001 |
| Zwift vs CYCPLUS | -7.12 | 1.29 | [-9.71, -4.53] | <0.001 |
| Duration (per 10 min) | -0.08 | 0.14 | [-0.36, 0.20] | 0.5613 |

n = 57; residual df = 52; R² = 0.678; adjusted R² = 0.653; residual standard error = 4.03 bpm. R² describes in-sample fit, not predictive accuracy.

The estimated average heart rate is 2.68 bpm lower on menstruation-marked days at fixed average power, duration and source. The interval includes zero (t = -1.744, p = 0.0871), so the data do not establish an adjusted difference at the nominal 0.05 threshold. Power is strongly associated with average heart rate in the fitted model. Source and recording period may be confounded, so the source coefficient is not a calibrated device difference.

## Diagnostics and sensitivity

The residual-vs-fitted plot does not show an obvious strong funnel or curvature, and the normal Q-Q plot is reasonably linear with some tail deviations. The Shapiro-Wilk residual check (p = 0.765) and approximate Breusch-Pagan LM test (p = 0.290) do not detect strong deviations, but these checks have limited power and do not prove the assumptions hold. Three observations exceed the heuristic Cook's distance threshold of 4/n (maximum 0.129); they are flagged for review, not deleted. The chronological residual lag-one correlation is 0.180 (ride order, irregular time intervals), and some residuals appear to cluster over time. Thus independence is not guaranteed. The usual confidence intervals and p-values are exploratory.

The source-specific power intervals shared by both calendar groups are:

| Source | Shared range (W) | Marked rides retained | Other rides retained |
| --- | --- | ---: | ---: |
| CYCPLUS | 147–158 | 3 | 2 |
| Zwift | 132–159 | 6 | 8 |

Only 19 rides remain in the restricted sample, making the primary model's reliance on a common slope beyond the shared ranges an important limitation. The following sensitivity results report the calendar coefficient (not independent additional hypothesis tests).

| Model | n | Difference (bpm) | Nominal 95% CI | Raw p |
| --- | ---: | ---: | --- | ---: |
| Primary, HC3 standard errors | 57 | -2.68 | [-5.83, 0.47] | 0.0937 |
| Shared power range, classical SE | 19 | -2.28 | [-5.82, 1.25] | 0.1879 |
| Shared power range, HC3 | 19 | -2.28 | [-6.55, 1.99] | 0.2708 |
| Excluding aligned-end matches, classical SE | 55 | -2.65 | [-5.73, 0.43] | 0.0900 |
| Excluding aligned-end matches, HC3 | 55 | -2.65 | [-5.78, 0.48] | 0.0948 |
| Adding linear elapsed-time trend, classical SE | 57 | -1.21 | [-3.92, 1.49] | 0.3714 |
| Adding linear elapsed-time trend, HC3 | 57 | -1.21 | [-4.13, 1.70] | 0.4068 |

All estimates have the same direction, but their magnitude changes with the addition of a chronological trend, and every interval includes zero. The narrow common-power sample is particularly uncertain (only two CYCPLUS other-day observations). HC3 addresses heteroskedasticity, not dependence or unmeasured confounding. These sensitivity checks do not resolve those limitations.

## Joint Holm correction

The family consists of the three planned testable primary comparisons: the adjusted heart-rate regression, the Zwift average-power Welch test and the Huawei estimated active-calories-per-minute Welch test. CYCPLUS power remains descriptive because the marked group has only three observations. The day-level calorie sensitivity and heart-rate sensitivity models are excluded from the family. Raw Welch results are documented in [initial hypothesis testing](hypothesis_testing.md).

| Primary comparison | Raw p-value | Holm-adjusted p-value | Decision at alpha = 0.05 |
| --- | ---: | ---: | --- |
| Adjusted average heart rate | 0.0871 | 0.2613 | Fail to reject H0 |
| Zwift average power | 0.5865 | 1.0000 | Fail to reject H0 |
| Huawei estimated active calories/min | 0.7066 | 1.0000 | Fail to reject H0 |

Holm's step-down method adjusts for the three comparisons and caps adjusted p-values at 1. None of the three primary null hypotheses is rejected. Adjustment does not remove dependence among repeated rides or solve the observational design limitations.

## Interpretation

The data do not provide sufficient statistical evidence of a difference between menstruation-marked days and other calendar days for these three outcomes under the planned analyses. This is not evidence of equivalence or absence of an effect. In particular, the adjusted heart-rate estimate is negative but uncertain, and the two power sources do not exhibit the same descriptive pattern. The study is restricted to one cyclist, with uneven calendar-group counts and app-estimated phases. Training intensity, recovery, changes over time and other unmeasured factors remain possible explanations.

## Reproduce locally

```bash
pip install -r requirements.txt
python scripts/regression_analysis.py --input outputs/private/cycling_merged_private.csv --output-dir outputs/private
python -m unittest discover -s tests -v
```

The analysis generates aggregate coefficient, model-diagnostic, common-support and Holm-result CSVs and a private residual diagnostic figure. The private ride table, generated tables and individual diagnostic points are not committed. Unit tests use fictional data and check the OLS, HC3, Holm correction and source-specific overlap calculations.
