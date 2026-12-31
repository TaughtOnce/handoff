"""Build a portable brief from a manually labeled, synthetic history."""
import json
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TASK = "Propose an AI tool that helps small design teams review product briefs. Explain the workflow and one way to test demand."
TARGET = "design-review"
DAY = "2025-04-01"


def calendar_day(value):
    """Use the same YYYY-MM-DD format on every supported Python version."""
    if isinstance(value, str):
        parsed = date.fromisoformat(value)
        if parsed.isoformat() == value:
            return parsed
    raise ValueError("Use a valid date in YYYY-MM-DD form.")


def select(records, target, day):
    """Return eligible IDs and separate local audit reasons, in input order."""
    now = calendar_day(day)
    if target not in {"pilot", "design-review"}:
        raise ValueError("Unknown task")

    known = {}
    retired = set()
    for r in records:
        key, scope = r["id"], r["scope"]
        if key in known or scope not in {"global", "example", "pilot", "design-review"}:
            raise ValueError("Duplicate ID or unknown scope")
        start = calendar_day(r["start"])
        end = calendar_day(r["end"]) if "end" in r else date.max
        if end <= start:
            raise ValueError("Empty validity period")
        if "replaces" in r:
            old = known.get(r["replaces"])
            if not old or old[0] != scope or start <= old[1]:
                raise ValueError("Replacement requires an earlier record in the same scope")
            if start <= now:
                retired.add(r["replaces"])
        known[key] = (scope, start, end)

    keep, skip = [], {}
    for key, (scope, start, end) in known.items():
        if now < start:
            skip[key] = "future"
        elif scope == "example":
            skip[key] = "example"
        elif scope not in {"global", target}:
            skip[key] = "other task"
        elif key in retired:
            skip[key] = "replaced"
        elif now >= end:
            skip[key] = "expired"
        else:
            keep.append(key)
    return keep, skip


def render(task, rules):
    return task + "\n\nInstructions\n" + "".join("- " + rule + "\n" for rule in rules)


def build(records, *, task=TASK, target=TARGET, day=DAY):
    """Build a brief for one context. The baseline and audit are local only."""
    if not isinstance(task, str) or not task.strip():
        raise ValueError("The task must contain text")
    records = list(records)
    keep, skip = select(records, target, day)
    text = {r["id"]: r["text"] for r in records}
    rules = [text[key] for key in keep]
    brief = {"task": task, "instructions": rules}
    audit = {"task_id": target, "as_of": day, "copy_all": list(text), "included": keep, "excluded": skip}
    return brief, render(task, rules), render(task, text.values()), audit


def main():
    records = json.loads((ROOT / "records.json").read_text(encoding="utf-8"))
    brief, prompt, baseline, audit = build(records)
    out = ROOT / "out"
    out.mkdir(exist_ok=True)
    for name, obj in [("briefing.json", brief), ("audit.json", audit)]:
        (out / name).write_text(json.dumps(obj, indent=2) + "\n", encoding="utf-8")
    (out / "prompt.txt").write_text(prompt, encoding="utf-8")
    (out / "copy-all.txt").write_text(baseline, encoding="utf-8")
    print(f"Copy all  {len(records)} records")
    print(f"Scoped    {len(brief['instructions'])} instructions")
    for key, why in audit["excluded"].items():
        print(f"  {key}  {why}")
    print("\n" + prompt, end="")


if __name__ == "__main__":
    main()
