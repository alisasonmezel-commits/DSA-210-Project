"""Run the project with fictional records, never personal data."""
import argparse
from datetime import date, timedelta
from pathlib import Path
import subprocess
import sys

import numpy as np

from prepare_data import H_FIELDS, P_FIELDS, write_csv


def make_records():
    rng = np.random.default_rng(210)
    huawei, power, calendar, activities = [], [], [], []
    for i in range(84):
        day = (date(2000, 1, 1) + timedelta(days=i)).isoformat()
        cycle_day = i % 28
        marker = ("menstruation_marker" if cycle_day < 5 else
                  "purple_marker" if cycle_day == 13 else
                  "teal_marker" if 11 <= cycle_day <= 15 else
                  "orange_marker" if cycle_day >= 24 else "unmarked")
        calendar.append(dict(date=day, calendar_marker=marker,
                             menstruation_marked=str(int(cycle_day < 5))))
        minutes = int(rng.integers(35, 101))
        duration = f"{minutes // 60:02}:{minutes % 60:02}:00"
        watts = int(rng.integers(90, 201))
        hr = int(round(100 + .30 * watts + rng.normal(0, 5)))
        kcal = int(round(minutes * (2 + .035 * watts + rng.normal(0, .4))))
        cadence = int(rng.integers(70, 101))
        distance = round(20 + .17 * i, 2)
        elevation = int(rng.integers(0, 200))
        zwift = i % 2 == 0
        huawei.append(dict.fromkeys(H_FIELDS, "") | dict(
            record_id=f"DEMO_H{i:03}", source="Huawei Health", ride_type="indoor",
            date=day, start_time="10:00:00", duration_hms=duration,
            avg_heart_rate_bpm=hr, max_heart_rate_bpm=hr+15,
            active_calories_kcal=kcal, total_calories_kcal=kcal+50,
            training_load=round(minutes * watts / 100, 1),
            aerobic_training_effect=2.5))
        power.append(dict.fromkeys(P_FIELDS, "") | dict(
            record_id=f"DEMO_P{i:03}", source="Zwift Companion" if zwift else "CYCPLUS Fit",
            date="" if zwift else day, start_time="" if zwift else "10:00:00",
            date_time_status="missing" if zwift else "visible",
            possible_duplicate_of="", duration_hms=duration, elapsed_hms=duration,
            distance_km=distance, avg_power_w=watts, max_power_w=watts+55,
            normalized_power_w=watts+8, training_stress_score=round(minutes*watts/200, 1),
            intensity_factor=round(watts/240, 2), avg_cadence_rpm=cadence,
            max_cadence_rpm=cadence+12, calories_kcal=kcal, elevation_gain_m=elevation))
        if zwift:
            activities.append(dict(date=day, distance_km=distance,
                                   elevation_gain_m=elevation, calories_kcal=kcal,
                                   duration_display=duration[:5]))
    return huawei, power, calendar, activities


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=Path("outputs/demo"))
    root = parser.parse_args().output_dir.resolve()
    marker = root / "FICTIONAL_DATA.txt"
    if root.exists() and any(root.iterdir()) and not marker.is_file():
        parser.error("Choose an empty directory or an existing demo directory.")
    root.mkdir(parents=True, exist_ok=True)
    marker.write_text("Fictional records for testing only. No personal or study data.\n",
                      encoding="utf-8")
    source, results = root / "source_data", root / "results"
    for name, records in zip(
        ["huawei_cycling_records", "cycling_power_records", "pepapp_calendar_records",
         "zwift_activity_dates"], make_records()
    ):
        write_csv(source / (name + ".csv"), list(records[0]), records)

    scripts = Path(__file__).resolve().parent

    def run(script, *args):
        subprocess.run([sys.executable, str(scripts / script), *map(str, args)], check=True)

    run("prepare_data.py", "--input-dir", source, "--output-dir", results)
    merged = results / "cycling_merged_private.csv"
    for script in ("eda.py", "eda_review.py", "hypothesis_tests.py",
                   "regression_analysis.py", "calorie_sensitivity.py"):
        run(script, "--input", merged, "--output-dir", results)
    run("plot_final_results.py", "--welch", results / "welch_test_results.csv",
        "--regression", results / "regression_results.csv",
        "--holm", results / "holm_results.csv", "--output", results / "final_results.png")
    print(f"Fictional demo finished: {root}")


if __name__ == "__main__":
    main()
