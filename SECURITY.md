# Security Policy

## Reporting a vulnerability

Please report suspected vulnerabilities through GitHub private vulnerability
reporting on this repository (Security tab, "Report a vulnerability") rather
than a public issue. If that option is unavailable, open an issue that
describes the problem in general terms only, without exploit details or real
trajectory data, and a private channel can be arranged from there.

## Handling trajectory data

Recorded agent trajectories are sensitive input. A trajectory file can contain
prompts, tool arguments, observations, error messages, and identifiers copied
from production systems, and this analyzer reads all of them.

- The analyzer runs fully offline. It makes no network calls, and the JSON and
  HTML reports are written only where you direct them with `--out` or stdout.
- Treat generated reports as sensitive as the input: the HTML report includes
  the task id and per-step explanations, and a shared report can leak whatever
  the trajectory contained. The report escapes trajectory-derived text before
  embedding it in HTML, but escaping is not redaction.
- Never attach a real trajectory to an issue, pull request, or test fixture.
  Reduce a failure to a minimal synthetic trajectory with invented tool names,
  arguments, and observations first, as described in `CONTRIBUTING.md`.
- Redact secrets before analysis if a trajectory will be stored or shared.
  Tool arguments are exactly where API keys and personal data end up in agent
  traces, and this tool does not scan for or remove them.

## Scope

The counterfactual replay is a deterministic offline simulation over the
recorded steps. It does not execute tools, so analyzing an untrusted
trajectory does not run the actions recorded in it. Malformed input should
fail with a parsing error rather than partial output; if you find input that
crashes the analyzer or produces a misleading report instead, that is worth
reporting through the channel above.
