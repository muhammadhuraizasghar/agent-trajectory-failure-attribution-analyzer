"""CLI failure behaviour: readable one-line errors, exit code 2.

Bad input used to surface as a Python traceback (missing file, invalid
JSON, malformed trajectory), which gives pipelines nothing stable to
branch on and buries the actual problem under stack frames.
"""

import json

from agent_trajectory_failure_attribution_analyzer.cli import main


def test_missing_file_returns_2(capsys):
    assert main(["analyze", "does-not-exist.json"]) == 2
    assert "no such file" in capsys.readouterr().err


def test_invalid_json_returns_2(tmp_path, capsys):
    bad = tmp_path / "bad.json"
    bad.write_text("{not json")
    assert main(["analyze", str(bad)]) == 2
    assert "not valid JSON" in capsys.readouterr().err


def test_malformed_trajectory_returns_2(tmp_path, capsys):
    bad = tmp_path / "traj.json"
    bad.write_text(json.dumps({
        "task_id": "t", "success": False, "allowed_tools": "send_email",
        "steps": [{"index": 0, "kind": "finish"}],
    }))
    assert main(["analyze", str(bad)]) == 2
    assert "allowed_tools" in capsys.readouterr().err


def test_evaluate_zero_count_returns_2(capsys):
    assert main(["evaluate", "--count", "0"]) == 2
    assert "count must be a positive integer" in capsys.readouterr().err


def test_valid_example_still_analyzes(capsys):
    assert main(["analyze", "examples/failed-trajectory.json"]) == 0
    assert json.loads(capsys.readouterr().out)["attributed_step"] == 3
