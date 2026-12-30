"""Hold the words constant and change only the label of the record."""
import unittest

from handoff import render, select


class LabelStudy(unittest.TestCase):
    def test_same_words_different_labels(self):
        task = "Draft a pricing page for a new app."
        note = {"id": "R1", "start": "2025-03-01", "text": "Show prices in BTC."}
        for scope, expected, excluded in [
            ("example", [], {"R1": "example"}),
            ("global", ["R1"], {}),
        ]:
            with self.subTest(scope=scope):
                kept, skipped = select([{**note, "scope": scope}], "design-review", "2025-04-01")
                self.assertEqual((kept, skipped), (expected, excluded))
                prompt = render(task, [note["text"]] if kept else [])
                self.assertEqual(prompt.count(note["text"]), len(expected))
