"""HTML report escaping and empty-trajectory behaviour.

Trajectory text comes from recorded agent runs, so task ids and
explanations are untrusted input to the standalone HTML report. They must
be escaped, never interpolated as markup.
"""

import json
import unittest

from agent_trajectory_failure_attribution_analyzer import analyze_trajectory
from agent_trajectory_failure_attribution_analyzer.analyzer import (
    first_error_baseline,
    last_step_baseline,
)
from agent_trajectory_failure_attribution_analyzer.models import Trajectory
from agent_trajectory_failure_attribution_analyzer.report import to_html, to_json


class ReportEscapingTest(unittest.TestCase):
    def test_html_escapes_task_id(self):
        traj = Trajectory.from_dict({
            "task_id": "<script>alert(1)</script>", "goal": "g", "success": False,
            "steps": [{"index": 0, "kind": "finish"}],
        })
        html = to_html(analyze_trajectory(traj))
        self.assertNotIn("<script>alert(1)</script>", html)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", html)
        # JSON keeps the original value; escaping is an HTML concern only.
        self.assertEqual(json.loads(to_json(analyze_trajectory(traj)))["task_id"],
                         "<script>alert(1)</script>")

    def test_empty_trajectory_has_no_attribution_or_baseline(self):
        traj = Trajectory.from_dict({
            "task_id": "empty", "goal": "g", "success": False, "steps": [],
        })
        report = analyze_trajectory(traj)
        self.assertIsNone(report.attributed_step)
        self.assertEqual(report.attributions, ())
        self.assertIsNone(last_step_baseline(traj))
        self.assertIsNone(first_error_baseline(traj))
        self.assertIn("<table>", to_html(report))


if __name__ == "__main__":
    unittest.main()
