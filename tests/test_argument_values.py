"""Required-argument checks must accept falsy but real values.

A limit of 0 or a flag of False is a deliberate argument, not a missing
one. Only an absent key, None, or an empty string counts as bad_arguments.
"""

import unittest

from agent_trajectory_failure_attribution_analyzer import analyze_trajectory
from agent_trajectory_failure_attribution_analyzer.models import Trajectory
from agent_trajectory_failure_attribution_analyzer.taxonomy import failure_types


def trajectory_with(arguments):
    return Trajectory.from_dict(
        {
            "task_id": "args",
            "goal": "search with explicit options",
            "success": False,
            "allowed_tools": ["search"],
            "required_tools": ["search"],
            "required_arguments": {"search": ["limit", "verbose", "query"]},
            "steps": [
                {"index": 0, "kind": "tool_call", "tool": "search", "arguments": arguments},
                {"index": 1, "kind": "finish"},
            ],
        }
    )


class RequiredArgumentValuesTest(unittest.TestCase):
    def test_zero_and_false_are_valid_arguments(self):
        traj = trajectory_with({"limit": 0, "verbose": False, "query": "refund policy"})
        self.assertNotIn("bad_arguments", failure_types(traj, traj.steps[0]))
        self.assertIsNone(analyze_trajectory(traj).attributed_step)

    def test_empty_string_and_missing_key_are_still_bad_arguments(self):
        for arguments in (
            {"limit": 5, "verbose": True, "query": ""},
            {"limit": 5, "verbose": True},
            {"limit": None, "verbose": True, "query": "refund policy"},
        ):
            traj = trajectory_with(arguments)
            self.assertIn("bad_arguments", failure_types(traj, traj.steps[0]))
            self.assertEqual(analyze_trajectory(traj).attributed_step, 0)


if __name__ == "__main__":
    unittest.main()
