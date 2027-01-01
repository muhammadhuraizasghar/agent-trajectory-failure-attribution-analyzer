from __future__ import annotations
from .analyzer import analyze_trajectory, first_error_baseline, last_step_baseline
from .dataset import make_labeled
def evaluate(count:int=60,seed:int=42)->dict:
    """Accuracy of counterfactual attribution against the two baselines.

    ``count`` must be positive: zero or negative counts build an empty
    labeled set and used to surface as a bare ZeroDivisionError from the
    accuracy division instead of saying what was wrong with the input.
    """
    if not isinstance(count,int) or isinstance(count,bool) or count<1:
        raise ValueError(f"count must be a positive integer, got {count!r}")
    data=make_labeled(count,seed)
    def acc(fn): return sum(1 for t,label in data if fn(t)==label)/len(data)
    return {"trajectories":len(data),"seed":seed,
      "counterfactual_top1_accuracy":round(acc(lambda t:analyze_trajectory(t).attributed_step),4),
      "last_step_baseline_accuracy":round(acc(last_step_baseline),4),
      "first_error_baseline_accuracy":round(acc(first_error_baseline),4)}
