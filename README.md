# Cycling Through the Cycle
### Menstrual Cycle and Cycling Performance | DSA 210 Course Project

## Motivation

Cycling performance can vary between training sessions even when the type of exercise is similar. As a cyclist who records both my training sessions and menstrual cycle, I want to investigate whether these variations are associated with different stages of my cycle. I am particularly interested in the relationship between power output, heart rate and estimated energy expenditure rather than relying on cycling speed alone.

## Research Questions

1. Does average or maximum heart rate differ across menstrual cycle stages?
2. Does estimated active energy expenditure per minute vary across cycle stages?
3. Is there a difference in cycling power output, cadence, duration or training load across cycle stages?
4. At comparable power outputs, does heart rate differ across cycle stages?
5. Does cycling frequency differ between menstruation and non-menstruation days, assuming the activity records provide sufficient coverage?

## Hypotheses

- **H1:** Average heart rate differs across menstrual cycle stages.
- **H2:** Estimated active energy expenditure per minute differs across cycle stages.
- **H3:** Average cycling power differs across cycle stages.
- **H4:** Heart rate at comparable power outputs differs across cycle stages.
- **H5:** Cycling frequency differs between menstruation and non-menstruation days.

These are exploratory hypotheses. The direction and magnitude of any differences will be assessed using the collected data.

## Data Sources

This project uses my own recorded data, covering approximately August–December 2026, subject to verification of the available records.

| Source | Data |
| --- | --- |
| Pepapp | Recorded menstruation dates and calendar-based cycle estimates |
| Huawei Health | Indoor and outdoor cycling sessions, heart rate, duration, estimated calories and available training metrics |
| Additional cycling records | Power output, cadence, speed, distance and other available cycling metrics |

The initial collection contains 66 Huawei Health screenshots and 71 additional cycling screenshots, including some repeated files. These counts refer to source images, not unique workouts.

## Planned Methodology

1. Extract workout metrics from the source records and standardize units.
2. Match records by date, start time, duration and other available session attributes. Keep separate workouts on the same day and remove verified duplicates.
3. Join the workout records with the menstrual cycle data. Calendar-based phase assignments will be treated as estimates, not confirmed ovulation measurements. Use recorded menstruation status for a simpler primary comparison if phase classification is uncertain.
4. Perform exploratory data analysis using descriptive statistics and visualizations. Analyze indoor and outdoor sessions separately where appropriate.
5. Compare heart rate, estimated active calories per minute, power output and other available metrics across cycle stages.
6. If sample size and measurement quality permit, use statistical tests, effect sizes and regression to examine associations while accounting for workout duration, power and cycling type. Distinguish sensor-measured power from estimated or virtual power.

## Limitations and Privacy

This is an observational, single-person study. Findings will describe associations within my own records and will not establish causation or represent all cyclists. Training intensity, route conditions, recovery and other factors may affect the results. Wearable calorie values are estimates, and the availability and measurement method of power data may vary by session.

Raw health screenshots, exact menstrual dates, personal identifiers and GPS routes will not be published. Any dataset prepared for the public repository will be reviewed for privacy before publication.

## Project Status

The research question, initial data sources and planned methodology have been defined. Data extraction, cleaning, analysis and results will be completed in subsequent stages.
