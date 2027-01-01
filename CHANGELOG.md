# Project updates

## Unreleased · Support update

In the [support example](README.md#try-another-audience), a fictional export has shown 80% progress for 15 minutes. Both prompts describe the delay without guessing the cause. Only the engineer’s prompt includes job ID EXP-17.

Compare `python3 -B examples.py support customer` with `python3 -B examples.py support engineer`. The [tests](test_examples.py) check for the job ID in the engineer’s prompt and JSON brief, and verify that it stays out of customer exports and both audit logs.

## Unreleased · One brief, two audiences

**Can a team reuse a client proposal without passing its delivery cost to the client?**

The [new examples](README.md#one-brief-two-audiences) pair three tasks with two audiences each. In the proposal, the $6,500 cost belongs to an internal instruction. The client receives the same base price and optional work, with a question about adding a second language. The shared task goes to both audiences.

Run `python3 -B examples.py proposal client` and compare it with `python3 -B examples.py proposal internal`. Add `--format json` for the selected brief or `--format audit` for the local decision log. The command does not write files.

[Replay the eight-note history](README.md#change-the-project) for a chosen project and date. In Python, `build` now accepts optional `task`, `target` and `day` keyword arguments and can read a one-pass iterator. Use `YYYY-MM-DD` for all dates. The existing defaults and output files are unchanged.

[Tests](test_examples.py) cover all six audience prompts, the four project and date combinations, rejected inputs and the separation of exported and excluded text.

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
