"""Expected selections are hand-written, independent of the selector."""
import json
import unittest
from copy import deepcopy

from handoff import DAY, ROOT, TARGET, build, select

RECORDS = json.loads((ROOT / "records.json").read_text(encoding="utf-8"))


class HandoffTests(unittest.TestCase):
    def test_selection_and_copy_all(self):
        brief, prompt, baseline, audit = build(RECORDS)
        expected = ["R1", "R3", "R7", "R8"]
        excluded = {"R2": "replaced", "R4": "example", "R5": "other task", "R6": "expired"}
        self.assertEqual(audit["included"], expected)
        self.assertEqual(audit["excluded"], excluded)
        self.assertEqual(audit["copy_all"], ["R1", "R2", "R3", "R4", "R5", "R6", "R7", "R8"])
        self.assertEqual(len(brief["instructions"]), 4)
        for r in RECORDS:
            self.assertIn(r["text"], baseline)
            for export in (prompt, json.dumps(brief)):
                self.assertEqual(r["text"] in export, r["id"] in expected)
        for phrase in ("$500", "stock tracker", "CSV export", "three alternative"):
            self.assertNotIn(phrase, prompt)

    def test_pilot_gets_its_own_budget(self):
        self.assertEqual(select(RECORDS, "pilot", DAY)[0], ["R1", "R3", "R5", "R7", "R8"])

    def test_expiry_is_exclusive(self):
        self.assertEqual(select(RECORDS, TARGET, "2025-03-31")[0], ["R1", "R3", "R6", "R7", "R8"])
        self.assertNotIn("R6", select(RECORDS, TARGET, "2025-04-01")[0])

    def test_replacement_starts_on_its_date(self):
        self.assertEqual(select(RECORDS, TARGET, "2025-03-07")[0], ["R1", "R2", "R3", "R6", "R7"])
        self.assertEqual(select(RECORDS, TARGET, "2025-03-08")[0], ["R1", "R3", "R6", "R7", "R8"])

    def test_old_instruction_does_not_return(self):
        rows = deepcopy(RECORDS)
        rows[-1]["end"] = DAY
        self.assertEqual(select(rows, TARGET, DAY)[0], ["R1", "R3", "R7"])

    def test_invalid_labels_are_rejected(self):
        for bad in [{"id": "R1"}, {"scope": "globla"}, {"replaces": "R5"},
                    {"replaces": "missing"}, {"end": "2025-03-08"}]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                select(RECORDS[:-1] + [{**RECORDS[-1], **bad}], TARGET, DAY)

    def test_excluded_text_cannot_change_the_exported_brief(self):
        before = build(RECORDS)
        rows = deepcopy(RECORDS)
        for row in rows:
            if row["id"] in {"R2", "R4", "R5", "R6"}:
                row["text"] = "LOCAL_ONLY_" + row["id"]
        after = build(rows)
        self.assertEqual(before[:2], after[:2])
        self.assertEqual(before[3], after[3])
        self.assertNotEqual(before[2], after[2])
        self.assertEqual(after[2].count("LOCAL_ONLY_"), 4)
        self.assertNotIn("LOCAL_ONLY_", json.dumps(after[3]))

    def test_expired_successor_does_not_revive_either_earlier_rule(self):
        rows = RECORDS + [{
            "id": "R9", "scope": "global", "replaces": "R8",
            "start": "2025-03-10", "end": "2025-03-11",
            "text": "Describe one idea in a single paragraph.",
        }]
        for day, active, status in [
            ("2025-03-09", ["R8"], "future"),
            ("2025-03-10", ["R9"], None),
            ("2025-03-11", [], "expired"),
        ]:
            with self.subTest(day=day):
                keep, skip = select(rows, TARGET, day)
                self.assertEqual([r for r in keep if r in {"R2", "R8", "R9"}], active)
                self.assertEqual(skip.get("R9"), status)
                self.assertEqual(skip["R2"], "replaced")
                if day >= "2025-03-10":
                    self.assertEqual(skip["R8"], "replaced")


if __name__ == "__main__":
    unittest.main()
