import unittest
from scripts.prepare_data import H_FIELDS, P_FIELDS, candidate, marker_lookup, merge, recover_zwift_dates


def huawei(record_id, day="2000-01-03", time="09:00", duration="01:00:00"):
    return {**dict.fromkeys(H_FIELDS, ""), "record_id": record_id,
            "source": "Huawei Health", "ride_type": "indoor",
            "date": day, "start_time": time, "duration_hms": duration,
            "active_calories_kcal": "300", "avg_heart_rate_bpm": "140"}


def power(record_id, day="2000-01-03", time="09:00:10", duration="01:00:00",
          duplicate=""):
    return {**dict.fromkeys(P_FIELDS, ""), "record_id": record_id,
            "source": "CYCPLUS Fit", "date": day, "start_time": time,
            "duration_hms": duration, "avg_power_w": "100", "possible_duplicate_of": duplicate}


def calendar():
    return [{"date": f"2000-01-0{i}", "calendar_marker": "menstruation_marker" if marked else "unmarked",
             "menstruation_marked": str(marked)} for i, marked in [(1, 1), (2, 0), (3, 1), (4, 1)]]


class PreparationTests(unittest.TestCase):
    def test_same_day_rides_distinct(self):
        rides, audit = merge([huawei("H1"), huawei("H2", time="10:30")],
                            [power("W1"), power("W2", time="10:30:20")], calendar())
        self.assertEqual(len(rides), 2)
        self.assertEqual({r["huawei_record_id"]: r["power_record_id"] for r in rides},
                         {"H1": "W1", "H2": "W2"})
        self.assertEqual(rides[0]["active_calories_per_min"], 5.0)
        self.assertEqual(rides[0]["calendar_group"], "menstruation_marked")

    def test_ambiguous_match_not_assigned(self):
        rides, audit = merge([huawei("H1")], [power("W1"), power("W2")], calendar())
        self.assertEqual(len(rides), 1)
        self.assertEqual([r["decision"] for r in audit], ["unresolved_ambiguous", "unresolved_ambiguous"])

    def test_missing_date_is_never_guessed(self):
        rides, audit = merge([huawei("H1")], [power("W1", day="", time="")], calendar())
        self.assertEqual(audit[0]["decision"], "unresolved_missing_datetime")
        self.assertEqual(audit[0]["candidate_huawei_record_ids"], "H1")
        self.assertEqual(rides[0]["power_record_id"], "")

    def test_aligned_end_and_repeat(self):
        h = huawei("H1", time="09:03", duration="00:57:00")
        p = power("W1", time="09:00:00")
        repeated = power("W2", time="09:00:00", duplicate="W1")
        self.assertEqual(candidate(h, p)[1], "date_aligned_end")
        rides, audit = merge([h], [p, repeated], calendar())
        self.assertEqual(len(rides), 1)
        self.assertEqual(audit[0]["decision"], "matched")
        self.assertEqual(audit[1]["decision"], "excluded_repeated_view")

    def test_zwift_date_from_activity_list(self):
        z = power("W1", day="", time="", duration="01:00:15")
        z.update(source="Zwift Companion", distance_km="25.0", elevation_gain_m="12",
                 calories_kcal="420", date_time_status="not_visible")
        activity = {"date": "2000-01-03", "distance_km": "25", "elevation_gain_m": "12",
                    "calories_kcal": "419", "duration_display": "01:00"}
        enriched = recover_zwift_dates([z], [activity])
        self.assertEqual(enriched[0]["date"], "2000-01-03")
        self.assertEqual(enriched[0]["start_time"], "")
        self.assertEqual(z["date"], "")
        rides, audit = merge([huawei("H1")], [z], calendar(), [activity])
        self.assertEqual(audit[0]["match_rule"], "zwift_date_duration")
        self.assertEqual(rides[0]["power_record_id"], "W1")
        rides, audit = merge([huawei("H1"), huawei("H2", time="11:00")], [z], calendar(), [activity])
        self.assertNotEqual(audit[0]["decision"], "matched")

    def test_phase_estimates(self):
        markers = ["menstruation_marker", "unmarked", "teal_marker", "purple_marker",
                   "unmarked", "orange_marker", "menstruation_marker"]
        cal = [{"date": f"2000-01-0{i+1}", "calendar_marker": marker,
                "menstruation_marked": str(int(marker == "menstruation_marker"))}
               for i, marker in enumerate(markers)]
        marks = marker_lookup(cal)
        self.assertEqual(marks["2000-01-02"]["calendar_phase_estimate"], "follicular_after_menses")
        self.assertEqual(marks["2000-01-04"]["ovulation_peak_marker"], 1)
        self.assertEqual(marks["2000-01-05"]["calendar_phase_estimate"], "luteal_before_pms")
        self.assertEqual(marks["2000-01-06"]["calendar_phase_estimate"], "pms")

    def test_partial_cycle_and_missing_day(self):
        marks = marker_lookup(calendar())
        self.assertEqual(marks["2000-01-01"]["calendar_cycle_day_estimate"], "")
        self.assertEqual(marks["2000-01-03"]["calendar_cycle_day_estimate"], 1)
        self.assertEqual(marks["2000-01-04"]["calendar_cycle_day_estimate"], 2)
        self.assertNotIn("2000-01-05", marks)


if __name__ == "__main__":
    unittest.main()
