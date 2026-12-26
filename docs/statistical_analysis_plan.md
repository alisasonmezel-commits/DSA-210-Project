# Statistical analysis plan

The plan was chosen after reviewing the EDA but before computing hypothesis-test results. This is a single-person observational project, so all inferential results will be considered exploratory. The detailed calendar-period comparisons remain descriptive because several groups are sparse and phase assignments are estimated.

## Primary comparison and planned tests

| Hypothesis | Planned analysis | Main reported estimate |
| --- | --- | --- |
| Heart rate at comparable power | Multiple linear regression on matched indoor rides: average heart rate as outcome, with average power, menstrual-calendar group, power source and ride duration as predictors. Inspect residuals and common power support; use heteroskedasticity-robust standard errors as a model sensitivity check. | Adjusted difference in average heart rate (bpm) |
| Average power | Compare each measurement source separately. A two-sided Welch two-sample t-test is planned for a source with at least five usable observations in each calendar group; a smaller group remains descriptive. This pragmatic minimum is not a guarantee of reliable normal approximation. | Within-source difference in mean power (W) |
| Estimated active calories per minute | Two-sided Welch two-sample t-test using the available Huawei indoor records. Assess distributions, outliers and unequal group sizes. | Difference in mean estimated active calories/min (kcal/min) |

Welch's test does not assume equal variances. It still relies on assumptions about observation independence and sampling distributions. Report group counts, differences, uncertainty intervals and the unadjusted and Holm-adjusted p-values for the planned primary comparisons that can reasonably be evaluated, using a nominal alpha of 0.05. A non-significant result does not establish that the groups are equivalent.

## Repeated observations and sensitivity

- The units are rides recorded by one cyclist, not independent people. Nearby rides and repeated menstrual cycles may be correlated; usual t-test and regression p-values are approximations, not confirmatory evidence.
- Inspect chronological patterns and residuals before interpreting results. When useful, compare a day-level aggregation with ride-level estimates so multiple rides on a day do not dominate. The small number of observed cycles limits reliable cluster-based inference.
- Use only complete required measurements for each analysis, without inventing dates or values.
- The power sources may differ in measurement method and recording period. Do not pool unadjusted raw watt values across apps. For the heart-rate model, check source-specific common ranges and consider a restricted-common-range sensitivity analysis; its much smaller sample should be acknowledged.
- A sensitivity model can omit aligned-end matches and consider chronological training changes, but any model that is unstable or too sparse will be reported descriptively rather than interpreted as a reliable test.
- No model can identify a causal hormonal effect from these observational records. Estimated energy expenditure is a wearable-derived metric, not a direct measurement of metabolism.

This plan records the choices made before hypothesis testing. The [initial Welch test results](hypothesis_testing.md) are now available; the [adjusted heart-rate regression and joint Holm correction](regression_analysis.md) are now available.

