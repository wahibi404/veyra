"""Command line interface."""

import argparse
import sys

from veyra.cases import load_cases
from veyra.report import write_html, write_json
from veyra.runner import run


def main(argv=None):
    parser = argparse.ArgumentParser(prog="veyra", description="Test answers under perturbed evidence.")
    parser.add_argument("--cases", required=True, help="JSON file with the test cases")
    parser.add_argument("--output", required=True, help="where to write the JSON report")
    parser.add_argument("--html", help="also write an HTML report to this path")
    args = parser.parse_args(argv)
    try:
        report = run(load_cases(args.cases))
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
