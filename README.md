# Cycling Through the Cycle
### Menstrual Cycle and Cycling Performance | DSA 210 Course Project

## Motivation

Cycling performance can vary even between similar workouts. Since I record both my cycling sessions and menstrual cycle, I want to investigate whether these variations are associated with my cycle. Rather than relying on speed alone, I will look at heart rate in relation to power, cycling power output, and estimated energy expenditure.

## Research Question

How is the menstrual cycle associated with my cycling performance?

## Hypotheses

| Outcome | Null hypothesis (H0) | Alternative hypothesis (H1) |
| --- | --- | --- |
| Heart rate at comparable power | Average heart rate does not differ between calendar groups at comparable cycling power. | Average heart rate differs between calendar groups at comparable cycling power. |
| Average power (W) | Average cycling power does not differ between calendar groups. | Average cycling power differs between calendar groups. |
| Estimated active calories per minute | Estimated active energy expenditure per minute does not differ between calendar groups. | Estimated active energy expenditure per minute differs between calendar groups. |

The primary comparison will use days marked as menstruation and other calendar days. The calendar marker meanings have been clarified: menstruation, estimated ovulation window (including peak marker), and PMS. Short unmarked intervals bracketed by appropriate markers are classified as estimated post-menstruation follicular or pre-PMS luteal periods; uncertain intervals remain unclassified. Detailed phase comparisons will be secondary and depend on group sizes. The three hypotheses are two-sided. I plan to use an alpha level of 0.05 and consider multiple testing and sample size when interpreting the results. Cadence, maximum heart rate, speed, distance, duration, normalized power and training load will be examined as supporting variables.

## Data Sources

This project uses my own workout and menstrual calendar records, covering approximately August–December 2026.

| Source | Data |
| --- | --- |
| Pepapp | Menstrual calendar markers and calendar-based estimates |
| Huawei Health | Indoor and outdoor cycling sessions, heart rate, duration, estimated calories and available training metrics |
| CYCPLUS Fit | Cycling power, cadence, speed, distance, normalized power, intensity factor and training stress score |
| Zwift Companion | Cycling power, cadence, duration, distance and other available metrics |

The [data collection notes](docs/data_collection.md) describe the source records. The [data preparation notes](docs/data_preparation.md) explain the matching results and limitations.

## Methodology

1. Extract metrics from the source records and standardize units.
2. Remove repeated screenshots and match workouts using date, start time and duration, keeping distinct same-day rides separate. Leave uncertain matches unresolved.
3. Join dated rides to the calendar. Treat the calendar markers as app records rather than confirmed physiological cycle phases.
4. Perform exploratory data analysis using descriptive statistics and visualizations.
5. For the heart-rate comparison, use matched indoor rides with comparable power values, accounting for power and duration where the sample permits. For average power, consider CYCPLUS and Zwift separately or account for recording source; their measurement methods have not been verified as equivalent. For estimated active calories per minute, use Huawei active calories divided by session duration. Analyze outdoor records separately where appropriate.
6. Assess statistical test assumptions, repeated observations, effect sizes and uncertainty before interpreting associations. If the data are too limited for a reliable test, report the descriptive results instead.

## Limitations and Privacy

This is an observational, single-person study. The results cannot establish causation or represent all cyclists. Workout intensity, recovery, route conditions and other factors may influence the results. Wearable calorie values are estimates; power measurement methods are not necessarily equivalent between apps. Calendar markers do not confirm ovulation or clinical cycle phase.

Original screenshots, exact menstrual dates, raw individual-level health tables, account identifiers and routes are kept private. Selected EDA figures showing ride-level measurements without exact dates or account identifiers are included with the data owner's approval. The raw source data and summary CSVs are not committed. A publication-ready dataset, if used, will be reviewed separately before sharing.

## Exploratory Analysis

Six reviewed figures are available in the [EDA figure gallery](docs/exploratory_analysis.md#figure-gallery). They show data coverage, outcome distributions, group comparisons, estimated calendar periods and power comparability. These figures summarize the descriptive findings. Initial Welch comparisons for power and estimated energy expenditure are reported in [hypothesis testing](docs/hypothesis_testing.md). The [adjusted heart-rate model and Holm results](docs/regression_analysis.md) complete the planned statistical analysis.

![Heart rate vs cycling power](figures/eda_03_heart_rate_power.png)

## Project Status

- [x] Research question and hypotheses
- [x] Data collection and transcription
- [x] Initial data cleaning, matching and calendar join
- [x] Exploratory data analysis and descriptive review
- [x] Initial Welch tests for power and estimated active calories/min
- [x] Adjusted heart-rate analysis and Holm correction
- [ ] Final presentation

The preparation code is in [scripts/prepare_data.py](scripts/prepare_data.py). The Zwift activity list resolved all previously undated Zwift records; five CYCPLUS records and four Huawei outdoor records still lack readable dates. Unconfirmed records remain available privately for review. See [exploratory analysis](docs/exploratory_analysis.md), the [statistical analysis plan](docs/statistical_analysis_plan.md) and [initial test results](docs/hypothesis_testing.md). See the [regression analysis and joint interpretation](docs/regression_analysis.md) for the final statistical comparisons.

