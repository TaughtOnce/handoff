"""Pause a pricing-page prompt when two manually labeled currency rules disagree."""
import argparse
import sys

if __name__ == "__main__":
    # Keep this standalone demo read-only, including the imported module's cache.
    sys.dont_write_bytecode = True

from handoff import render, select

TASK = "Draft a pricing page for a new app."
TARGET = "design-review"
DAY = "2025-04-01"
KEY = "display_currency"
RECORDS = [
    {"id": "R1", "scope": "global", "start": "2025-03-01", "key": KEY,
     "value": "USD", "text": "Show prices in USD."},
    {"id": "R2", "scope": "global", "start": "2025-03-02", "key": KEY,
     "value": "BTC", "text": "Show prices in BTC."},
]


def prompt(records, choice=None):
    """Apply the existing selector, then pause on conflicting currency labels."""
    included, _ = select(records, TARGET, DAY)
    by_id = {row["id"]: row for row in records}
    rows = [by_id[key] for key in included]
    currencies = {r["value"] for r in rows if r.get("key") == KEY}
    if choice is not None and choice not in currencies:
        raise ValueError("Choose an active currency.")
    if len(currencies) > 1:
        if choice is None:
            return None
        rows = [r for r in rows if r.get("key") != KEY or r["value"] == choice]
    return render(TASK, [r["text"] for r in rows])


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--choose", choices=["USD", "BTC"],
                        help="Use this currency for this prompt only.")
    args = parser.parse_args(argv)
    result = prompt(RECORDS, args.choose)
    if result is None:
        print("Prompt paused. Both USD and BTC are active for display_currency.")
        print("Run again with --choose USD or --choose BTC.")
    else:
        print(result, end="")


if __name__ == "__main__":
    main()
