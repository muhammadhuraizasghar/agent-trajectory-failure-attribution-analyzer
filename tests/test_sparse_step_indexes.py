"""Sparse step indexes must still attribute the causal step.

Logs sliced from a longer run keep their original indexes (100, 101).
Scoring used index/step_count as the position weight, which went
negative for such labels, so a failed trajectory reported no
attributed step at all.
"""

import unittest

from agent_trajectory_failure_attribution_analyzer import analyze_trajectory
from agent_trajectory_failure_attribution_analyzer.models import Trajectory


class SparseStepIndexesTest(unittest.TestCase):
    def test_sparse_indexes_attribute_bad_arguments(self):
        traj = Trajectory.from_dict(
            {
                "task_id": "sliced",
                "success": False,
                "allowed_tools": ["search"],
                "required_tools": ["search"],
                "required_arguments": {"search": ["query"]},
                "steps": [
                    {"index": 100, "kind": "tool_call", "tool": "search", "arguments": {}},
                    {"index": 101, "kind": "finish"},
                ],
            }
        )
        report = analyze_trajectory(traj)
        self.assertEqual(report.attributed_step, 100)
        self.assertTrue(all(a.score >= 0 for a in report.attributions))


if __name__ == "__main__":
    unittest.main()
