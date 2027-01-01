"""Stringified booleans must not flip a failed run to success.

bool("false") is True in Python, so "success": "false" loaded as a
successful trajectory with no attribution, and
"addressed_error": "false" suppressed ignored_error.
"""

import unittest

from agent_trajectory_failure_attribution_analyzer.models import Trajectory


class BooleanFieldsTest(unittest.TestCase):
    def test_string_success_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "success must be a boolean"):
            Trajectory.from_dict(
                {"task_id": "t", "success": "false", "steps": [{"index": 0, "kind": "finish"}]}
            )

    def test_string_addressed_error_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "addressed_error must be a boolean"):
            Trajectory.from_dict(
                {
                    "task_id": "t",
                    "success": False,
                    "steps": [{"index": 0, "kind": "finish", "addressed_error": "false"}],
                }
            )

    def test_real_booleans_still_load(self):
        traj = Trajectory.from_dict(
            {"task_id": "t", "success": False, "steps": [{"index": 0, "kind": "finish"}]}
        )
        self.assertFalse(traj.success)
        self.assertFalse(traj.steps[0].addressed_error)


if __name__ == "__main__":
    unittest.main()
