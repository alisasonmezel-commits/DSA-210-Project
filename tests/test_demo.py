import sys
import unittest
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from calorie_sensitivity import run
from prepare_data import merge
from run_demo import make_records


class DemoTests(unittest.TestCase):
    def test_fictional_records_are_reproducible(self):
        records = make_records()
        self.assertEqual(records, make_records())
        huawei, power, calendar, _ = records
        self.assertEqual(len(huawei), 84)
        self.assertTrue(all(row["record_id"].startswith("DEMO_") for row in huawei + power))
        self.assertTrue(all(row["date"].startswith("2000-") for row in calendar))

    def test_merge_and_calorie_models(self):
        records = make_records()
        rides, audit = merge(*records)
        self.assertEqual(len(rides), 84)
        self.assertEqual(len(audit), 84)
        self.assertTrue(all(row["huawei_record_id"] and row["power_record_id"] for row in rides))
        result = run(pd.DataFrame(rides))
        self.assertEqual(len(result), 7)
        self.assertEqual(result.iloc[0]["n"], 84)
        self.assertTrue(result["raw_p"].between(0, 1).all())
        self.assertTrue((result["ci95_low"] <= result["difference_kcal_min"]).all())
        self.assertTrue((result["difference_kcal_min"] <= result["ci95_high"]).all())


if __name__ == "__main__":
    unittest.main()
