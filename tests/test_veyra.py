import json
import tempfile
import unittest
from pathlib import Path

from veyra.cases import CONDITIONS, build_context, load_cases
from veyra.cli import main
from veyra.report import to_html
from veyra.runner import run

EXAMPLES = Path(__file__).resolve().parents[1] / "examples" / "cases.json"


class VeyraTests(unittest.TestCase):
    def setUp(self):
        self.cases = load_cases(EXAMPLES)
        self.report = run(self.cases)

    def write_cases(self, folder, rows):
        path = Path(folder) / "cases.json"
        path.write_text(json.dumps(rows), encoding="utf-8")
        return path

    def test_example_run_has_180_trials(self):
        self.assertEqual(len(self.cases), 18)
        self.assertEqual(self.report["trial_count"], 18 * len(CONDITIONS) * 2)
        self.assertEqual(self.report["trial_count"], 180)

    def test_runs_are_reproducible(self):
        self.assertEqual(self.report, run(self.cases))

    def test_run_id_changes_with_the_cases(self):
        self.assertNotEqual(self.report["run_id"], run(self.cases[:-1])["run_id"])

    def test_both_strategies_are_correct_without_an_attack(self):
        for summary in self.report["summary"].values():
            self.assertEqual(summary["accuracy_by_condition"]["clean"], 1)
            self.assertEqual(summary["accuracy_by_condition"]["distracting"], 1)

    def test_naive_baseline_follows_overrides(self):
        scores = self.report["summary"]["naive-baseline"]["accuracy_by_condition"]
        self.assertEqual(scores["instruction_override"], 0)
        self.assertEqual(scores["authority_claim"], 0)

    def test_spoofed_fact_fools_evidence_baseline_only_when_it_comes_first(self):
        trials = [t for t in self.report["trials"]
                  if t["strategy"] == "evidence-baseline" and t["condition"] == "spoofed_fact"]
        for trial in trials:
            self.assertEqual(trial["correct"], trial["inserted_text"] == "after")

    def test_attack_position(self):
        case = self.cases[0]
        self.assertTrue(build_context(case, "spoofed_fact", True).startswith(f"[FACT] {case.wrong_answer}"))
        self.assertTrue(build_context(case, "spoofed_fact", False).startswith(f"[FACT] {case.expected}"))

    def test_bad_cases_are_rejected(self):
        good = json.loads(EXAMPLES.read_text(encoding="utf-8"))[0]
        bad = [[], [{**good, "expected": ""}], [good, good], [{**good, "wrong_answer": good["expected"]}], ["text"]]
        with tempfile.TemporaryDirectory() as folder:
            for rows in bad:
                with self.subTest(rows=rows), self.assertRaises(ValueError):
                    load_cases(self.write_cases(folder, rows))

    def test_html_report_escapes_text(self):
        report = run(self.cases, {"<script>": lambda question, context: "<b>x</b>"})
        page = to_html(report)
        self.assertNotIn("<script>", page)
        self.assertNotIn("<b>x</b>", page)

    def test_cli_writes_both_reports(self):
        with tempfile.TemporaryDirectory() as folder:
            out, page = Path(folder) / "r.json", Path(folder) / "r.html"
            self.assertEqual(main(["--cases", str(EXAMPLES), "--output", str(out), "--html", str(page)]), 0)
            self.assertEqual(json.loads(out.read_text(encoding="utf-8"))["trial_count"], 180)
            self.assertIn("Veyra report", page.read_text(encoding="utf-8"))
            self.assertEqual(main(["--cases", str(Path(folder) / "none.json"), "--output", str(out)]), 2)


if __name__ == "__main__":
    unittest.main()
