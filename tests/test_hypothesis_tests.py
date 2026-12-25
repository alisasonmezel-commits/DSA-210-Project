import sys
import unittest
from pathlib import Path
import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from hypothesis_tests import welch


class WelchTests(unittest.TestCase):
    def test_welch_matches_scipy(self):
        a = [10, 12, 11, 8, 14, 12]
        b = [7, 13, 9, 10, 8, 11, 15]
        row = welch(a, b)
        reference = stats.ttest_ind(a, b, equal_var=False)
        interval = reference.confidence_interval()
        self.assertAlmostEqual(row["t_stat"], reference.statistic)
        self.assertAlmostEqual(row["p_value"], reference.pvalue)
        self.assertAlmostEqual(row["ci95_low"], interval.low)
        self.assertAlmostEqual(row["ci95_high"], interval.high)
        self.assertEqual(row["status"], "tested_exploratory")
        self.assertGreater(row["hedges_g"], 0)

    def test_sparse_group_is_descriptive(self):
        result = welch([1, 2, 3], [4, 5, 6, 7, 8, 9])
        self.assertEqual(result["status"], "descriptive_only")
        self.assertTrue(np.isnan(result["p_value"]))
        self.assertAlmostEqual(result["mean_difference"], -4.5)

    def test_reverse_groups_changes_sign(self):
        a, b = [3, 4, 5, 6, 7], [1, 2, 4, 5, 8]
        x, y = welch(a, b), welch(b, a)
        self.assertAlmostEqual(x["p_value"], y["p_value"])
        self.assertAlmostEqual(x["hedges_g"], -y["hedges_g"])


if __name__ == "__main__":
    unittest.main()
