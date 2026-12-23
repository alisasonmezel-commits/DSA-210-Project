"""Join personal cycling records without guessing missing dates.

Run with:
    python scripts/prepare_data.py --input-dir data/private --output-dir outputs/private
The input CSVs are intentionally kept private. The script uses the Python standard library.
"""
import argparse
import csv
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path


def read_csv(path):
    with path.open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def write_csv(path, fields, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def seconds(value):
    parts = [int(part) for part in value.split(":")]
    assert len(parts) in (2, 3), value
    h, m = parts[:2]
    s = parts[2] if len(parts) == 3 else 0
    assert h >= 0 and 0 <= m < 60 and 0 <= s < 60, value
    return h * 3600 + m * 60 + s


def validate_workouts(rows):
    ids = [r["record_id"] for r in rows]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate source IDs")
    for r in rows:
        if r["date"]:
            date.fromisoformat(r["date"])
        if r["start_time"]:
            datetime.strptime(r["start_time"], "%H:%M" if len(r["start_time"]) == 5 else "%H:%M:%S")
        if seconds(r["duration_hms"]) <= 0:
            raise ValueError("Nonpositive workout duration: " + r["record_id"])
        for low, high in [("avg_heart_rate_bpm", "max_heart_rate_bpm"),
                          ("active_calories_kcal", "total_calories_kcal"),
                          ("avg_power_w", "max_power_w"), ("avg_cadence_rpm", "max_cadence_rpm")]:
            if r.get(low) and r.get(high) and float(r[low]) > float(r[high]):
                raise ValueError("Inconsistent values: " + r["record_id"])


def recover_zwift_dates(power, activities):
    """Match detailed Zwift records to dated list entries by four visible metrics."""
    entries = [dict(row) for row in power]
    candidates = {}
    for i, row in enumerate(entries):
        if row["source"] != "Zwift Companion" or row["date"]:
            continue
        candidates[i] = [
            j for j, listing in enumerate(activities)
            if float(row["distance_km"]) == float(listing["distance_km"])
            and float(row["elevation_gain_m"]) == float(listing["elevation_gain_m"])
            and abs(float(row["calories_kcal"]) - float(listing["calories_kcal"])) <= 1
            and row["duration_hms"].startswith(listing["duration_display"])
        ]
    counts = Counter(j for options in candidates.values() for j in options)
    for i, options in candidates.items():
        if len(options) == 1 and counts[options[0]] == 1:
            listing = activities[options[0]]
            date.fromisoformat(listing["date"])
            entries[i]["date"] = listing["date"]
            entries[i]["date_time_status"] = "zwift_activity_list_date"
    return entries


def candidate(huawei, power):
    """Require the same date; Zwift date-only matches are separately labeled."""
    if (huawei["ride_type"] != "indoor" or not huawei["date"]
            or huawei["date"] != power["date"]):
        return None
    hd, pd = seconds(huawei["duration_hms"]), seconds(power["duration_hms"])
    if power["source"] == "Zwift Companion":
        if power.get("date_time_status") == "zwift_activity_list_date" and abs(hd - pd) <= 120:
            return (huawei["record_id"], "zwift_date_duration", "", abs(hd - pd), "")
        return None
    if (power["source"] != "CYCPLUS Fit"
            or not huawei["start_time"] or not power["start_time"]):
        return None
    hs, ps = seconds(huawei["start_time"]), seconds(power["start_time"])
    start_gap, duration_gap = abs(hs - ps), abs(hd - pd)
    end_gap = abs(hs + hd - ps - pd)
    if start_gap <= 90 and duration_gap <= 120:
        rule = "date_start_duration"
    elif start_gap <= 300 and duration_gap <= 300 and end_gap <= 60:
        # Devices can be started several minutes apart but stopped together.
        rule = "date_aligned_end"
    else:
        return None
    return (huawei["record_id"], rule, start_gap, duration_gap, end_gap)


def marker_lookup(calendar):
    marks = {}
    previous = None
    visible_start = None
    previous_marked = False
    for row in sorted(calendar, key=lambda r: r["date"]):
        day = date.fromisoformat(row["date"])
        marked = row["menstruation_marked"]
        if marked not in ("0", "1") or row["date"] in marks:
            raise ValueError("Invalid or repeated calendar record")
        marked = marked == "1"
        consecutive = previous is not None and day == previous + timedelta(days=1)
        if not consecutive:
            visible_start = None
        if consecutive and marked and not previous_marked:
            visible_start = day
        # No first-cycle day is inferred if the calendar begins mid-period.
        marks[row["date"]] = {
            "calendar_marker": row["calendar_marker"],
            "menstruation_marked": int(marked),
            "calendar_group": "menstruation_marked" if marked else "other_calendar_day",
            "calendar_cycle_day_estimate": (day - visible_start).days + 1 if visible_start else "",
        }
        previous, previous_marked = day, marked
    # Marker meanings are supplied by the calendar owner. Infer unmarked
    # segments only when bracketed by the appropriate markers and short enough
    # to avoid assigning phases across a long undocumented gap.
    phase_names = {
        "menstruation_marker": "menstruation",
        "teal_marker": "ovulation_window",
        "purple_marker": "ovulation_window",
        "orange_marker": "pms",
    }
    days = sorted(marks)
    for i, day in enumerate(days):
        marker = marks[day]["calendar_marker"]
        marks[day]["calendar_phase_estimate"] = phase_names.get(marker, "unclassified")
        marks[day]["ovulation_peak_marker"] = int(marker == "purple_marker")
    i = 0
    while i < len(days):
        if marks[days[i]]["calendar_marker"] != "unmarked":
            i += 1
            continue
        start = i
        while i < len(days) and marks[days[i]]["calendar_marker"] == "unmarked":
            i += 1
        if start == 0 or i == len(days) or i - start > 14:
            continue
        left, right = days[start - 1], days[i]
        if (date.fromisoformat(right) - date.fromisoformat(left)).days != i - start + 1:
            continue
        before, after = marks[left]["calendar_marker"], marks[right]["calendar_marker"]
        phase = None
        if before == "menstruation_marker" and after in ("teal_marker", "purple_marker"):
            phase = "follicular_after_menses"
        elif before in ("teal_marker", "purple_marker") and after in ("orange_marker", "menstruation_marker"):
            phase = "luteal_before_pms"
        if phase:
            for day in days[start:i]:
                marks[day]["calendar_phase_estimate"] = phase
    return marks


H_FIELDS = [
    "duration_hms", "total_calories_kcal", "active_calories_kcal",
    "avg_heart_rate_bpm", "max_heart_rate_bpm", "training_load",
    "aerobic_training_effect", "distance_km", "avg_speed_kmh", "max_speed_kmh",
    "avg_virtual_power_w", "avg_virtual_cadence_rpm", "ascent_m", "descent_m",
]
P_FIELDS = [
    "duration_hms", "elapsed_hms", "distance_km", "avg_speed_kmh", "max_speed_kmh",
    "avg_power_w", "max_power_w", "normalized_power_w", "training_stress_score",
    "intensity_factor", "avg_cadence_rpm", "max_cadence_rpm", "calories_kcal", "elevation_gain_m",
]
C_FIELDS = ["calendar_marker", "menstruation_marked", "calendar_group", "calendar_cycle_day_estimate",
            "calendar_phase_estimate", "ovulation_peak_marker"]
FIELDS = ["ride_id", "huawei_record_id", "power_record_id", "source_status", "ride_type",
          "date", "start_time", "match_rule", "start_gap_seconds", "duration_gap_seconds",
          "end_gap_seconds", "power_source", "power_date_status", "huawei_duration_minutes", "power_duration_minutes",
          "active_calories_per_min", "short_ride_flag", *C_FIELDS,
          *["huawei_" + key for key in H_FIELDS], *["power_" + key for key in P_FIELDS]]
AUDIT_FIELDS = ["power_record_id", "power_source", "date", "start_time", "duration_hms",
                "decision", "power_date_status", "possible_duplicate_of", "matched_huawei_record_id", "match_rule",
                "start_gap_seconds", "duration_gap_seconds", "end_gap_seconds",
                "candidate_huawei_record_ids", "reason"]


def merge(huawei, power, calendar, zwift_activities=None):
    power = recover_zwift_dates(power, zwift_activities or [])
    validate_workouts(huawei + power)
    cal = marker_lookup(calendar)
    hmap = {r["record_id"]: r for r in huawei}
    pmap = {r["record_id"]: r for r in power}
    audit, candidates = {}, {}
    for p in power:
        pid = p["record_id"]
        base = dict(power_record_id=pid, power_source=p["source"], date=p["date"],
                    start_time=p["start_time"], duration_hms=p["duration_hms"],
                    possible_duplicate_of=p["possible_duplicate_of"],
                    power_date_status=p.get("date_time_status", ""))
        audit[pid] = base
        if p["possible_duplicate_of"]:
            original = pmap.get(p["possible_duplicate_of"])
            # Source-image review flagged these repeated views. Keep an audit trail;
            # don't promote a conflicting repeat to a second ride.
            fields = ["source", "date", "start_time", *P_FIELDS]
            equal = original is not None and all(p[k] == original[k] for k in fields)
            base.update(decision="excluded_repeated_view" if equal else "needs_review",
                        reason="Previously flagged repeated view; transcribed values match" if equal
                        else "Previously flagged duplicate has conflicting or missing original")
        elif not p["date"] or (not p["start_time"] and p.get("date_time_status") != "zwift_activity_list_date"):
            duration_only = sorted(
                (abs(seconds(h["duration_hms"]) - seconds(p["duration_hms"])), h["record_id"])
                for h in huawei if h["ride_type"] == "indoor" and h["date"]
                and abs(seconds(h["duration_hms"]) - seconds(p["duration_hms"])) <= 120
            )
            base.update(decision="unresolved_missing_datetime",
                        candidate_huawei_record_ids=";".join(x[1] for x in duration_only),
                        reason="Date/time missing. Duration-only candidates are not matches.")
        else:
            candidates[pid] = [c for h in huawei if (c := candidate(h, p)) is not None]
            if p["source"] == "Zwift Companion":
                # Date plus duration is only accepted on a day with a single
                # Huawei indoor session. Multiple same-day rides need review.
                dated_indoor = [h for h in huawei if h["ride_type"] == "indoor" and h["date"] == p["date"]]
                if len(dated_indoor) != 1:
                    candidates[pid] = []

    # Accept a pair only when each side has exactly one candidate.
    # This stops a ride being counted twice or linked by date alone.
    counts = Counter(c[0] for options in candidates.values() for c in options)
    matches, power_only = {}, []
    for pid, options in candidates.items():
        p, row = pmap[pid], audit[pid]
        row["candidate_huawei_record_ids"] = ";".join(c[0] for c in options)
        if len(options) == 1 and counts[options[0][0]] == 1:
            hid, rule, start_gap, duration_gap, end_gap = options[0]
            row.update(decision="matched", matched_huawei_record_id=hid, match_rule=rule,
                       start_gap_seconds=start_gap, duration_gap_seconds=duration_gap, end_gap_seconds=end_gap,
                       reason=("Unique list-confirmed date and duration; Zwift start time unavailable"
                               if rule == "zwift_date_duration" else "Unique date/time and duration or end-time match"))
            matches[hid] = (p, row)
        elif options:
            row.update(decision="unresolved_ambiguous",
                       reason="Multiple plausible records or shared Huawei candidate")
        elif any(h["date"] == p["date"] for h in huawei):
            row.update(decision="unresolved_same_date", reason="Same date exists, but timestamps do not meet match rules")
        elif p["source"] == "CYCPLUS Fit":
            row.update(decision="dated_power_only", reason="No dated Huawei workout on that date")
            power_only.append(p)
        else:
            row.update(decision="unresolved_source", reason="Source not yet eligible for automated matching")

    def combined(h=None, p=None, match=None):
        h, p, match = h or {}, p or {}, match or {}
        row = dict(huawei_record_id=h.get("record_id", ""), power_record_id=p.get("record_id", ""),
                   ride_type=h.get("ride_type", "indoor"),
                   source_status="matched" if h and p else ("huawei_only" if h else "power_only"),
                   date=h.get("date") or p.get("date", ""), start_time=h.get("start_time") or p.get("start_time", ""),
                   power_source=p.get("source", ""), power_date_status=p.get("date_time_status", ""))
        for key in ["match_rule", "start_gap_seconds", "duration_gap_seconds", "end_gap_seconds"]:
            row[key] = match.get(key, "")
        for prefix, fields, source in [("huawei_", H_FIELDS, h), ("power_", P_FIELDS, p)]:
            row.update({prefix + field: source.get(field, "") for field in fields})
        hd = seconds(h["duration_hms"]) / 60 if h else None
        pd = seconds(p["duration_hms"]) / 60 if p else None
        row["huawei_duration_minutes"] = round(hd, 4) if hd is not None else ""
        row["power_duration_minutes"] = round(pd, 4) if pd is not None else ""
        row["active_calories_per_min"] = round(float(h["active_calories_kcal"]) / hd, 4) if hd and h.get("active_calories_kcal") else ""
        row["short_ride_flag"] = int((hd if hd is not None else pd) < 10)
        row.update(cal.get(row["date"], dict.fromkeys(C_FIELDS, "")))
        return row

    rides = []
    for h in huawei:
        p, match = matches.get(h["record_id"], (None, None))
        rides.append(combined(h, p, match))
    rides.extend(combined(p=p) for p in power_only)
    rides.sort(key=lambda r: (not bool(r["date"]), r["date"], r["start_time"], r["huawei_record_id"], r["power_record_id"]))
    for i, row in enumerate(rides, start=1):
        row["ride_id"] = f"R{i:03d}"
    assert len({r["huawei_record_id"] for r in rides if r["huawei_record_id"]}) == len(hmap)
    power_ids = [r["power_record_id"] for r in rides if r["power_record_id"]]
    assert len(power_ids) == len(set(power_ids))
    assert len(audit) == len(power)
    assert len(rides) == len(huawei) + len(power_only)
    return rides, [audit[key] for key in sorted(audit)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    h = read_csv(args.input_dir / "huawei_cycling_records.csv")
    p = read_csv(args.input_dir / "cycling_power_records.csv")
    c = read_csv(args.input_dir / "pepapp_calendar_records.csv")
    activity_file = args.input_dir / "zwift_activity_dates.csv"
    activities = read_csv(activity_file) if activity_file.exists() else []
    rides, audit = merge(h, p, c, activities)
    write_csv(args.output_dir / "cycling_merged_private.csv", FIELDS, rides)
    write_csv(args.output_dir / "cycling_match_review.csv", AUDIT_FIELDS, audit)
    print("Ride rows:", len(rides))
    print("Source status:", dict(Counter(r["source_status"] for r in rides)))
    print("Power decisions:", dict(Counter(r["decision"] for r in audit)))
    print("Calendar coverage:", sum(bool(r["calendar_group"]) for r in rides))


if __name__ == "__main__":
    main()
