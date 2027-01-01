"""An error addressed by an intervening step is not ignored forever.

Every tool call after the first error used to carry ignored_error,
even when the step right after the error had handled it, which
diluted attribution across the rest of the trajectory.
"""

import unittest

from agent_trajectory_failure_attribution_analyzer.models import Trajectory
from agent_trajectory_failure_attribution_analyzer.taxonomy import failure_types


def trajectory(steps):
    return Trajectory.from_dict({"task_id": "t", "success": False, "steps": steps})


class AddressedErrorTest(unittest.TestCase):
    def test_step_after_addressing_step_is_not_flagged(self):
        traj = trajectory(
            [
                {"index": 0, "kind": "observation", "error": "timeout"},
                {"index": 1, "kind": "tool_call", "tool": "search", "addressed_error": True},
                {"index": 2, "kind": "tool_call", "tool": "send_email"},
            ]
        )
        self.assertNotIn("ignored_error", failure_types(traj, traj.steps[2]))

    def test_new_unaddressed_error_is_still_flagged(self):
        traj = trajectory(
            [
                {"index": 0, "kind": "observation", "error": "timeout"},
                {"index": 1, "kind": "tool_call", "tool": "search", "addressed_error": True},
                {"index": 2, "kind": "observation", "error": "permission denied"},
                {"index": 3, "kind": "tool_call", "tool": "send_email"},
            ]
        )
        self.assertIn("ignored_error", failure_types(traj, traj.steps[3]))


if __name__ == "__main__":
    unittest.main()
