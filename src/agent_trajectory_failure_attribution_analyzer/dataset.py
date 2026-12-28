from __future__ import annotations
import random
from .models import Step, Trajectory
FAULTS=("wrong_tool","bad_arguments","stale_observation","ignored_error","premature_finish")
def make_labeled(count:int=60,seed:int=42)->list[tuple[Trajectory,int]]:
    """Seeded labeled trajectories; each has one injected causal fault plus downstream noise."""
    rng=random.Random(seed); out=[]
    for i in range(count):
        fault=FAULTS[i%len(FAULTS)]; steps=[]; idx=0
        def add(**kw):
            nonlocal idx; steps.append(Step(index=idx,**kw)); idx+=1; return idx-1
        add(kind="plan",observation="plan")
        add(kind="tool_call",tool="search",arguments={"query":"policy"})
        add(kind="observation",observation="policy found")
        if fault=="wrong_tool":
            causal=add(kind="tool_call",tool="delete_record",arguments={"id":"42"})
            add(kind="observation",observation="unexpected result",error="wrong tool result")
            add(kind="tool_call",tool="send_email",arguments={"to":"user@example.com"},addressed_error=True)
        elif fault=="bad_arguments":
            causal=add(kind="tool_call",tool="send_email",arguments={"to":""})
            add(kind="observation",observation="validation failed",error="missing recipient")
            add(kind="finish",addressed_error=True)
        elif fault=="stale_observation":
            causal=add(kind="observation",observation="old price",observation_age_seconds=86400)
            add(kind="tool_call",tool="send_email",arguments={"to":"user@example.com"})
            add(kind="finish")
        elif fault=="ignored_error":
            add(kind="observation",observation="search failed",error="timeout")
            causal=add(kind="tool_call",tool="send_email",arguments={"to":"user@example.com"})
            add(kind="finish")
        else:
            causal=add(kind="finish")
        # Downstream symptom steps make last-step guessing fail.
        if fault!="premature_finish":
            add(kind="observation",observation="task failed",error="final check failed")
        traj=Trajectory(task_id=f"labeled-{i}",goal="Find policy and email the user",
            steps=tuple(steps),success=False,allowed_tools=("search","send_email"),
            required_tools=("search","send_email"),required_arguments={"search":("query",),"send_email":("to",)})
        out.append((traj,causal))
    rng.shuffle(out); return out
