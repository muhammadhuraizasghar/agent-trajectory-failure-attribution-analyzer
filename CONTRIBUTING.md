# Contributing

Thanks for helping improve failure attribution for multi-step LLM agents.

## Setup and checks

```bash
pip install -e ".[dev]"
python -m pytest -q
trajectory-attribution demo
trajectory-attribution evaluate --count 60 --seed 42
```

Run the demo and the seeded evaluation before opening a pull request. If a
change alters attribution scores, include the before and after top-1 accuracy
for the counterfactual method and both baselines in the pull request.

## Adding a failure type

1. Add the type and its severity weight in `taxonomy.py`, with a short
   definition of the observable signal that identifies it.
2. Implement its oracle correction in `analyzer.py`. A correction must change
   only the step being tested; correcting downstream symptoms as well makes
   the counterfactual result meaningless.
3. Add a labeled case to `dataset.py` where the new fault is the causal step
   and later steps only show symptoms.
4. Add tests proving the causal step outranks the last-step and first-error
   baselines on that case.

## Reporting results

The bundled evaluation is synthetic. Describe results as controlled-fault
evidence, not production accuracy, and state the seed and trajectory count
whenever you quote a number. Do not include private prompts, tool arguments,
or customer traces in issues or test fixtures; reduce a real failure to a
minimal synthetic trajectory first.
