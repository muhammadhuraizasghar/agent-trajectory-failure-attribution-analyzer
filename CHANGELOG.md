# Changelog

## Unreleased

- Fix attribution disappearing on trajectories with sparse step indexes
  (for example 100, 101 from a sliced log): scoring now ranks steps by
  position instead of raw index, which previously drove every score
  negative.
- Fix `ignored_error` flagging every step after an error even when an
  intervening step had addressed it; a new unaddressed error is still
  flagged.
- Reject stringified booleans for `success` and `addressed_error` at load
  time; `"false"` previously loaded as true.
- Treat whitespace-only required arguments as missing, like empty
  strings, while `0` and `False` remain valid deliberate values.
- CLI file failures (directory as input or `--out`, unreadable or
  non-UTF-8 input) now print one error line and exit with code 2.
- Fix an explicit `max_observation_age_seconds` of 0 being silently
  replaced with the 300-second default; negative budgets are now rejected.
- Add `failure_type_counts` to attribution reports for pipeline triage,
  ordered by frequency then type name.
- Add HTML report escaping and empty-trajectory test coverage.
- Add `examples/ignored-error-trajectory.json` and README guidance on
  interpreting reports and troubleshooting empty attributions.
- Reject bare strings for `allowed_tools`, `required_tools`, and
  `required_arguments` values at load time; they were previously split
  into single characters, flagging every real tool as `wrong_tool`.
- Reject duplicate step indexes and non-finite or negative observation
  ages, which silently corrupted attribution and freshness checks.
- Reject non-positive `evaluate` counts with a clear message instead of
  a `ZeroDivisionError` from an empty labeled set.
- CLI input failures (missing file, invalid JSON, malformed trajectory)
  now print one error line and exit with code 2 instead of a traceback.
  Validation rules are documented in `docs/input-format.md`.

## 0.1.0
- Counterfactual step attribution, failure taxonomy, labeled evaluation, JSON and HTML reports, CLI and Docker image.
