# Preliminary exploratory data analysis

The EDA uses the private combined ride table to examine which observations are available and how the main outcomes are distributed. This exploratory stage preceded hypothesis testing and regression.

## Analysis sample

The main EDA is restricted to indoor rides linked to a calendar date and lasting at least ten minutes. Outdoor power estimates are not pooled with indoor power app measurements. The short-ride rule avoids including an unusually brief activity in a comparison of session-level means; the original record is retained.

- Calendar group labels distinguish a menstruation-marked day from other calendar days, not confirmed clinical cycle phases.
- Missing outcome values are omitted only from the plot or summary that requires that outcome.
- Heart rate and power scatterplots require a matched Huawei and power app record.
- CYCPLUS and Zwift power are displayed separately because measurement methods may differ and the sources cover different portions of the study period.
- The detailed estimated calendar-phase categories are used for a coverage check; small groups and uncertain phases warrant caution.

## Initial figures

1. **Data coverage and calendar groups:** counts of combined, calendar-linked, eligible and paired rides, plus the detailed calendar-phase group counts.
2. **Outcome distributions:** histograms for average heart rate, Huawei estimated active calories per minute, and average power by recording source.
3. **Heart rate versus power:** ride-level scatterplots by power source, with menstrual-calendar group indicated by color.
4. **Menstrual-calendar comparisons:** unadjusted boxplots and individual observations for heart rate, average power by source and estimated active calories per minute.

The descriptive statistics table includes sample size, mean, median, sample standard deviation, quartiles, minimum and maximum for the main outcomes and available supporting metrics. Each plot displays sample size, and identical power-axis scales are used where appropriate.

## Run locally

Install the dependencies and generate the private plots from the prepared CSV:

```bash
pip install -r requirements.txt
python scripts/eda.py --input outputs/private/cycling_merged_private.csv --output-dir outputs/private/eda
```

The output folder contains four PNG figures and one descriptive-statistics CSV. Selected reviewed PNG figures are available below; the private input data and descriptive-statistics CSV are excluded from the repository. The generation code contains no individual observations or exact dates.

## Follow-up EDA

The second EDA step adds a five-period descriptive plot and a comparability plot displaying the shared power ranges and monthly source coverage. Unclassified calendar periods are excluded from the five-period comparison; the primary calendar grouping remains binary. Report means, medians and dispersion for classified periods. Because some source-period groups are very small, show individual observations and medians rather than treating all phase comparisons as statistically reliable.

```bash
python scripts/eda_review.py --input outputs/private/cycling_merged_private.csv --output-dir outputs/private/eda
```

This creates two additional PNG figures, a phase summary CSV and a power overlap CSV. The two reviewed figures are available below, while the detailed summary CSVs remain private.

## Figure gallery

The reviewed plots below contain ride-level observations but no exact workout or menstrual dates, identifiable account details, or original screenshots. They are displayed with the data owner's approval.

### Data coverage and phase counts

![Data coverage and phase counts](../figures/eda_01_coverage.png)

The first plot shows the number of rides available for each analysis and the uneven group sizes.

### Distributions of the primary outcomes

![Distributions of the primary outcomes](../figures/eda_02_distributions.png)

Power values are displayed separately for CYCPLUS and Zwift.

### Heart rate and average power

![Heart rate and average power](../figures/eda_03_heart_rate_power.png)

This is an unadjusted association, not a test of the difference at comparable power.

### Menstruation-marked versus other calendar days

![Menstruation-marked versus other calendar days](../figures/eda_04_group_comparisons.png)

The points are individual rides and the boxes summarize group distributions.

### Estimated calendar periods

![Estimated calendar periods](../figures/eda_05_phase_comparisons.png)

The phase comparisons are descriptive because several groups have very few observations.

### Power comparability and recording period

![Power comparability and recording period](../figures/eda_06_power_comparability.png)

The overlapping ranges and monthly recording-source coverage highlight limitations for adjusted analysis.

## Next step

The [statistical analysis plan](statistical_analysis_plan.md) specifies the proposed tests, common-support checks and limitations. The unadjusted heart-rate plot does not test heart rate at comparable power. The [initial Welch results](hypothesis_testing.md) cover power and estimated energy expenditure; the [adjusted heart-rate analysis and Holm correction](regression_analysis.md) are also available.

