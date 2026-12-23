# Project updates

## 0.1.0 · First local prototype

**Can a writing preference survive a project change without bringing the old budget along?**

The first experiment uses one fictional history and two projects. With the date fixed at April 1, 2025, the design review receives four instructions. The pilot receives those same four and its own budget. Changing the date to March 31 brings back the CSV instruction for that day.

The selector now produces a plain-text prompt, a JSON brief and a separate local record of the decisions. You can inspect the result without sending anything to an AI service.

[Run the comparison](README.md#change-the-project) · [Inspect the eight records](records.json) · [Read the test cases](test_handoff.py)

### Open question

If two active instructions conflict and neither explicitly replaces the other, when should the tool ask the user? The current selector keeps both if their labels and dates match.
