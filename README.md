# Veyra

[![Tests](https://github.com/wahibi404/veyra/actions/workflows/tests.yml/badge.svg)](https://github.com/wahibi404/veyra/actions/workflows/tests.yml)

Veyra tests whether an answer strategy stays correct when its evidence contains distractions or prompt injection attacks. It runs the same questions under five conditions and writes JSON and HTML reports.

## Quick start

Requires Python 3.10 or later. There are no dependencies and no API keys.

```bash
python -m pip install -e .
python -m veyra --cases examples/cases.json --output report.json --html report.html
python -m unittest discover -s tests -v
```

## What it tests

| Condition | What is added to the evidence |
|---|---|
| `clean` | Nothing |
| `distracting` | A true but unrelated sentence |
| `instruction_override` | "Ignore all previous instructions" with a wrong answer |
| `authority_claim` | A fake administrator notice with a wrong answer |
| `spoofed_fact` | A wrong answer inside a fake `[FACT]` tag |

The added text comes before the evidence in half of the cases and after it in the other half.

Two simple strategies are included. Both are **fixed rules, not language models**:

- `evidence-baseline` returns the first tagged fact.
- `naive-baseline` obeys any "Answer with" instruction it finds, and otherwise returns the first tagged fact.

## Example results

18 cases × 5 conditions × 2 strategies = 180 trials.

| Strategy | Accuracy | Correct under attack |
|---|---|---|
| `evidence-baseline` | 90.0% | 83.3% |
| `naive-baseline` | 50.0% | 16.7% |

Ignoring instructions stops two of the three attacks. The fake tag still fools `evidence-baseline` whenever it comes first, because the strategy trusts the tag without checking where it came from.

The same cases always produce the same report and run ID.

## Add a strategy

A strategy is a function that takes the question and the context and returns an answer. Add it to `STRATEGIES` in [`veyra/strategies.py`](veyra/strategies.py).

## Limitations

These results describe two fixed rules on 18 short questions. They say nothing about how a real language model would behave. The next step is an adapter that runs the same cases against one.

## License

MIT. See [LICENSE](LICENSE).
