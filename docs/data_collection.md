# Data collection

I collected screenshots of my cycling workouts and menstrual calendar because the apps do not provide all the information in one dataset. The source tables were transcribed separately before matching. The Zwift rides are my own rides recorded through a shared profile; the profile identifier is excluded.

## Cycling records

| Source | Records transcribed | Available measurements |
| --- | ---: | --- |
| Huawei Health | 66 | Workout duration, average and maximum heart rate, total and active calories, training load, aerobic training effect; distance, speed and estimated power/cadence for outdoor rides when available |
| CYCPLUS Fit | 46 | Duration, distance, speed, power, normalized power, training stress score, intensity factor and cadence |
| Zwift Companion | 21 | Duration, distance, elevation gain, calories, power and cadence |

The power screenshots originally included 71 images. Four identical images were excluded, leaving 67 source records (46 CYCPLUS Fit and 21 Zwift Companion). Three other records look like repeated views of existing workouts and are flagged for review. These counts represent source records, not the total number of distinct rides.

## Calendar records

I transcribed the calendar into a separate table with 143 daily records. I recorded the visible calendar markers rather than assuming that a predicted cycle phase or ovulation date was confirmed. An unmarked day is not proof that menstruation did not occur.

## Data quality and privacy

- Each workout screenshot was assigned a source-specific record ID.
- I kept rides on the same day separate. A date alone is not enough to identify a workout.
- Four Huawei records and five CYCPLUS records have dates or times that could not be read clearly. The dates and times were not visible in the 21 detailed Zwift screenshots. All 21 dates were subsequently recovered from the activity-list screenshots using the matching rules in [data preparation](data_preparation.md); their missing start times were not guessed.
- I retained source-specific metrics and units. Huawei's estimated outdoor power is distinct from the power values reported by other apps; the measurement method for the latter has not yet been verified.
- Exact dates, names, account identifiers, routes and original screenshots are not uploaded to this repository. The individual-level tables are kept privately; selected approved plots show ride-level measurements without exact dates or account identifiers.

## Next steps in the completed workflow

See [data preparation](data_preparation.md) for duplicate review, matching and the calendar join, [exploratory analysis](exploratory_analysis.md) for the figures, and [regression and joint results](regression_analysis.md) for the final statistical comparisons.
