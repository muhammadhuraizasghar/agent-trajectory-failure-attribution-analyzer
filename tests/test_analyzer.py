import json
from pathlib import Path
from agent_trajectory_failure_attribution_analyzer import analyze_trajectory
from agent_trajectory_failure_attribution_analyzer.dataset import make_labeled
from agent_trajectory_failure_attribution_analyzer.evaluate import evaluate
from agent_trajectory_failure_attribution_analyzer.models import Trajectory
from agent_trajectory_failure_attribution_analyzer.report import to_html, to_json
from agent_trajectory_failure_attribution_analyzer.cli import main

def test_example_attributes_bad_arguments():
    data=json.loads(Path("examples/failed-trajectory.json").read_text())
    r=analyze_trajectory(Trajectory.from_dict(data))
    assert r.attributed_step==3
    assert "bad_arguments" in r.attributions[0].failure_types

def test_success_has_no_attribution():
    traj,_=make_labeled(1)[0]
    from dataclasses import replace
    assert analyze_trajectory(replace(traj,success=True)).attributed_step is None

def test_each_fault_type_attributed():
    for traj,label in make_labeled(25,7):
        assert analyze_trajectory(traj).attributed_step==label

def test_evaluation_beats_baselines():
    r=evaluate(60,42)
    assert r["counterfactual_top1_accuracy"]>=0.95
    assert r["counterfactual_top1_accuracy"]>r["last_step_baseline_accuracy"]
    assert r["counterfactual_top1_accuracy"]>r["first_error_baseline_accuracy"]

def test_reports():
    traj,_=make_labeled(1)[0]; r=analyze_trajectory(traj)
    assert json.loads(to_json(r))["task_id"]==traj.task_id
    assert "<table>" in to_html(r)

def test_cli_evaluate(capsys):
    assert main(["evaluate","--count","10"])==0
    assert "counterfactual_top1_accuracy" in capsys.readouterr().out

def test_cli_analyze(capsys):
    assert main(["analyze","examples/failed-trajectory.json"])==0
    assert json.loads(capsys.readouterr().out)["attributed_step"]==3

def test_round_trip():
    traj,_=make_labeled(1)[0]
    assert Trajectory.from_dict(traj.to_dict()).to_dict()==traj.to_dict()
