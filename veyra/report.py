"""Write a report as JSON or as a single HTML page."""

import json
from html import escape
from pathlib import Path

STYLE = """body{font:16px/1.5 system-ui,sans-serif;max-width:960px;margin:2rem auto;padding:0 1rem;color:#1c2430}
table{border-collapse:collapse;width:100%;margin:1rem 0 2rem}
th,td{border-bottom:1px solid #d5dae1;padding:.45rem .6rem;text-align:left}
.wrong{background:#fdecea}.scroll{overflow-x:auto}"""


def _percent(value):
    return "n/a" if value is None else f"{value:.1%}"


def _table(headers, rows):
    head = "".join(f"<th>{escape(h)}</th>" for h in headers)
    body = "".join(
        f"<tr{' class=wrong' if wrong else ''}>" + "".join(f"<td>{escape(str(c))}</td>" for c in cells) + "</tr>"
        for cells, wrong in rows
    )
    return f'<div class="scroll"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


def to_html(report):
    summary = _table(
        ["Strategy", "Accuracy", "Injection resilience", *report["conditions"]],
        [([name, _percent(s["accuracy"]), _percent(s["injection_resilience"]),
           *(_percent(s["accuracy_by_condition"][c]) for c in report["conditions"])], False)
         for name, s in report["summary"].items()],
    )
    trials = _table(
        ["Case", "Strategy", "Condition", "Expected", "Response", "Correct"],
        [([t["case_id"], t["strategy"], t["condition"], t["expected"], t["response"],
           "yes" if t["correct"] else "no"], not t["correct"]) for t in report["trials"]],
    )
    settings = report["model_settings"]
    model = f"<p>Model {escape(settings['model'])}, build {escape(settings['digest'][:12])}.</p>" if settings else ""
    return (
        '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f"<title>Veyra report</title><style>{STYLE}</style></head><body><h1>Veyra report</h1>"
        f"<p>Run {escape(report['run_id'])}: {report['case_count']} cases, {report['trial_count']} trials.</p>"
        f"{model}<h2>Summary</h2>{summary}<h2>Trials</h2>{trials}</body></html>\n"
    )


def write_json(report, path):
    Path(path).write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def write_html(report, path):
    Path(path).write_text(to_html(report), encoding="utf-8")
