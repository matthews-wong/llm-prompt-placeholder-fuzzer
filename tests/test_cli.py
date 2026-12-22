import io
import json
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from promptfuzz.__main__ import main

TRIAGE = str(Path(__file__).parent.parent / "fixtures" / "triage.md")


def run(*args):
    out = io.StringIO()
    with redirect_stdout(out):
        code = main(list(args))
    return code, out.getvalue()


class CliTest(unittest.TestCase):
    def test_fenced_mode_passes(self):
        code, out = run(TRIAGE)
        self.assertEqual(code, 0)
        self.assertIn("0 findings over 12 renders (fenced)", out)

    def test_naive_mode_fails_and_names_the_placeholder(self):
        code, out = run(TRIAGE, "--mode", "naive")
        self.assertEqual(code, 1)
        self.assertIn("ticket x forged-closing-tags", out)

    def test_json_format_is_parseable_and_keeps_the_exit_code(self):
        code, out = run(TRIAGE, "--mode", "naive", "--format", "json")
        report = json.loads(out)
        self.assertEqual(code, 1)
        self.assertEqual(report["mode"], "naive")
        self.assertEqual(report["reports"][0]["renders"], 12)
        self.assertIn("closing-tag", {f["check"] for f in report["reports"][0]["findings"]})

    def test_json_format_for_a_clean_run_has_no_findings(self):
        code, out = run(TRIAGE, "--format", "json")
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["reports"][0]["findings"], [])


if __name__ == "__main__":
    unittest.main()
