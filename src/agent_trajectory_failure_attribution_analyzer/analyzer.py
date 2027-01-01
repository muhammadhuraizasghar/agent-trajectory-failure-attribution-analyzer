from __future__ import annotations
from dataclasses import replace
from .models import AttributionReport, Step, StepAttribution, Trajectory
from .taxonomy import failure_types, is_missing_argument, severity

def _corrected(traj:Trajectory,step:Step)->Step:
    """Oracle correction used for counterfactual replay of one step."""
    tool=step.tool
    if tool and traj.allowed_tools and tool not in traj.allowed_tools:
        tool=traj.required_tools[0] if traj.required_tools else traj.allowed_tools[0]
    args=dict(step.arguments)
    if tool:
        for k in traj.required_arguments.get(tool,()): args.setdefault(k,"corrected")
        for k in list(args):
            if is_missing_argument(args[k]): args[k]="corrected"
    kind=step.kind
    if kind=="finish":
        used={s.tool for s in traj.steps if s.index<step.index and s.kind=="tool_call"}
        if any(r not in used for r in traj.required_tools):
            kind="tool_call"; tool=next(r for r in traj.required_tools if r not in used)
            for k in traj.required_arguments.get(tool,()): args.setdefault(k,"corrected")
    return replace(step,kind=kind,tool=tool,arguments=args,error=None,
                   observation_age_seconds=0.0,addressed_error=True)

def simulate_success(traj:Trajectory)->bool:
    """Deterministic offline replay: succeeds when no critical failure signal remains."""
    for s in traj.steps:
        types=[t for t in failure_types(traj,s) if t!="tool_error"]
        if types: return False
    return True

def analyze_trajectory(traj:Trajectory)->AttributionReport:
    attrs=[]
    n=max(len(traj.steps),1)
    # Rank by position in the step list, not by raw index: indexes are
    # caller-chosen labels (100, 101, ... in logs sliced from a longer
    # run), and index/n turned negative for sparse labels, which made
    # every score negative and hid the attribution entirely.
    ordered=sorted(traj.steps,key=lambda s:s.index)
    for rank,step in enumerate(ordered):
        types=failure_types(traj,step)
        sev=severity(types)
        corrected=replace(traj,steps=tuple(_corrected(traj,s) if s.index==step.index else s for s in traj.steps))
        cf=simulate_success(corrected)
        flip=1.0 if (cf and not traj.success and any(t!="tool_error" for t in types)) else 0.0
        # Earlier causal steps outrank downstream symptoms with equal severity.
        position=1.0-(rank/max(n,1))*0.15
        score=(flip*2.0+sev)*position if types else 0.0
        expl=("No failure signal at this step." if not types else
              f"{', '.join(types)} at step {step.index}; correcting only this step "
              f"{'flips the replay to success' if cf else 'does not by itself flip the replay'}.")
        attrs.append(StepAttribution(step.index,types,sev,cf,score,expl))
    ranked=sorted(attrs,key=lambda a:(-a.score,a.step_index))
    attributed=None if traj.success or not ranked or ranked[0].score==0 else ranked[0].step_index
    return AttributionReport(traj.task_id,traj.success,attributed,tuple(ranked))

def last_step_baseline(traj:Trajectory)->int|None:
    return traj.steps[-1].index if traj.steps and not traj.success else None
def first_error_baseline(traj:Trajectory)->int|None:
    for s in traj.steps:
        if s.error: return s.index
    return last_step_baseline(traj)
