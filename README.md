# Cycling Through the Cycle
*Menstrual Cycle and Cycling Performance | DSA 210 Project*

## Motivation

I cycle regularly and track my workouts using different apps. I was curious whether my menstrual cycle was related to my performance on the bike. Instead of comparing speed alone, I wanted to look at my heart rate, power output and estimated calorie expenditure.

## Main findings

None of the three primary comparisons was statistically significant after adjusting for multiple tests. I found a possible difference in heart rate at comparable power, but the confidence interval was too wide to draw a firm conclusion.

![Estimated differences and confidence intervals for the three primary comparisons](figures/final_results.png)

## Research question

Do my cycling performance metrics differ between menstruation-marked days and other days of my cycle?

| Metric | Null hypothesis (H0) | Alternative hypothesis (HA) |
| --- | --- | --- |
| Average heart rate | No difference at comparable power, duration and source | There is a difference |
| Average power | No difference in mean power | There is a difference |
| Estimated active calories/min | No difference in mean calories/min | There is a difference |

The main comparison is between days marked as menstruation in my calendar and other calendar days. I used two-sided tests with a significance level of 0.05. I also explored the other estimated cycle phases descriptively, since some groups had very few rides.

## My data

I used my own records from approximately August to December 2026.

| App | Data used |
| --- | --- |
| Pepapp | Menstrual calendar and estimated cycle phases |
| Huawei Health | Heart rate, workout duration and estimated calories |
| CYCPLUS Fit | Power (watts), cadence and other cycling metrics |
| Zwift Companion | Power, cadence, distance and duration |

The Zwift rides are mine, although I recorded them through a shared account.

The data were collected from screenshots, so some workouts appeared in more than one app. I matched these records using available dates, times and workout durations, removed confirmed duplicate views and left uncertain matches unresolved.

- **68** combined ride records
- **64** rides linked to the calendar
- **63** eligible indoor rides lasting at least 10 minutes
- **57** matched rides with both heart rate and power available

More details: [Data collection](docs/data_collection.md) and [data preparation](docs/data_preparation.md).

## Analysis

I focused on indoor rides for the main analysis because indoor and outdoor cycling conditions can differ.

- **Exploratory data analysis:** Compare distributions, group sizes and the relationship between heart rate and power.
- **Welch's t-tests:** Compare average power separately for each power source, and estimated active calories per minute. Groups with fewer than five observations were kept descriptive.
- **Multiple linear regression:** Compare average heart rate while accounting for average power, ride duration and power source.
- **Holm correction:** Adjust the p-values because I tested three primary hypotheses.

The test choices were documented before calculating the results in the [analysis plan](docs/statistical_analysis_plan.md).

## Visualizations

![Heart rate versus average power](figures/eda_03_heart_rate_power.png)

Heart rate generally increases with power. This is why comparing heart rate without considering how hard I was cycling could give a misleading result. The power measurements from CYCPLUS and Zwift were also kept separate for the unadjusted comparisons.

[View all six graphs](docs/exploratory_analysis.md#figure-gallery).

## Results

The table shows the estimated difference between menstruation-marked days and other days. A negative value means the estimated metric was lower on marked days. The intervals are nominal 95% confidence intervals.

| Metric | Marked / other rides | Difference | 95% CI | Raw p-value | Holm p-value |
| --- | ---: | ---: | --- | ---: | ---: |
| Adjusted heart rate | 9 / 48 | -2.68 bpm | [-5.76, 0.40] | 0.0871 | 0.2613 |
| Power (Zwift) | 6 / 15 | -3.67 W | [-17.62, 10.29] | 0.5865 | 1.0000 |
| Active calories/min (Huawei) | 10 / 52 | -0.074 kcal/min | [-0.481, 0.332] | 0.7066 | 1.0000 |

- **Heart rate:** The model estimated a lower heart rate on menstruation-marked days at comparable power, duration and source. However, the difference was not statistically significant. The regression had an R² of 0.678; alternative model checks also gave uncertain calendar-group estimates.
- **Power:** Zwift showed a small negative difference. CYCPLUS showed a positive difference of 24.18 W, but I only had three marked rides from that source, so I did not run a hypothesis test for it.
- **Calories:** The estimated difference per minute was small. Comparing daily averages instead of individual rides gave a similar result. In an additional exploratory regression adjusting for power, duration and source, the estimated difference was -0.292 kcal/min (HC3 95% CI: [-0.643, 0.060]). [Calorie sensitivity analysis](docs/calorie_sensitivity.md).

Detailed results: [Welch tests and effect sizes](docs/hypothesis_testing.md) and [regression and Holm correction](docs/regression_analysis.md).

## Conclusion

None of the three null hypotheses could be rejected at the 0.05 level. This does not mean that my menstrual cycle has no relationship with cycling performance. It means that these records did not provide enough statistical evidence to establish a difference.

After looking at my results, I read a systematic review on menstrual cycle and exercise performance and a study of cycling at controlled intensity. The findings were not always consistent across outcomes or participants. Both helped me put my own limited dataset into perspective. [Research context and references](docs/research_context.md).

If I continued this project, I would collect data over more cycles and try to compare workouts with similar intensity and duration. In particular, I would like to see whether the lower adjusted heart rate appears consistently in a larger dataset.

## Limitations

- All the records belong to one cyclist, so the results cannot be generalized to other cyclists. Repeated rides may also be correlated.
- There were fewer menstruation-marked rides, and only 19 matched rides fell within the shared power ranges. The regression and statistical tests are exploratory, not causal.
- Recovery, workout intensity and changes over time could also influence performance.
- Pepapp's phase labels are calendar estimates. Calories are wearable estimates, and power measurements across apps may differ.
- Some dates and matches could not be verified, so the usable sample was smaller than the original record count.

## Code and privacy

The project uses Python, pandas, NumPy, SciPy and Matplotlib. I used AI assistance for coding, analysis and documentation; the underlying records are my own.

My original screenshots, raw data, exact dates, account identifiers and routes are private. The published graphs show individual measurements without exact dates or account identifiers. The code and aggregate results are available here, but repeating the exact analysis requires authorized access to the private data.

The tests use fictional data and can be run without my records:

```bash
pip install -r requirements.txt
python -m unittest discover -s tests -v
```

To try the entire workflow without access to my personal records:

```bash
python scripts/run_demo.py
```

This generates 84 fictional rides and runs the analysis on them. The demo results are separate from the actual project findings; they are not based on my data. [How the demo works](docs/demo.md).

To reproduce the full analysis locally with the [required private inputs](docs/data_preparation.md#running-the-code):

```bash
python scripts/prepare_data.py --input-dir data/private --output-dir outputs/private
python scripts/eda.py --input outputs/private/cycling_merged_private.csv --output-dir outputs/private/eda
python scripts/eda_review.py --input outputs/private/cycling_merged_private.csv --output-dir outputs/private/eda
python scripts/hypothesis_tests.py --input outputs/private/cycling_merged_private.csv --output-dir outputs/private
python scripts/regression_analysis.py --input outputs/private/cycling_merged_private.csv --output-dir outputs/private
python scripts/calorie_sensitivity.py --input outputs/private/cycling_merged_private.csv --output-dir outputs/private
python scripts/plot_final_results.py --welch outputs/private/welch_test_results.csv --regression outputs/private/regression_results.csv --holm outputs/private/holm_results.csv --output outputs/private/final_results.png
```
