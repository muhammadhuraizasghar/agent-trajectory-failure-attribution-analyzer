"""Report-level failure-type counts for pipeline triage."""

import json
import unittest
from pathlib import Path

from agent_trajectory_failure_attribution_analyzer import analyze_trajectory
from agent_trajectory_failure_attribution_analyzer.models import Trajectory
from agent_trajectory_failure_attribution_analyzer.report import to_json


class FailureTypeCountsTest(unittest.TestCase):
    def test_counts_cover_each_flagged_step_once_per_type(self):
        data = json.loads(Path("examples/failed-trajectory.json").read_text())
        report = analyze_trajectory(Trajectory.from_dict(data))
        counts = report.failure_type_counts
        # Step 3 has bad arguments, step 4 carries the validation error.
        self.assertEqual(counts.get("bad_arguments"), 1)
        self.assertEqual(counts.get("tool_error"), 1)
        self.assertEqual(json.loads(to_json(report))["failure_type_counts"], counts)

    def test_counts_are_ordered_by_frequency_then_name(self):
        traj = Trajectory.from_dict({
            "task_id": "multi", "goal": "g", "success": False,
            "allowed_tools": ["search"], "required_tools": ["search"],
            "required_arguments": {"search": ["query"]},
            "steps": [
                {"index": 0, "kind": "tool_call", "tool": "search", "arguments": {}},
                {"index": 1, "kind": "observation", "observation": "old",
                 "observation_age_seconds": 9999},
                {"index": 2, "kind": "observation", "observation": "older",
                 "observation_age_seconds": 9999},
                {"index": 3, "kind": "finish", "addressed_error": True},
            ],
        })
        counts = analyze_trajectory(traj).failure_type_counts
        self.assertEqual(list(counts.items()),
                         [("stale_observation", 2), ("bad_arguments", 1)])

    def test_clean_trajectory_has_empty_counts(self):
        traj = Trajectory.from_dict({
            "task_id": "ok", "goal": "g", "success": True,
            "steps": [{"index": 0, "kind": "finish"}],
        })
        self.assertEqual(analyze_trajectory(traj).failure_type_counts, {})


if __name__ == "__main__":
    unittest.main()
