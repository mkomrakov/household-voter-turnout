"""Check that demeaning reproduces OLS with explicit block indicators."""

import unittest

import numpy as np
import pandas as pd
import statsmodels.api as sm

from scripts.analyze import blocked_ols


class BlockedOlsTest(unittest.TestCase):
    def test_coefficient_and_covariance_match_explicit_indicators(self):
        sample = pd.DataFrame({
            "block_id": [1] * 4 + [2] * 5 + [3] * 4,
            "neighbors": [0, 0, 1, 1, 0, 0, 0, 1, 1, 0, 1, 1, 1],
            "both_voted_2006": [0, 0, 0, 1, 0, 1, 1, 1, 1, 0, 0, 0, 1],
        })
        block_indicators = pd.get_dummies(sample["block_id"], prefix="block", dtype=float)
        design = pd.concat([sample[["neighbors"]], block_indicators], axis=1)
        fitted = sm.OLS(sample["both_voted_2006"], design).fit()
        clustered = fitted.get_robustcov_results(cov_type="cluster", groups=sample["block_id"])

        actual = blocked_ols(sample, "both_voted_2006", "Test")
        np.testing.assert_allclose(actual["effect_pp"], 100 * fitted.params["neighbors"])
        np.testing.assert_allclose(actual["classical_se_pp"], 100 * fitted.bse["neighbors"])
        np.testing.assert_allclose(actual["se_pp"], 100 * clustered.bse[0])
        self.assertEqual(actual["df"], 2)


if __name__ == "__main__":
    unittest.main()
