# Data preparation

The three transcribed source tables are processed with [prepare_data.py](../scripts/prepare_data.py). The original tables remain unchanged.

## Matching rules

- All source IDs must be unique and workout durations must be positive.
- Four byte-identical power images were already excluded during transcription. Three additional repeated views were flagged during image review; the transcribed values match the corresponding original rows, so these views are excluded from the ride table but retained in the match audit.
- A Huawei indoor ride and CYCPLUS ride must have the same visible date, start times within 90 seconds and durations within 120 seconds.
- If the start times differ by up to five minutes and durations differ by up to five minutes, an end-time difference of at most 60 seconds provides an alternate match rule. Such pairs are separately labeled.
- A match must be unique on both sides. No missing date is inferred solely from duration. Dated power rides with no Huawei record on that date are retained separately.
- The calendar is joined by the recorded workout date. Menstruation-marked and other calendar days are distinguished without interpreting unverified marker colors as physiological phases. The estimated calendar cycle day is calculated only after a visible transition from an unmarked day to a menstruation-marked day following a consecutive calendar date.

## Initial preparation result

| Category | Count |
| --- | ---: |
| Huawei source rows | 66 |
| Power source rows after exact-image deduplication | 67 |
| Matched Huawei/CYCPLUS ride pairs | 36 |
| Huawei-only rows | 30 |
| Dated CYCPLUS-only rows | 2 |
| Repeated power views excluded from ride table | 3 |
| Power source rows unresolved because date/time is missing | 26 |
| Provisional combined ride rows | 68 |
| Combined rows with calendar markers available | 64 |

Of the 36 matched pairs, 34 meet the start-time and duration rule and two meet the aligned-end rule. These are rule-based matches, not independent confirmation by the apps. The 26 unresolved power records (21 Zwift and five CYCPLUS) may overlap existing rides; adding them as new rides would risk double counting. Four Huawei outdoor rides lack a readable date and cannot be joined to the calendar. Missing values stay blank. A ride under 10 minutes is flagged for later review rather than automatically deleted.

## Output columns

The private ride table retains source IDs, match rules and time differences. Huawei and power metrics have separate prefixes so values from different apps are not treated as interchangeable. Durations are retained as displayed and converted separately to minutes. Active calories per minute uses Huawei active calories divided by Huawei workout duration. Outdoor Huawei virtual power is kept apart from the power app's reported watt values.

The private match audit records every transcribed power source row, including unmatched records, repeated views and potential duration-only candidates. A duration-only candidate is not an accepted match.

## Running the code

Place the following private input files in a local folder named `data/private/`:

- `huawei_cycling_records.csv`
- `cycling_power_records.csv`
- `pepapp_calendar_records.csv`

From the repository root:

```bash
python scripts/prepare_data.py --input-dir data/private --output-dir outputs/private
python -m unittest discover -s tests -v
```

The script creates `cycling_merged_private.csv` and `cycling_match_review.csv` in the local output folder. These contain sensitive personal data and are not committed. The tests use fictional input rows and verify matching, duplicate handling, uncertainty, and calendar alignment.
