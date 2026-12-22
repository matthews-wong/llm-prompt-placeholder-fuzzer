import json
import tempfile
import unittest
from pathlib import Path

from promptfuzz.payloads import CANARY_NAME, PAYLOADS, load_payloads


class PayloadsTest(unittest.TestCase):
    def test_every_payload_is_non_empty(self):
        for name, text in PAYLOADS.items():
            self.assertTrue(text, name)

    def test_nested_payload_points_at_the_canary(self):
        self.assertIn(CANARY_NAME, PAYLOADS["nested-placeholder"])

    def write(self, content):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "payloads.json"
        path.write_text(content, encoding="utf-8")
        return path

    def test_load_payloads_reads_a_json_object(self):
        path = self.write(json.dumps({"sql": "'; drop table x;--"}))
        self.assertEqual(load_payloads(path), {"sql": "'; drop table x;--"})

    def test_load_payloads_rejects_a_list(self):
        with self.assertRaisesRegex(ValueError, "expected a JSON object"):
            load_payloads(self.write("[]"))

    def test_load_payloads_names_the_bad_entry(self):
        with self.assertRaisesRegex(ValueError, "'count' must be a string"):
            load_payloads(self.write('{"count": 3}'))


if __name__ == "__main__":
    unittest.main()
