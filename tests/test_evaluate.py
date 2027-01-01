"""Evaluation entry point: input validation and reported shape."""

import unittest

from agent_trajectory_failure_attribution_analyzer.evaluate import evaluate


class EvaluateCount(unittest.TestCase):
    def test_zero_count_rejected_with_clear_message(self):
        with self.assertRaisesRegex(ValueError, "count must be a positive integer"):
            evaluate(0)

    def test_negative_count_rejected(self):
        with self.assertRaisesRegex(ValueError, "count must be a positive integer"):
            evaluate(-10)

    def test_non_integer_count_rejected(self):
        with self.assertRaisesRegex(ValueError, "count must be a positive integer"):
            evaluate(2.5)

    def test_small_run_reports_all_accuracies(self):
        result = evaluate(10, seed=7)
        self.assertEqual(result["trajectories"], 10)
        self.assertEqual(result["seed"], 7)
        for key in (
            "counterfactual_top1_accuracy",
            "last_step_baseline_accuracy",
            "first_error_baseline_accuracy",
        ):
            self.assertGreaterEqual(result[key], 0.0)
            self.assertLessEqual(result[key], 1.0)

    def test_same_seed_is_deterministic(self):
        self.assertEqual(evaluate(20, seed=42), evaluate(20, seed=42))


if __name__ == "__main__":
    unittest.main()
