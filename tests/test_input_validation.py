"""Malformed trajectory contracts must fail at load time.

A bare string where a string array belongs used to be split into single
characters by tuple(...), so "allowed_tools": "send_email" loaded fine and
then flagged the real send_email call as wrong_tool. The loader now rejects
that shape instead of attributing against a contract nobody declared.
"""

import unittest

from agent_trajectory_failure_attribution_analyzer.models import Trajectory


def base(**overrides):
    data = {
        "task_id": "validation",
        "goal": "email the user",
        "success": False,
        "steps": [
            {"index": 0, "kind": "tool_call", "tool": "send_email",
             "arguments": {"to": "user@example.com"}},
            {"index": 1, "kind": "finish"},
        ],
    }
    data.update(overrides)
    return data


class StringArrayFields(unittest.TestCase):
    def test_bare_string_allowed_tools_rejected(self):
        with self.assertRaisesRegex(ValueError, "allowed_tools"):
            Trajectory.from_dict(base(allowed_tools="send_email"))

    def test_bare_string_required_tools_rejected(self):
        with self.assertRaisesRegex(ValueError, "required_tools"):
            Trajectory.from_dict(base(required_tools="send_email"))

    def test_bare_string_required_arguments_value_rejected(self):
        with self.assertRaisesRegex(ValueError, "required_arguments"):
            Trajectory.from_dict(base(required_arguments={"send_email": "to"}))

    def test_non_string_entries_rejected(self):
        with self.assertRaisesRegex(ValueError, "allowed_tools"):
            Trajectory.from_dict(base(allowed_tools=["send_email", 42]))

    def test_proper_arrays_still_load(self):
        traj = Trajectory.from_dict(base(
            allowed_tools=["send_email"],
            required_tools=["send_email"],
            required_arguments={"send_email": ["to"]},
        ))
        self.assertEqual(traj.allowed_tools, ("send_email",))
        self.assertEqual(traj.required_arguments, {"send_email": ("to",)})

    def test_omitted_fields_default_empty(self):
        traj = Trajectory.from_dict(base())
        self.assertEqual(traj.allowed_tools, ())
        self.assertEqual(traj.required_arguments, {})


if __name__ == "__main__":
    unittest.main()
