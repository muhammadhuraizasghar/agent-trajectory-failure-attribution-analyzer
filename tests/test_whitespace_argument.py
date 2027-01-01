"""A whitespace-only required argument is a missing argument.

"query": "   " passed the bad_arguments check, so the step that
actually broke the run looked clean and attribution moved downstream.
"""

import unittest

from agent_trajectory_failure_attribution_analyzer import analyze_trajectory
from agent_trajectory_failure_attribution_analyzer.models import Trajectory
from agent_trajectory_failure_attribution_analyzer.taxonomy import failure_types


class WhitespaceArgumentTest(unittest.TestCase):
    def test_whitespace_only_query_is_bad_arguments(self):
        traj = Trajectory.from_dict(
            {
                "task_id": "t",
                "success": False,
                "allowed_tools": ["search"],
                "required_tools": ["search"],
                "required_arguments": {"search": ["query"]},
                "steps": [
                    {
                        "index": 0,
                        "kind": "tool_call",
                        "tool": "search",
                        "arguments": {"query": "   "},
                    },
                    {"index": 1, "kind": "finish"},
                ],
            }
        )
        self.assertIn("bad_arguments", failure_types(traj, traj.steps[0]))
        self.assertEqual(analyze_trajectory(traj).attributed_step, 0)


if __name__ == "__main__":
    unittest.main()
