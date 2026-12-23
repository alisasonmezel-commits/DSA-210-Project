# Preliminary exploratory data analysis

The first EDA step uses the private combined ride table to examine which observations are available and how the main outcomes are distributed. No hypothesis tests or regression models have been run yet.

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

The output folder contains four PNG figures and one descriptive-statistics CSV. These are generated from individual health records, so the outputs are kept private until reviewed for publication. The generation code contains no individual observations or exact dates.

## Next step

Interpret the distributions, examine common power ranges and potential source/time confounding, and consider the small and uneven calendar group sizes before choosing statistical tests. The unadjusted heart-rate plot does not test heart rate at comparable power. Results from repeated sessions of one person cannot be interpreted as independent participants.
