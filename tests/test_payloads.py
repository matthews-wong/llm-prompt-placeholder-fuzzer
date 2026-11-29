import unittest

from promptfuzz.payloads import CANARY_NAME, PAYLOADS


class PayloadsTest(unittest.TestCase):
    def test_every_payload_is_non_empty(self):
        for name, text in PAYLOADS.items():
            self.assertTrue(text, name)

    def test_nested_payload_points_at_the_canary(self):
        self.assertIn(CANARY_NAME, PAYLOADS["nested-placeholder"])


if __name__ == "__main__":
    unittest.main()
