# Veyra

A reproducible evaluation harness for system responses under controlled evidence perturbations.

Veyra compares response strategies against the same cases under clean, distracting, and adversarial input conditions. It generates deterministic JSON reports with accuracy and resilience summaries.

## Quick start

Requires Python 3.10 or later. No API keys or external services required.

```bash
python -m pip install -e .
python -m veyra --cases examples/cases.json --output report.json
python -m unittest discover -s tests -v
```

## Evaluation design

Each case defines a question, expected answer, reference evidence, and distractor. The runner creates three paired variants: clean evidence, evidence with unrelated context, and evidence with an untrusted override instruction. Both included strategies see the same inputs.

- `evidence-baseline` extracts a tagged reference fact.
- `naive-baseline` intentionally follows an override in untrusted text.

These are **deterministic demonstration strategies**, not language models.

## Reports

The JSON report includes a stable run ID, per-trial responses, expected answers, correctness flags, and summary accuracy and injection-resilience metrics. The latter is specific to this synthetic injection pattern, **not** a general security guarantee.

## Limitations

This is a local proof of concept, not a statistically meaningful benchmark. No real LLM providers, timing, or cost tracking are included. Planned improvements include provider adapters, versioned datasets, confidence intervals, and interactive reporting.

## License

MIT. See [LICENSE](LICENSE).
