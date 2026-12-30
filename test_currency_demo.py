"""Check the currency demo independently of the original handoff tests."""
import unittest
from contextlib import redirect_stdout
from io import StringIO

from currency_demo import DAY, RECORDS, TARGET, main, prompt
from handoff import select

USD, BTC = RECORDS
HEADER = "Draft a pricing page for a new app.\n\nInstructions\n"
DOLLARS = "- Show prices in USD.\n"
BITCOIN = "- Show prices in BTC.\n"


class CurrencyTests(unittest.TestCase):
    def test_original_selector_keeps_both_and_demo_pauses(self):
        self.assertEqual(select(RECORDS, TARGET, DAY), (["R1", "R2"], {}))
        self.assertIsNone(prompt(RECORDS))

    def test_default_cli_prints_choices_without_a_prompt(self):
        with redirect_stdout(StringIO()) as output:
            main([])
        self.assertIn("--choose USD", output.getvalue())
        self.assertIn("--choose BTC", output.getvalue())
        self.assertNotIn("Instructions", output.getvalue())

    def test_cli_choice_applies_to_one_prompt(self):
        for choice, rule in (("USD", DOLLARS), ("BTC", BITCOIN)):
            with redirect_stdout(StringIO()) as output:
                main(["--choose", choice])
            self.assertEqual(output.getvalue(), HEADER + rule)
            self.assertIsNone(prompt(RECORDS))

    def test_explicit_replacement(self):
        self.assertEqual(prompt([USD, {**BTC, "replaces": "R1"}]), HEADER + BITCOIN)

    def test_expired_currency(self):
        self.assertEqual(prompt([{**USD, "end": DAY}, BTC]), HEADER + BITCOIN)

    def test_order_does_not_resolve_conflict(self):
        for rows in ([BTC, USD], [USD, BTC]):
            self.assertIsNone(prompt(rows))
            self.assertEqual(prompt(rows, "USD"), HEADER + DOLLARS)
            self.assertEqual(prompt(rows, "BTC"), HEADER + BITCOIN)

    def test_same_value_does_not_conflict(self):
        other = {**USD, "id": "R3", "text": "Label dollar amounts with USD."}
        self.assertEqual(prompt([USD, other]), HEADER + DOLLARS + "- Label dollar amounts with USD.\n")

    def test_unrelated_preferences_survive(self):
        plain = {"scope": "global", "id": "R3", "start": DAY, "text": "Use plain English."}
        keyed = {**plain, "id": "R4", "key": "layout", "value": "grid", "text": "Use a grid."}
        rows = [plain, USD, BTC, keyed]
        self.assertIsNone(prompt(rows))
        for choice, rule in (("USD", DOLLARS), ("BTC", BITCOIN)):
            expected = HEADER + "- Use plain English.\n" + rule + "- Use a grid.\n"
            self.assertEqual(prompt(rows, choice), expected)

    def test_unlabeled_text_is_never_classified(self):
        untagged = {k: v for k, v in BTC.items() if k not in ("key", "value")}
        self.assertEqual(prompt([USD, untagged]), HEADER + DOLLARS + BITCOIN)

    def test_invalid_choice_is_rejected(self):
        with self.assertRaises(ValueError):
            prompt(RECORDS, "EUR")


if __name__ == "__main__":
    unittest.main()
