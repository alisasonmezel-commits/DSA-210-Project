# Data preparation

The transcribed source tables and supplementary Zwift activity list are processed with [prepare_data.py](../scripts/prepare_data.py). The original tables remain unchanged.

## Matching rules

- All source IDs must be unique and workout durations must be positive.
- Four byte-identical power images were already excluded during transcription. Three additional repeated views were flagged during image review; the transcribed values match the corresponding original rows, so these views are excluded from the ride table but retained in the match audit.
- A Huawei indoor ride and CYCPLUS ride must have the same visible date, start times within 90 seconds and durations within 120 seconds.
- If the start times differ by up to five minutes and durations differ by up to five minutes, an end-time difference of at most 60 seconds provides an alternate match rule. Such pairs are separately labeled.
- A dated Zwift activity-list entry is identified by distance, displayed duration (minute precision for longer rides), elevation, and calories (allowing a one-kcal rounding difference). Once the date is confirmed, match to a Huawei indoor workout on that date only if there is exactly one such recorded workout, and the duration difference is at most 120 seconds. The missing Zwift start time remains blank. New rides outside the original study period are excluded.
- A match must be unique on both sides. No missing date is inferred solely from duration. Dated power rides with no Huawei record on that date are retained separately.
- The calendar is joined by the recorded workout date. Menstruation-marked versus other days remains the primary grouping. The calendar owner confirmed the marker meanings: red/pink menstruation, blue ovulation window, purple peak ovulation estimate, orange PMS. The secondary grouping assigns short unmarked runs (at most 14 days, with consecutive dates) between menstruation and the ovulation window to estimated post-menstruation follicular days, and between the ovulation window and PMS or menstruation to estimated pre-PMS luteal days. The 14-day rule is a conservative data-processing choice, not a clinical definition. The long unmarked gap and other uncertain days remain unclassified. The estimated calendar cycle day is calculated only after a visible transition from a non-menstruation-marked day to a menstruation-marked day.

## Updated preparation result

| Category | Count |
| --- | ---: |
| Huawei source rows | 66 |
| Power source rows after exact-image deduplication | 67 |
| Matched Huawei/power ride pairs | 57 |
| Huawei-only rows | 9 |
| Dated CYCPLUS-only rows | 2 |
| Repeated power views excluded from ride table | 3 |
| Power source rows unresolved because date/time is missing | 5 |
| Provisional combined ride rows | 68 |
| Combined rows with calendar markers available | 64 |

Of the 57 matched pairs, 34 meet the CYCPLUS start-time and duration rule, two meet the aligned-end rule, and 21 match the recovered Zwift date and duration. These are rule-based matches, not independent confirmation by the apps. All 21 detailed Zwift records were uniquely identified in the dated activity list. The five unresolved CYCPLUS records may overlap existing rides; adding them as new rides would risk double counting. Four Huawei outdoor rides lack a readable date and cannot be joined to the calendar. Missing values stay blank. A ride under 10 minutes is flagged for later review rather than automatically deleted.

## Output columns

The private ride table retains source IDs, match rules and time differences. Huawei and power metrics have separate prefixes so values from different apps are not treated as interchangeable. Durations are retained as displayed and converted separately to minutes. Active calories per minute uses Huawei active calories divided by Huawei workout duration. Outdoor Huawei virtual power is kept apart from the power app's reported watt values.

The private match audit records every transcribed power source row, including unmatched records, repeated views and potential duration-only candidates. A duration-only candidate is not an accepted match.

## Running the code

Place the following private input files in a local folder named `data/private/`:

- `huawei_cycling_records.csv`
- `cycling_power_records.csv`
- `pepapp_calendar_records.csv`
- `zwift_activity_dates.csv` (supplementary; dates recovered without altering the original power records)

From the repository root:

```bash
python scripts/prepare_data.py --input-dir data/private --output-dir outputs/private
python -m unittest discover -s tests -v
```

The script creates `cycling_merged_private.csv` and `cycling_match_review.csv` in the local output folder. These contain sensitive personal data and are not committed. The tests use fictional input rows and verify matching, duplicate handling, uncertainty, and calendar alignment.
