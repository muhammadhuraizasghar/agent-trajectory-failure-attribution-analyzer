"""Observation-age budget parsing: an explicit 0 must be respected.

A zero budget means the agent may only act on fresh observations. It used
to be silently replaced with the 300-second default, so stale observations
in a zero-budget trajectory were never flagged.
"""

import unittest

from agent_trajectory_failure_attribution_analyzer import analyze_trajectory
from agent_trajectory_failure_attribution_analyzer.models import Trajectory
from agent_trajectory_failure_attribution_analyzer.taxonomy import failure_types


def trajectory_with(max_age_marker, observation_age):
    data = {
        "task_id": "age",
        "goal": "act on a fresh price",
        "success": False,
        "steps": [
            {"index": 0, "kind": "observation", "observation": "price",
             "observation_age_seconds": observation_age},
            {"index": 1, "kind": "finish"},
        ],
    }
    if max_age_marker is not ...:
        data["max_observation_age_seconds"] = max_age_marker
    return Trajectory.from_dict(data)


class ObservationAgeBudgetTest(unittest.TestCase):
    def test_explicit_zero_budget_flags_any_aged_observation(self):
        traj = trajectory_with(0, 1)
        self.assertEqual(traj.max_observation_age_seconds, 0.0)
        self.assertIn("stale_observation", failure_types(traj, traj.steps[0]))
        self.assertEqual(analyze_trajectory(traj).attributed_step, 0)

    def test_absent_budget_keeps_default_and_fresh_observation_is_clean(self):
        traj = trajectory_with(..., 60)
        self.assertEqual(traj.max_observation_age_seconds, 300.0)
        self.assertNotIn("stale_observation", failure_types(traj, traj.steps[0]))

    def test_negative_budget_is_rejected(self):
        with self.assertRaises(ValueError):
            trajectory_with(-5, 0)


if __name__ == "__main__":
    unittest.main()
