"""Print one selected prompt, JSON brief or local decision log without writing files."""
import argparse
import json
import sys

if __name__ == "__main__":
    sys.dont_write_bytecode = True

from handoff import DAY, ROOT, build, calendar_day


def date_argument(value):
    try:
        return calendar_day(value).isoformat()
    except ValueError as exc:
        raise argparse.ArgumentTypeError("Use a valid date in YYYY-MM-DD form.") from exc


def audience_brief(example, audience):
    """Keep audience names separate from the two selector scopes."""
    readers = example["audiences"]
    if len(readers) != 2 or {r["scope"] for r in readers.values()} != {"design-review", "pilot"}:
        raise ValueError("Give each audience a distinct project scope.")
    if audience not in readers:
        raise ValueError("Unknown audience.")
    by_scope = {r["scope"]: r["text"] for r in readers.values()}
    records = [
        {"id": "R1", "scope": "global", "start": DAY, "text": example["shared"]},
        {"id": "R2", "scope": "design-review", "start": DAY, "text": by_scope["design-review"]},
        {"id": "R3", "scope": "pilot", "start": DAY, "text": by_scope["pilot"]},
    ]
    return build(records, task=example["task"], target=readers[audience]["scope"])


def main(argv=None):
    examples = json.loads((ROOT / "examples.json").read_text(encoding="utf-8"))
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    output = argparse.ArgumentParser(add_help=False)
    output.add_argument("--format", choices=("prompt", "json", "audit"), default="prompt",
                        help="Print one artifact. Keep the audit local.")
    commands = parser.add_subparsers(dest="case", required=True)
    for key, example in examples.items():
        readers = " / ".join(example["audiences"])
        cmd = commands.add_parser(key, parents=[output], allow_abbrev=False,
                                  help=f"{example['short']} ({readers})", description=example["name"])
        cmd.add_argument("audience", choices=tuple(example["audiences"]))
    history = commands.add_parser("history", parents=[output], allow_abbrev=False,
                                  help="Replay the eight-note example at a given date.")
    history.add_argument("project", choices=("design-review", "pilot"))
    history.add_argument("--as-of", default=DAY, type=date_argument, metavar="YYYY-MM-DD")
    if argv is None:
        argv = sys.argv[1:]
    if argv and argv[0] == "unlock":
        parser.error("The 'unlock' example has been retired. Try 'python3 -B examples.py support customer' "
                     "or 'python3 -B examples.py support engineer'.")
    args = parser.parse_args(argv)

    if args.case == "history":
        records = json.loads((ROOT / "records.json").read_text(encoding="utf-8"))
        brief, prompt, _, audit = build(records, target=args.project, day=args.as_of)
    else:
        brief, prompt, _, audit = audience_brief(examples[args.case], args.audience)
        audit.update(case=args.case, audience=args.audience)

    if args.format == "prompt":
        sys.stdout.write(prompt)
    else:
        print(json.dumps(brief if args.format == "json" else audit, indent=2))


if __name__ == "__main__":
    main()
