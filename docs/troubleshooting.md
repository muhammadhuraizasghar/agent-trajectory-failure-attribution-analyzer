# Troubleshooting

## The attributed cause looks like a symptom, not the root cause

Attribution should point to the earliest step where the trajectory diverged from a viable path, not the step where the failure became visible. If a report blames the final step, check whether an earlier tool result was misread or an assumption went stale; the final step often only exposes damage done earlier.

## Two runs of the same task get different attributions

Compare the trajectories step by step before comparing labels. Different tool results, ordering, or retries legitimately change the cause. If the trajectories are identical but labels differ, record the analyzer version and settings with each report so the change can be traced to a rule or model update.

## A failure is attributed to a tool that actually succeeded

Check whether the tool result was truncated, summarized, or delivered after the next decision. A successful call whose output never reached the planner in usable form is a context/handoff failure, not a tool failure, and the fix is different.

## What to include in a bug report

The full trajectory with secrets redacted, the expected attribution and why, the analyzer version, and the smallest task that reproduces the misattribution.
