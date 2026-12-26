import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from regression_analysis import common_support, fit_ols, holm
from eda import GROUPS, POWER, SOURCES


class RegressionTests(unittest.TestCase):
    def test_simple_ols_matches_scipy(self):
        z = np.arange(8, dtype=float)
        y = np.array([10, 13, 13, 17, 19, 23, 24, 24], dtype=float)
        x = np.column_stack([np.ones(len(z)), z])
        fit = fit_ols(x, y)
        expected = stats.linregress(z, y)
        np.testing.assert_allclose(fit["beta"], [expected.intercept, expected.slope])
        self.assertAlmostEqual(np.sqrt(fit["covariance"][1, 1]), expected.stderr)
        self.assertAlmostEqual(fit["r2"], expected.rvalue**2)

    def test_hc3_matches_sandwich_formula(self):
        x = np.column_stack([np.ones(8), np.arange(8), [0, 1, 0, 0, 1, 1, 0, 1]])
        y = np.array([5, 7, 6, 9, 11, 13, 12, 16], dtype=float)
        fit = fit_ols(x, y)
        a = np.linalg.inv(x.T @ x)
        h = np.diag(x @ a @ x.T)
        e = y - x @ (a @ x.T @ y)
        expected = a @ x.T @ np.diag((e / (1 - h))**2) @ x @ a
        np.testing.assert_allclose(fit["hc3"], expected)

    def test_holm_original_order_and_monotonicity(self):
        np.testing.assert_allclose(holm([.08, .01, .03, .9]), [.16, .04, .09, .9])
        np.testing.assert_allclose(holm([.02, .02, .6]), [.06, .06, .6])
        with self.assertRaises(ValueError):
            holm([.2, np.nan])

    def test_source_specific_intersection(self):
        data = pd.DataFrame({"power_source": [SOURCES[0]]*6 + [SOURCES[1]]*4,
                             "calendar_group": [GROUPS[0]]*3 + [GROUPS[1]]*3 + GROUPS*2,
                             POWER: [100, 120, 140, 110, 130, 150, 80, 150, 90, 160]})
        subset, summary = common_support(data)
        self.assertEqual(subset[POWER].tolist(), [120, 140, 110, 130])
        self.assertEqual(summary.marked_n.tolist(), [2, 0])
        self.assertEqual(summary.other_n.tolist(), [2, 0])

    def test_rank_deficient_fails(self):
        with self.assertRaises(ValueError):
            fit_ols(np.ones((8, 2)), np.arange(8))


if __name__ == "__main__":
    unittest.main()
