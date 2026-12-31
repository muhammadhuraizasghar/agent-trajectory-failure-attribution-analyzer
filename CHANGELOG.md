# Changelog

## Unreleased

- Fix an explicit `max_observation_age_seconds` of 0 being silently
  replaced with the 300-second default; negative budgets are now rejected.
- Add `failure_type_counts` to attribution reports for pipeline triage,
  ordered by frequency then type name.
- Add HTML report escaping and empty-trajectory test coverage.
- Add `examples/ignored-error-trajectory.json` and README guidance on
  interpreting reports and troubleshooting empty attributions.

## 0.1.0
- Counterfactual step attribution, failure taxonomy, labeled evaluation, JSON and HTML reports, CLI and Docker image.
