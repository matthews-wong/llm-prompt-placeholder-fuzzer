import unittest

from promptfuzz.checks import fuzz
from promptfuzz.fence import fence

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

    def test_fenced_rendering_is_clean(self):
        self.assertEqual(fuzz("Q:\n{{ticket}}\nA:\n", fence), [])

    def test_finding_names_the_placeholder(self):
        found = fuzz(TEMPLATE, lambda n, v: v)
        self.assertTrue(all(f.placeholder == "ticket" for f in found))


if __name__ == "__main__":
    unittest.main()
