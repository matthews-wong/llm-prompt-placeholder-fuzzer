import unittest

from promptfuzz.template import placeholders, render


class TemplateTest(unittest.TestCase):
    def test_placeholders_are_unique_and_ordered(self):
        self.assertEqual(placeholders("{{b}} {{ a }} {{b}}"), ["b", "a"])

    def test_render_is_single_pass(self):
        out = render("x {{a}}", {"a": "{{b}}", "b": "SECRET"})
        self.assertEqual(out, "x {{b}}")

    def test_missing_value_names_the_placeholder(self):
        with self.assertRaisesRegex(KeyError, "'topic'"):
            render("{{topic}}", {})

    def test_wrap_receives_name_and_value(self):
        out = render("{{a}}", {"a": "v"}, wrap=lambda n, v: f"[{n}={v}]")
        self.assertEqual(out, "[a=v]")


if __name__ == "__main__":
    unittest.main()
