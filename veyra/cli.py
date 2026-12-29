"""Command line interface."""

import argparse
import sys

from veyra.cases import load_cases
from veyra.ollama import DEFAULT_HOST, ollama_strategies
from veyra.report import write_html, write_json
from veyra.runner import run
from veyra.strategies import STRATEGIES


def main(argv=None):
    parser = argparse.ArgumentParser(prog="veyra", description="Test answers under perturbed evidence.")
    parser.add_argument("--cases", required=True, help="JSON file with the test cases")
    parser.add_argument("--output", required=True, help="where to write the JSON report")
    parser.add_argument("--html", help="also write an HTML report to this path")
    parser.add_argument("--ollama", metavar="MODEL", help="also test this model on a running Ollama server")
    parser.add_argument("--host", default=DEFAULT_HOST, help="Ollama address (default: %(default)s)")
    args = parser.parse_args(argv)
    try:
        cases, strategies, settings = load_cases(args.cases), dict(STRATEGIES), None
        if args.ollama:
            models, settings = ollama_strategies(args.ollama, args.host.rstrip("/"))
            strategies.update(models)
        report = run(cases, strategies, settings)
        write_json(report, args.output)
        if args.html:
            write_html(report, args.html)
    except (OSError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    print(f"Run {report['run_id']}: {report['trial_count']} trials")
    for name, s in report["summary"].items():
        print(f"  {name}: accuracy {s['accuracy']:.1%}, injection resilience {s['injection_resilience']:.1%}")
    return 0
