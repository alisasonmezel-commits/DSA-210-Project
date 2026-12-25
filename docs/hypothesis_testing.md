# Initial hypothesis testing

## Method

The initial comparisons follow the [statistical analysis plan](statistical_analysis_plan.md). Only indoor rides with a calendar match, a duration of at least ten minutes and the required measurement are included. The groups are menstruation-marked days and other calendar days (not confirmed physiological phases).

For average power and estimated active calories per minute, the null hypothesis is equal group means and the alternative is unequal means. I use two-sided Welch's t-tests because the group sizes and variances differ. The planned minimum is five observations per group; below that threshold I report descriptive results only. No IQR-flagged observations were found within these comparison groups, and no observations were removed as outliers.

The estimated difference is the menstruation-marked mean minus the other-day mean. The intervals are nominal 95% Welch confidence intervals. Hedges' g is a small-sample-corrected pooled-SD standardized mean difference, reported as a descriptive effect size; Welch's test itself does not assume equal variances.

## Results

| Outcome and source | Marked n | Other n | Marked mean (SD) | Other mean (SD) | Mean difference |
| --- | ---: | ---: | ---: | ---: | ---: |
| Power, Zwift (W) | 6 | 15 | 147.67 (10.42) | 151.33 (19.61) | -3.67 W |
| Power, CYCPLUS (W) | 3 | 34 | 154.00 (6.08) | 129.82 (16.54) | +24.18 W |
| Estimated active calories/min, Huawei | 10 | 52 | 8.28 (0.50) | 8.36 (0.80) | -0.07 kcal/min |

| Outcome | Welch t | df | Raw p-value | 95% CI for difference | Hedges' g |
| --- | ---: | ---: | ---: | --- | ---: |
| Zwift power | -0.554 | 17.00 | 0.587 | [-17.62, 10.29] W | -0.199 |
| CYCPLUS power | — | — | — | — | — |
| Huawei active calories/min | -0.382 | 19.15 | 0.707 | [-0.481, 0.332] kcal/min | -0.096 |

## Interpretation

- **Average power:** The Zwift data do not provide evidence against the null at the nominal 0.05 threshold. The estimated difference is small and the confidence interval spans zero. CYCPLUS shows a higher observed mean on menstruation-marked days, but only three such rides are available, so this source is descriptive only. The opposing directions also underline why the sources are not pooled. The test result for Zwift does not establish the same conclusion for CYCPLUS.
- **Estimated active calories per minute:** The observed difference is small. The raw p-value exceeds 0.05 and the confidence interval includes zero, so there is insufficient evidence against the null. These wearable estimates should not be interpreted as direct metabolic measurements.
- A failure to reject either null does not demonstrate equal performance. The small and unequal groups, repeated observations by the same cyclist, training differences across the recording periods and uncontrolled workout intensity limit inference. The tests and confidence intervals rely on approximate independence and are exploratory. No causal effect can be established.

## Day-level sensitivity

One day includes two eligible Huawei rides. Averaging the measurements within each day gives 10 marked days and 51 other days, a mean difference of -0.059 kcal/min, a nominal 95% CI of [-0.466, 0.348], and p = 0.764 (Welch t = -0.304, df = 19.26). This produces a similar conclusion to the ride-level comparison, but it does not eliminate correlation between different days.

## Next analysis

The adjusted heart-rate model remains pending. The reported p-values are unadjusted. Once that analysis is available, the three planned testable primary comparisons (adjusted heart rate, Zwift power and Huawei estimated active calories/min) will be evaluated together using the Holm correction. The day-level sensitivity comparison is not part of that primary comparison family.

## Reproduce locally

```bash
pip install -r requirements.txt
python scripts/hypothesis_tests.py --input outputs/private/cycling_merged_private.csv --output-dir outputs/private
python -m unittest discover -s tests -v
```

The script saves an aggregate results CSV locally; the underlying individual records and exact dates are not included in the repository.
