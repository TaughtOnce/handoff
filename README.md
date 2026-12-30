![TaughtOnce. Switch models. Keep the lessons.](assets/header.png)

# Handoff

Which instructions should follow you into a new AI tool?

“Use plain English” is a writing preference. “Keep the prototype budget under $500” was a constraint on one pilot. Copying an entire chat into the next tool would carry both forward.

Handoff turns a manually labeled history into a short, readable brief. You can check the result before pasting it into another tool.

[Project updates](CHANGELOG.md) · [Example history](records.json) · [Tests](test_handoff.py)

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

Compare the results at the same date. The pilot should get R5 back.

```sh
python3 -B - <<'PY'
import json
from handoff import DAY, ROOT, select

records = json.loads((ROOT / "records.json").read_text(encoding="utf-8"))
for project in ("design-review", "pilot"):
    keep, _ = select(records, project, DAY)
    print(project, keep)
PY
```

```text
design-review ['R1', 'R3', 'R7', 'R8']
pilot ['R1', 'R3', 'R5', 'R7', 'R8']
```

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
