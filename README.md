# Agent Trajectory Failure Attribution Analyzer

Attribute multi-step LLM agent failures to the step that caused them, using counterfactual replay and step-level scoring.

When an agent task fails after twenty steps, the last step is usually where the failure became visible, not where it started. This tool replays a recorded trajectory offline, corrects one step at a time, and ranks steps by whether that single correction flips the replay to success. The result is a short, evidence-backed answer to the question every agent team asks after a failed run: which step actually caused this?

## Demo

```bash
pip install -e .
trajectory-attribution analyze examples/failed-trajectory.json
```

The example trajectory searches for a refund policy, then calls `send_email` with an empty recipient. The analyzer attributes the failure to step 3 (`bad_arguments`), not to the validation error at step 4 or the finish step, because correcting only step 3 flips the counterfactual replay to success.

```json
{
  "task_id": "demo-1",
  "attributed_step": 3,
  "method": "counterfactual_ablation"
}
```

## Evaluation

```bash
trajectory-attribution evaluate --count 60 --seed 42
```

On 60 seeded labeled trajectories with one injected causal fault each (wrong tool, bad arguments, stale observation, ignored error, premature finish) plus downstream symptom steps:

| Method | Top-1 attribution accuracy |
|---|---:|
| Counterfactual ablation (this project) | 1.00 |
| Last-step baseline | 0.20 |
| First-error baseline | 0.20 |

This is a synthetic labeled set, so the number shows the method separates causal steps from symptoms under controlled faults. It is not a claim about accuracy on production traces, which need a real replay environment per tool.

## How it works

1. **Typed trajectory format.** Steps are `plan`, `tool_call`, `observation`, or `finish`, with tool name, arguments, observation text, error, and observation age. The trajectory declares allowed tools, required tools, and required arguments per tool.
2. **Failure taxonomy.** Each step is checked for `wrong_tool`, `bad_arguments`, `stale_observation`, `ignored_error`, `premature_finish`, and `tool_error`, each with a severity weight.
3. **Counterfactual ablation.** For every step, an oracle correction is applied to that step only (right tool, filled arguments, fresh observation, addressed error, no premature finish) and the trajectory is replayed through a deterministic offline simulator.
4. **Step-level scoring.** A step scores highest when correcting it alone flips the replay from failure to success. Earlier causal steps outrank downstream symptoms of equal severity.
5. **Reports.** JSON for pipelines, standalone HTML for sharing with a team.

## Usage

```bash
# Analyze one trajectory
trajectory-attribution analyze trajectory.json
trajectory-attribution analyze trajectory.json --format html --out report.html

# Built-in demo and evaluation
trajectory-attribution demo
trajectory-attribution evaluate --count 200 --seed 7

# Docker
docker build -t trajectory-attribution .
docker run --rm trajectory-attribution demo
```

As a library:

```python
from agent_trajectory_failure_attribution_analyzer import Trajectory, analyze_trajectory

report = analyze_trajectory(Trajectory.from_dict(data))
print(report.attributed_step)
```

## Project layout

```text
src/agent_trajectory_failure_attribution_analyzer/
  models.py     typed Step, Trajectory, and report dataclasses
  taxonomy.py   failure types and severity weights
  analyzer.py   counterfactual correction, replay, scoring, baselines
  dataset.py    seeded labeled trajectories with injected faults
  evaluate.py   top-1 accuracy against last-step and first-error baselines
  report.py     JSON and HTML report rendering
  cli.py        analyze, evaluate, and demo commands
examples/       failed trajectories you can run immediately (bad arguments,
                stale observation, ignored error)
tests/          pytest suite covering attribution, evaluation, reports, CLI
docs/           input-format reference and project PDF
```

## Design decisions

- **Offline and deterministic.** No model calls, no network. The same trajectory always produces the same attribution, which makes it usable as a CI gate on recorded agent runs.
- **Correction, not blame by proximity.** Symptom steps (tool errors, final checks) cannot earn flip credit on their own, so the ranking points at the step a developer should fix.
- **Honest limits.** The simulator checks declared contracts (allowed and required tools, required arguments, observation freshness, error handling). It cannot judge whether a tool result was semantically wrong; that needs a domain replay environment, which is the natural next step.

## Interpreting a report

Each attribution carries the failure types found at that step, a severity,
whether correcting only that step flips the replay to success, and a score.
Read it in that order: a step whose correction flips the replay is the
causal candidate, severity separates competing candidates, and the score
only breaks remaining ties in favour of earlier steps. The report-level
`failure_type_counts` summarises how many steps carry each failure type,
which is the quickest triage signal when scanning many trajectories.

## Troubleshooting

- **`attributed_step` is `null` on a failed run.** No step produced a
  failure signal under the declared contract. Check that `allowed_tools`,
  `required_tools`, and `required_arguments` describe the tools the agent
  actually had; an undeclared contract cannot be violated. See
  [docs/input-format.md](docs/input-format.md).
- **A stale observation is never flagged.** `observation_age_seconds` must
  be recorded at export time and exceed `max_observation_age_seconds`
  (default 300; an explicit `0` means only fresh observations are allowed).
  The analyzer cannot infer age from observation text.
- **Every step after an error is flagged `ignored_error`.** Set
  `addressed_error: true` on the step that responds to the error, such as a
  retry or a fallback call. Later steps are then clear until a new error
  goes unaddressed. Steps that genuinely plough on should stay unmarked;
  that is the failure this type exists to catch.
- **Boolean fields are rejected at load time.** `success` and
  `addressed_error` must be JSON booleans. Exporters that stringify them
  (`"false"`) fail loudly instead of silently flipping a failed run to
  success, so fix the exporter rather than the trajectory.
- **The attributed step is a symptom, not the cause.** Symptom steps such
  as `tool_error` observations cannot earn flip credit on their own, so if
  one ranks first, the causal step probably has no declared contract to
  violate. Tighten the declarations before trusting the ranking.
- **Try the bundled shapes first.** `examples/failed-trajectory.json`
  attributes step 3 (`bad_arguments`),
  `examples/stale-observation-trajectory.json` attributes step 2
  (`stale_observation`), and `examples/ignored-error-trajectory.json`
  attributes step 3 (`ignored_error`): the search timed out at step 2, and
  the agent emailed the user anyway instead of addressing the error.

## Tests

```bash
pip install -e ".[dev]"
pytest -q
```

## License

PolyForm Noncommercial License 1.0.0 with Required Notice. Free for local, personal, research, educational, and other non-commercial use. Commercial use is forbidden without prior written permission. See [LICENSE](LICENSE).
