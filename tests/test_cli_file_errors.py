"""File errors are one-line exit-2 errors, not tracebacks.

Passing a directory as the trajectory file, or as --out, raised
IsADirectoryError out of main(); non-UTF-8 input raised
UnicodeDecodeError the same way.
"""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from agent_trajectory_failure_attribution_analyzer.cli import main


class CliFileErrorsTest(unittest.TestCase):
    def test_directory_as_input_returns_2(self):
        self.assertEqual(main(["analyze", "examples"]), 2)

    def test_directory_as_out_returns_2(self):
        self.assertEqual(
            main(["analyze", "examples/failed-trajectory.json", "--out", "examples"]), 2
        )

    def test_non_utf8_input_returns_2(self):
        with TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.json"
            bad.write_bytes(b"\xff\xfe{}")
            self.assertEqual(main(["analyze", str(bad)]), 2)


if __name__ == "__main__":
    unittest.main()
