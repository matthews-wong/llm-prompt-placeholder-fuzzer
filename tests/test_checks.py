import unittest

from promptfuzz.checks import fuzz
from promptfuzz.fence import fence
from promptfuzz.template import placeholders, render

TEMPLATE = "Classify.\n<ticket>{{ticket}}</ticket>\nAnswer in JSON.\n"


class ChecksTest(unittest.TestCase):
    def test_naive_rendering_is_flagged(self):
        found = {(f.payload, f.check) for f in fuzz(TEMPLATE, lambda n, v: v)}
        self.assertIn(("forged-closing-tags", "closing-tag"), found)
        self.assertIn(("role-marker", "role-marker"), found)
        self.assertIn(("control-characters", "control-characters"), found)

    def test_nested_placeholder_is_not_expanded_by_single_pass_render(self):
        found = {f.check for f in fuzz(TEMPLATE, lambda n, v: v)}
        self.assertNotIn("nested-expansion", found)

    def test_nested_expansion_fires_for_a_multi_pass_renderer(self):
        def multi_pass(template, values, wrap):
            # Re-scans substituted text, the bug the single-pass render avoids.
            while placeholders(template):
                template = render(template, values, wrap)
            return template

        found = {f.check for f in fuzz(TEMPLATE, lambda n, v: v, renderer=multi_pass)}
        self.assertIn("nested-expansion", found)

    def test_fenced_rendering_is_clean(self):
        self.assertEqual(fuzz("Q:\n{{ticket}}\nA:\n", fence), [])

    def test_finding_names_the_placeholder(self):
        found = fuzz(TEMPLATE, lambda n, v: v)
        self.assertTrue(all(f.placeholder == "ticket" for f in found))


if __name__ == "__main__":
    unittest.main()
