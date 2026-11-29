import io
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


if __name__ == "__main__":
    unittest.main()
