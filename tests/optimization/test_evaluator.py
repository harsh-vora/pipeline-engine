from __future__ import annotations

import unittest

from services.ml.app.optimization.deployment import recommend_promotion
from services.ml.app.optimization.evaluator import evaluate_candidate


class OptimizationTests(unittest.TestCase):
    def test_candidate_can_be_approved(self) -> None:
        result = evaluate_candidate(
            baseline_errors=[0.6, 0.4, 0.5],
            candidate_errors=[0.2, 0.1, 0.2],
            baseline_correlations={"score": 0.2},
            candidate_correlations={"score": 0.5},
        )
        self.assertTrue(result.approved)
        decision = recommend_promotion(result)
        self.assertTrue(decision.promote)


if __name__ == "__main__":
    unittest.main()
