# Cycling Through the Cycle
### Menstrual Cycle and Cycling Performance | DSA 210 Course Project

## Overview

As a cyclist, I wanted to understand whether my performance changes across my menstrual cycle. I combined my own cycling and menstrual calendar records from four apps to study heart rate, power output and estimated energy expenditure.

The main finding is that **none of the three planned comparisons was statistically significant at the 0.05 level after Holm correction**. The adjusted heart-rate estimate was lower on menstruation-marked days, but the confidence interval included zero. The data are too limited to conclude that the cycle has no association with performance.

## Research question and hypotheses

How is the menstrual cycle associated with my cycling performance?

| Outcome | Null hypothesis (H0) | Alternative hypothesis (HA) |
| --- | --- | --- |
| Average heart rate at comparable power | No adjusted difference between calendar groups | An adjusted difference exists |
| Average cycling power (W) | No difference in mean power between calendar groups | A difference in mean power exists |
| Estimated active calories/min | No difference in mean estimated active calories/min | A difference in mean estimated active calories/min exists |

The primary comparison is between menstruation-marked days and other calendar days. All three hypotheses are two-sided. Other calendar phases, cadence and additional training metrics are supporting descriptive information. App-estimated phases are not confirmed physiological phases.

## Data

My records cover approximately August–December 2026.

| Source | Measurements |
| --- | --- |
| Pepapp | Menstrual calendar markers and estimated cycle periods |
| Huawei Health | Indoor/outdoor workouts, heart rate, duration, estimated energy expenditure |
| CYCPLUS Fit | Power, cadence, speed, distance and training metrics |
| Zwift Companion | Power, cadence, distance, duration and elevation |

The Zwift activities are my own rides recorded through a shared account; its profile name is not used as evidence of who rode. See the [data collection notes](docs/data_collection.md) for the original record counts and the [data preparation notes](docs/data_preparation.md) for the matching rules.

| Analysis coverage | Count |
| --- | ---: |
| Combined ride records | 68 |
| Calendar-linked rides | 64 |
| Eligible indoor rides (at least 10 minutes) | 63 |
| Matched rides with complete heart rate and power | 57 |

## Methodology

1. Transcribe app records, standardize units and exclude confirmed duplicate views.
2. Match rides across apps using date, start time and duration, with separate rules for Zwift dates and aligned-end matches. Keep distinct same-day rides separate and leave uncertain matches unresolved.
3. Join the rides to the calendar and filter the primary analysis to eligible indoor rides.
4. Explore distributions, group sizes, correlations and power comparability before selecting the statistical analyses.
5. Use source-specific two-sided Welch t-tests for power and Huawei estimated active calories/min. If a group has fewer than five usable observations, report descriptive statistics only.
6. Fit a multiple linear regression for average heart rate using calendar group, average power, power source and workout duration. Inspect residuals and check robustness.
7. Apply Holm correction to the three testable primary hypotheses at alpha = 0.05.

The [statistical analysis plan](docs/statistical_analysis_plan.md) was documented before computing the hypothesis-test results.

## Exploratory analysis

![Heart rate versus average power](figures/eda_03_heart_rate_power.png)

The scatterplot motivates controlling for power when comparing heart rate. Source-specific power ranges differ, so I did not pool the unadjusted power measurements across apps.

The [six-figure gallery](docs/exploratory_analysis.md#figure-gallery) includes record coverage, distributions, group comparisons, estimated calendar periods and shared power ranges. Each figure explains the relevant sample and limitations.

## Results

Differences are the menstruation-marked group minus the other-day group. The heart-rate coefficient is adjusted for power, duration and source; the other differences are unadjusted within their respective sources. Confidence intervals are nominal 95% intervals.

| Outcome | Marked / other rides | Estimated difference | 95% CI | Raw p | Holm p |
| --- | ---: | ---: | --- | ---: | ---: |
| Adjusted average heart rate | 9 / 48 | -2.68 bpm | [-5.76, 0.40] | 0.0871 | 0.2613 |
| Average power (Zwift) | 6 / 15 | -3.67 W | [-17.62, 10.29] | 0.5865 | 1.0000 |
| Estimated active calories/min (Huawei) | 10 / 52 | -0.074 kcal/min | [-0.481, 0.332] | 0.7066 | 1.0000 |

- **Heart rate:** The regression explained 67.8% of the in-sample variation (R²). The adjusted calendar-group estimate remained uncertain with HC3 robust standard errors, shared-power-range restriction, omission of aligned-end matches and an elapsed-time trend.
- **Power:** Zwift's observed mean was slightly lower on marked days. CYCPLUS showed the opposite descriptive pattern (+24.18 W), but only three marked rides were available, so no CYCPLUS hypothesis test was conducted.
- **Estimated active calories/min:** The observed difference was small. Aggregating rides from the same day gave a similar result.

[Welch tests and effect sizes](docs/hypothesis_testing.md) · [Regression diagnostics and Holm correction](docs/regression_analysis.md)

## Conclusion

The three primary null hypotheses could not be rejected. In this dataset, I did not find sufficient evidence that average power, estimated active calories per minute, or heart rate at comparable modeled workload differed between menstruation-marked days and other calendar days.

The negative adjusted heart-rate estimate is a useful starting point for further investigation, not a basis for claiming a physiological effect. With more records across several additional cycles, a more standardized training protocol and better-balanced groups, a future analysis could estimate the associations more precisely.

## Limitations and privacy

- This is a single-person observational project; repeated rides and cycles are not independent people. The uncertainty estimates are exploratory, not confirmatory, and cannot establish causation.
- The groups are uneven, and the source-specific shared power ranges contain only 19 matched rides. A common linear relationship across sources is an approximation.
- Training intensity, recovery, chronological training changes and other factors may confound the results.
- Calendar markers are estimates, and wearable-derived energy expenditure is not a direct metabolic measurement. Power measurements across apps may not be equivalent.
- Some ambiguous or missing dates could not be recovered; those records were not forced into the joined analysis.
- Exact workout and menstrual dates, original screenshots, account identifiers, routes and individual-level data tables are kept private. The selected plots contain ride-level points without exact dates or account identifiers and are shared with the data owner's approval. The public repository contains code, synthetic test cases and reported results, but the original data are not publicly downloadable; exact reproduction therefore requires authorized access to the private source data.

## Reproducibility

Python, pandas, NumPy, SciPy and Matplotlib were used for the data workflow and tests. AI-assisted coding, analysis and documentation support was used; the underlying records are my own.

Install dependencies and run the tests (which use fictional data):

```bash
pip install -r requirements.txt
python -m unittest discover -s tests -v
```

With the authorized private source files in `data/private/` (see [input requirements](docs/data_preparation.md#running-the-code)), the full workflow is:

```bash
python scripts/prepare_data.py --input-dir data/private --output-dir outputs/private
python scripts/eda.py --input outputs/private/cycling_merged_private.csv --output-dir outputs/private/eda
python scripts/eda_review.py --input outputs/private/cycling_merged_private.csv --output-dir outputs/private/eda
python scripts/hypothesis_tests.py --input outputs/private/cycling_merged_private.csv --output-dir outputs/private
python scripts/regression_analysis.py --input outputs/private/cycling_merged_private.csv --output-dir outputs/private
```

## Project documentation

- [Data collection](docs/data_collection.md)
- [Data preparation and matching](docs/data_preparation.md)
- [Exploratory analysis and figure gallery](docs/exploratory_analysis.md)
- [Statistical analysis plan](docs/statistical_analysis_plan.md)
- [Hypothesis testing](docs/hypothesis_testing.md)
- [Regression and multiple-testing results](docs/regression_analysis.md)
