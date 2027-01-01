from __future__ import annotations
from .models import Step, Trajectory
SEVERITY={"wrong_tool":0.9,"bad_arguments":0.85,"stale_observation":0.7,"ignored_error":0.8,"premature_finish":0.95,"tool_error":0.6}
def is_missing_argument(value:object)->bool:
    """A required argument is missing only when absent, None, or empty text.

    Falsy values such as 0 and False are deliberate arguments (a limit of
    zero, a disabled flag), not omissions, and must not be flagged.
    Whitespace-only text is an omission, though: a recipient of "   "
    fails downstream exactly like an empty string.
    """
    return value is None or (isinstance(value,str) and not value.strip())
def failure_types(traj:Trajectory,step:Step)->tuple[str,...]:
    out=[]
    if step.kind=="tool_call" and traj.allowed_tools and step.tool not in traj.allowed_tools:
        out.append("wrong_tool")
    if step.kind=="tool_call" and step.tool:
        req=traj.required_arguments.get(step.tool,())
        if any(is_missing_argument(step.arguments.get(k)) for k in req): out.append("bad_arguments")
    if step.observation_age_seconds>traj.max_observation_age_seconds:
        out.append("stale_observation")
    # An error counts as ignored only if nobody addressed it before this
    # step. Checking for any earlier error flagged every later step even
    # after an intervening step had handled the failure.
    unaddressed=[s for s in traj.steps if s.index<step.index and s.error and not any(
        s.index<other.index<step.index and other.addressed_error for other in traj.steps)]
    if unaddressed and not step.addressed_error and step.kind in ("tool_call","finish"):
        out.append("ignored_error")
    if step.kind=="finish":
        used={s.tool for s in traj.steps if s.index<step.index and s.kind=="tool_call"}
        if any(r not in used for r in traj.required_tools): out.append("premature_finish")
    if step.error: out.append("tool_error")
    return tuple(dict.fromkeys(out))
def severity(types:tuple[str,...])->float:
    return max((SEVERITY.get(t,0.5) for t in types),default=0.0)
