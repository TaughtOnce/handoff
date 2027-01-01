![TaughtOnce. Switch models. Keep the lessons.](assets/header.png)

# Handoff

**Choose which instructions travel into your next AI chat.**

You’re preparing an $8,000 proposal. Both the client and your team need the price. Only your team needs the $6,500 delivery cost. How do you switch readers without copying an internal note into the client’s prompt?

Handoff builds a plain-text prompt or a JSON brief from notes you label by audience, project and date. It runs locally with Python 3.9 or later and the standard library. All examples are fictional. You can inspect the output here without connecting an AI account.

[TaughtOnce](https://taughtonce.xyz/) · [Client proposal](https://taughtonce.xyz/?template=proposal&audience=client#examples) · [Project updates](CHANGELOG.md) · [Example tasks](examples.json) · [Tests](test_examples.py)

## One brief, two audiences

Run these commands from the repository folder. Both read the same proposal. The audience determines which instruction goes with it.

```sh
python3 -B examples.py proposal client
python3 -B examples.py proposal internal
```

**Client prompt**

```text
Summarize a four-week website redesign. The base price is $8,000. Adding a second language costs $1,200.

Instructions
- List the base price and the optional work separately.
- Close with one question asking whether to include the second language.
```

**Internal prompt**

```text
Summarize a four-week website redesign. The base price is $8,000. Adding a second language costs $1,200.

Instructions
- List the base price and the optional work separately.
- Compare the base price with our $6,500 delivery cost. Calculate the gross margin.
```

The cost appears only in the internal instruction. If you type the cost into the shared task, both readers get it. Handoff follows the labels you supply and cannot detect sensitive text.

## Try another audience

| Example | First audience | Second audience |
| --- | --- | --- |
| Client proposal | The client decides whether to add a language. | The team checks gross margin against delivery cost. |
| Release notes | Customers learn how retries avoid duplicate invoices. | Developers get steps to test payment retries. |
| Support update | The customer hears that the team is checking the delayed export. | The engineer compares job EXP-17 with the progress shown in the browser. |

```sh
python3 -B examples.py release customers
python3 -B examples.py release developers
python3 -B examples.py support customer
python3 -B examples.py support engineer
```

In the support example, both prompts describe a file export stuck at 80% for 15 minutes. Only the engineer’s prompt includes the job ID. The commands print instructions for an AI tool. They do not look up the job, send a message or call a model.

### Inspect the output

```sh
python3 -B examples.py proposal client --format json
python3 -B examples.py proposal client --format audit
```

The JSON brief contains only `task` and `instructions`. The audit lists IDs and the reasons for exclusions, plus context such as the audience and date. In the proposal, R1 is shared, R2 is the client instruction and R3 is the internal instruction. The audit calls a rule for a different audience `other task`. The examples reuse the two existing project scopes, `design-review` and `pilot`, as internal identifiers.

`examples.py` prints the requested output and leaves the files in `out/` untouched. Review anything you plan to paste elsewhere.

## Run the example

Use Python 3.9 or later from this folder. The example runs offline with the standard library.

```sh
python3 -B handoff.py
python3 -B -m unittest -v
```

The example evaluates eight fictional records for a design review on April 1, 2025. Four instructions carry over. The other four have different reasons for staying behind.

| Record | Decision | Why |
| --- | --- | --- |
| R1 | Keep | The user prefers plain English. |
| R2 | Leave out | R8 replaced the request for three alternatives. |
| R3 | Keep | The preference against competitions applies across projects. |
| R4 | Leave out | The stock tracker was an example. |
| R5 | Leave out | The budget applies only to the pilot. |
| R6 | Leave out | The CSV requirement expired on April 1. |
| R7 | Keep | The user asks for evidence behind numerical claims. |
| R8 | Keep | The latest preference calls for one idea in depth. |

## Change the project

Replay the eight notes at either side of the CSV rule’s end date. Change only the project to see the $500 budget move in and out of the prompt.

```sh
python3 -B examples.py history design-review --as-of 2025-03-31
python3 -B examples.py history pilot --as-of 2025-03-31
python3 -B examples.py history design-review --as-of 2025-04-01 --format audit
python3 -B examples.py history pilot --as-of 2025-04-01 --format json
```

| Project | March 31, 2025 | April 1, 2025 |
| --- | --- | --- |
| Design review | 5 kept, including CSV export | 4 kept |
| Pilot | 6 kept, including CSV export and the budget | 5 kept, including the budget |

### Use the selector from Python

```python
import json
from handoff import ROOT, build

records = json.loads((ROOT / "records.json").read_text(encoding="utf-8"))
brief, prompt, baseline, audit = build(
    records, task="Plan the prototype.", target="pilot", day="2025-03-31"
)
print(prompt)
```

The baseline contains every note, including the instructions omitted from the prompt. Keep it local.

## Same words, different labels

A client’s example and a personal preference can use exactly the same words. [This test](test_labels.py) changes only the label on “Show prices in BTC.” With the label `example`, the line stays out of the next prompt. With `global`, it appears once.

```sh
python3 -B -m unittest -v test_labels
```

## Two default currencies

What happens when USD and BTC are both saved as the default currency? Without an explicit replacement, the base selector keeps both active records.

[The currency experiment](currency_demo.py) adds a check after selection. Run it once to see the pause, then choose a currency for this prompt.

```sh
python3 -B currency_demo.py
python3 -B currency_demo.py --choose BTC
```

The second command prints the following prompt.

```text
Draft a pricing page for a new app.

Instructions
- Show prices in BTC.
```

Try `--choose USD` to compare. The demo checks the manually assigned `display_currency` field. It does not interpret free text or save your choice. The original `handoff.py` command still uses the base selector.

## Review before sharing

The original `python3 -B handoff.py` command writes four files.

| Generated file | Contents |
| --- | --- |
| `out/prompt.txt` | Task and selected instructions in plain text |
| `out/briefing.json` | The same brief as structured data |
| `out/audit.json` | Local selection record with IDs and exclusion reasons |
| `out/copy-all.txt` | Local baseline with every instruction, including the excluded text |

Review the prompt or JSON before sharing. Keep the audit and comparison files local. The demo also prints the selected prompt to the terminal. Use fictional data in the tracked fixture and in public issues.

## What this tests

The selector uses explicit labels and dates. A rule takes effect on its start date and expires at the start of its end date. A replacement retires the old rule permanently. An example never becomes an instruction.

This prototype trusts the labels. It has no model connection, automatic memory extraction or secret detection. The tests check how the brief is built. Whether an AI follows that brief is a separate question.
