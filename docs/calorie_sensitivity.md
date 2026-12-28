# Extra analysis: calories at comparable power

After the primary analysis, I wanted to check whether the comparison of estimated calories per minute changed when workload was taken into account. This is an exploratory follow-up, not a new primary hypothesis.

I used the 57 matched indoor rides from the heart-rate analysis (9 marked and 48 other rides). All had estimated active calories and a workout duration from Huawei. Using the same sample for the unadjusted and adjusted comparisons makes it easier to see how adjustment changes the estimate.

The response variable is active calories divided by duration in minutes. I fitted a linear regression with the calendar group, average power, workout duration and power source as predictors. I also checked HC3 standard errors, the shared power ranges within each source and a model with a chronological trend.

| Model | Rides | Difference (kcal/min) | Nominal 95% CI | Raw p-value |
| --- | ---: | ---: | --- | ---: |
| Welch test (same matched sample) | 57 | -0.111 | [-0.561, 0.339] | 0.6082 |
| Adjusted regression, classical SE | 57 | -0.292 | [-0.678, 0.094] | 0.1355 |
| Adjusted regression, HC3 SE | 57 | -0.292 | [-0.643, 0.060] | 0.1020 |
| Shared power ranges, HC3 SE | 19 | -0.257 | [-0.747, 0.233] | 0.2796 |
| With chronological trend, HC3 SE | 57 | -0.091 | [-0.450, 0.268] | 0.6129 |

The adjusted estimate was more negative than the unadjusted estimate, but every confidence interval still includes zero. The difference also became smaller after allowing for a time trend. I would not interpret this as evidence of a difference in metabolism, especially because the calorie values are wearable estimates and multiple rides are from the same person. HC3 accounts for unequal error variance, not dependence between rides.

The original three-test Holm correction and the main Huawei Welch result are unchanged. These follow-up p-values are descriptive and unadjusted for multiple comparisons.

The code is in [calorie_sensitivity.py](../scripts/calorie_sensitivity.py).
