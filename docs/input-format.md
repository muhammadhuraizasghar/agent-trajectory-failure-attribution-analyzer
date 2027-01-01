# Trajectory Input Format

The `analyze` command reads one JSON object describing a recorded agent run.
This page is the field reference; `examples/failed-trajectory.json` is a
complete minimal example, and `examples/stale-observation-trajectory.json`
shows the observation-age fields in use.

## Top-level fields

| Field | Type | Required | Meaning |
|---|---|---|---|
| `task_id` | string | yes | Identifier copied into the report. |
| `goal` | string | no | What the agent was asked to do. Recorded for context; scoring does not read it. |
| `success` | boolean | yes | Whether the run actually succeeded. A successful trajectory gets no attributed step. |
| `allowed_tools` | string array | no | Tools the agent was permitted to call. A `tool_call` naming anything else is flagged `wrong_tool`. When omitted, no tool is treated as wrong. |
| `required_tools` | string array | no | Tools that must be called before `finish`. Finishing without one is flagged `premature_finish`. |
| `required_arguments` | object | no | Map of tool name to argument names that must be present and non-empty on every call to that tool. A missing, `null`, or empty-string value is flagged `bad_arguments`; `0` and `false` are valid values. |
| `max_observation_age_seconds` | number | no | Freshness budget for observations, default 300. An older observation is flagged `stale_observation`. |
| `steps` | array | yes | The recorded steps, in execution order. |

## Step fields

| Field | Type | Required | Meaning |
|---|---|---|---|
| `index` | integer | yes | Position of the step. Attribution and ordering use this value, so keep it unique and increasing. |
| `kind` | string | yes | One of `plan`, `tool_call`, `observation`, or `finish`. |
| `tool` | string | for `tool_call` | Tool name, checked against `allowed_tools` and `required_arguments`. |
| `arguments` | object | no | Arguments passed to the tool, as recorded. |
| `observation` | string | no | Text the agent observed at this step. |
| `error` | string | no | Error surfaced at this step. A later `tool_call` or `finish` that does not address it is flagged `ignored_error`. |
| `observation_age_seconds` | number | no | Age of the observation when the agent acted on it, compared against `max_observation_age_seconds`. |
| `addressed_error` | boolean | no | Set `true` on a step that responds to an earlier error, so it is not flagged `ignored_error`. |

## How the fields drive attribution

Each step is first checked against the failure taxonomy (`wrong_tool`,
`bad_arguments`, `stale_observation`, `ignored_error`, `premature_finish`,
`tool_error`). Then, for every step in turn, the analyzer applies an oracle
correction to that step only, for example filling a missing argument or
refreshing a stale observation, and replays the trajectory offline. A step
whose single correction flips the replay from failure to success is ranked as
the causal step, ahead of downstream steps that only show symptoms.

Two consequences are worth knowing when exporting traces from a real agent
framework:

- The quality of the answer is bounded by the declarations. If
  `required_arguments` omits an argument your tool actually needs, an empty
  call to it looks clean here. Declare the contract you want enforced.
- `observation_age_seconds` must be recorded at export time. The analyzer
  cannot infer staleness from the observation text, so a trace without ages
  can never produce a `stale_observation` attribution.

## Validation at load time

The loader rejects malformed contracts instead of guessing, because a
silently misread declaration produces confident but wrong attributions:

- `allowed_tools`, `required_tools`, and each `required_arguments` value
  must be arrays of strings. A bare string such as
  `"allowed_tools": "send_email"` is an error, not a one-tool list.
- Step `index` values must be unique. Attribution, ordering, and the
  counterfactual correction all key on the index, so two steps sharing
  one would be corrected together and reported as one position.
- `observation_age_seconds` and `max_observation_age_seconds` must be
  finite numbers greater than or equal to 0. A `NaN` age would compare
  false against every budget and make a stale observation look fresh.

Through the CLI these failures print one `error: ...` line to stderr and
exit with code 2, the same as a missing file or invalid JSON, so a
pipeline can tell bad input apart from a completed analysis.
