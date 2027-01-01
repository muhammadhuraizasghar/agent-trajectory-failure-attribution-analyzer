from __future__ import annotations
import math
from dataclasses import dataclass, field
from typing import Any

def _boolean(value:Any,field:str)->bool:
    """Parse a JSON boolean strictly.

    ``bool("false")`` is True, so a trace exporter that stringifies
    booleans turned a failed run into a successful one and marked
    every error as addressed. Reject anything that is not a boolean
    instead of guessing.
    """
    if not isinstance(value,bool):
        raise ValueError(f"{field} must be a boolean, got {value!r}")
    return value

@dataclass(frozen=True)
class Step:
    index:int
    kind:str  # plan|tool_call|observation|finish
    tool:str|None=None
    arguments:dict[str,Any]=field(default_factory=dict)
    observation:str=""
    error:str|None=None
    observation_age_seconds:float=0.0
    addressed_error:bool=False
    @classmethod
    def from_dict(cls,d:dict[str,Any])->"Step":
        age=float(d.get("observation_age_seconds") or 0)
        # A NaN age compares false against every budget, so a stale
        # observation recorded with a broken clock would look fresh.
        if not math.isfinite(age) or age<0:
            raise ValueError(
                f"step {d.get('index')}: observation_age_seconds must be a "
                f"finite number >= 0, got {age}")
        return cls(index=int(d["index"]),kind=str(d["kind"]),tool=d.get("tool"),
            arguments=dict(d.get("arguments") or {}),observation=str(d.get("observation") or ""),
            error=d.get("error"),observation_age_seconds=age,
            addressed_error=_boolean(d.get("addressed_error",False),"addressed_error"))
    def to_dict(self)->dict[str,Any]:
        return {"index":self.index,"kind":self.kind,"tool":self.tool,"arguments":self.arguments,
        "observation":self.observation,"error":self.error,
        "observation_age_seconds":self.observation_age_seconds,"addressed_error":self.addressed_error}

def _string_tuple(value:Any,field:str)->tuple[str,...]:
    """Parse a JSON string array, rejecting a bare string.

    ``tuple("send_email")`` is a tuple of single characters, so a trace
    that writes ``"allowed_tools": "send_email"`` instead of a list used
    to load without error and then flag every real tool as wrong_tool.
    Fail loudly at load time instead of attributing against a contract
    nobody declared.
    """
    if value is None:
        return ()
    if isinstance(value,str) or not isinstance(value,(list,tuple)):
        raise ValueError(f"{field} must be an array of strings, got {type(value).__name__}")
    if not all(isinstance(item,str) for item in value):
        raise ValueError(f"{field} must contain only strings")
    return tuple(value)

def _required_arguments(value:Any)->dict[str,tuple[str,...]]:
    if value is None:
        return {}
    if not isinstance(value,dict):
        raise ValueError(f"required_arguments must be an object, got {type(value).__name__}")
    return {str(tool):_string_tuple(args,f"required_arguments[{tool!r}]")
            for tool,args in value.items()}

@dataclass(frozen=True)
class Trajectory:
    task_id:str
    goal:str
    steps:tuple[Step,...]
    success:bool
    allowed_tools:tuple[str,...]=()
    required_tools:tuple[str,...]=()
    required_arguments:dict[str,tuple[str,...]]=field(default_factory=dict)
    max_observation_age_seconds:float=300.0
    @classmethod
    def from_dict(cls,d:dict[str,Any])->"Trajectory":
        # An explicit 0 budget means no observation may be aged at all; only
        # an absent or null value falls back to the 300-second default. Using
        # `or 300` here silently replaced a deliberate 0 with 300.
        raw_max_age=d.get("max_observation_age_seconds")
        max_age=300.0 if raw_max_age is None else float(raw_max_age)
        if not math.isfinite(max_age) or max_age<0:
            raise ValueError(f"max_observation_age_seconds must be a finite number >= 0, got {max_age}")
        steps=tuple(Step.from_dict(s) for s in d["steps"])
        # Attribution, ordering and the counterfactual correction all key
        # on step index. Two steps sharing one index would be corrected
        # together in replay and reported as a single ambiguous position.
        seen=set()
        for step in steps:
            if step.index in seen:
                raise ValueError(f"duplicate step index {step.index}: indexes must be unique")
            seen.add(step.index)
        return cls(task_id=str(d["task_id"]),goal=str(d.get("goal") or ""),
            steps=steps,success=_boolean(d["success"],"success"),
            allowed_tools=_string_tuple(d.get("allowed_tools"),"allowed_tools"),
            required_tools=_string_tuple(d.get("required_tools"),"required_tools"),
            required_arguments=_required_arguments(d.get("required_arguments")),
            max_observation_age_seconds=max_age)
    def to_dict(self)->dict[str,Any]:
        return {"task_id":self.task_id,"goal":self.goal,"success":self.success,
        "allowed_tools":list(self.allowed_tools),"required_tools":list(self.required_tools),
        "required_arguments":{k:list(v) for k,v in self.required_arguments.items()},
        "max_observation_age_seconds":self.max_observation_age_seconds,
        "steps":[s.to_dict() for s in self.steps]}

@dataclass(frozen=True)
class StepAttribution:
    step_index:int
    failure_types:tuple[str,...]
    severity:float
    counterfactual_success:bool
    score:float
    explanation:str
    def to_dict(self)->dict[str,Any]:
        return {"step_index":self.step_index,"failure_types":list(self.failure_types),
        "severity":round(self.severity,4),"counterfactual_success":self.counterfactual_success,
        "score":round(self.score,4),"explanation":self.explanation}

@dataclass(frozen=True)
class AttributionReport:
    task_id:str
    success:bool
    attributed_step:int|None
    attributions:tuple[StepAttribution,...]
    method:str="counterfactual_ablation"
    @property
    def failure_type_counts(self)->dict[str,int]:
        """How many steps carry each failure type, most frequent first.

        Pipelines triaging many trajectories need the shape of a failure at
        a glance without walking every attribution. Ties break by type name
        so the output is deterministic.
        """
        counts:dict[str,int]={}
        for a in self.attributions:
            for t in a.failure_types: counts[t]=counts.get(t,0)+1
        return dict(sorted(counts.items(),key=lambda kv:(-kv[1],kv[0])))
    def to_dict(self)->dict[str,Any]:
        return {"task_id":self.task_id,"success":self.success,"attributed_step":self.attributed_step,
        "method":self.method,"failure_type_counts":self.failure_type_counts,
        "attributions":[a.to_dict() for a in self.attributions]}
