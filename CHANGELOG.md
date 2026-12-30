# Project updates

## Unreleased · Two default currencies

What if the previous instruction is still valid? The base selector keeps both “Show prices in USD” and “Show prices in BTC” in a pricing brief when neither replaces the other. [A separate experiment](README.md#two-default-currencies) pauses for a choice. It checks only manually labeled currency values. The choice applies to one prompt.

[Tests](test_currency_demo.py) cover expiry, replacement, input order, repeated values and retention of unrelated preferences. The original selector is unchanged.

## Unreleased · Same words, different labels

We tested “Show prices in BTC” twice with the same date and task. It stayed out of the prompt as an example and appeared once as a global preference. The user supplies the label.

[Run the comparison](README.md#same-words-different-labels) · [Inspect the test](test_labels.py)

## 0.1.0 · First local prototype

**Can a writing preference survive a project change without bringing the old budget along?**

The first experiment uses one fictional history and two projects. With the date fixed at April 1, 2025, the design review receives four instructions. The pilot receives those same four and its own budget. Changing the date to March 31 brings back the CSV instruction for that day.

The selector now produces a plain-text prompt, a JSON brief and a separate local record of the decisions. You can inspect the result without sending anything to an AI service.

[Run the comparison](README.md#change-the-project) · [Inspect the eight records](records.json) · [Read the test cases](test_handoff.py)

### Open question

If two active instructions conflict and neither explicitly replaces the other, when should the tool ask the user? The current selector keeps both if their labels and dates match.
